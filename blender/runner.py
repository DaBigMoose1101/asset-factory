"""Blender-side entry point. Run headless, e.g.

  blender -b --factory-startup --python-exit-code 1 --python runner.py -- parts --job JOB_DIR
  python runner.py parts --job JOB_DIR            (when bpy is installed as a module)

Modes:
  parts     build parts from build.py, run part checks (+ assembly checks when all parts run)
  blockout  build boxes straight from the blueprint, run assembly checks, render a sheet
  render    build everything, render sheet.png (materials) and sheet_parts.png (part colours)
  prep      build everything, then optimise and export (prep.py)
  dump-api  write the version-matched API index for the linter

Always writes a JSON result to --out. The process exit code is 0 unless the
runner itself crashed; part failures are reported in the JSON.
"""
import argparse
import importlib.util
import json
import math
import os
import re
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(os.path.dirname(HERE), "bin"))   # blueprint.py (standard library only)

import bpy  # noqa: E402  (bpy first: bmesh needs it when bpy is a module)
import bmesh  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

import afkit as K  # noqa: E402
import blueprint as BP  # noqa: E402
import checks  # noqa: E402

AUTO_SHAPES = {"box", "cylinder", "cone", "sphere", "tube"}


def fn_name(pid):
    return "build_" + re.sub(r"\W", "_", pid)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["parts", "blockout", "render", "prep", "dump-api",
                                     "uv", "bake", "texture", "finalize", "export"])
    ap.add_argument("--job")
    ap.add_argument("--part", action="append", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--config")
    ap.add_argument("--save", help="render mode: also save the assembled scene as this .blend")
    ap.add_argument("--stem", default="sheet", help="render mode: output image name stem")
    ap.add_argument("--tier", choices=["prototype", "final"], default="prototype",
                    help="final: build each part with build_<id>_final and its final budget")
    return ap.parse_args(argv)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)


def load_build(path):
    spec = importlib.util.spec_from_file_location("af_build", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def short_tb(exc, build_path):
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if os.path.abspath(f.filename) == os.path.abspath(build_path)
              or f.filename.endswith("afkit.py")]
    lines = [f"  {os.path.basename(f.filename)} line {f.lineno}, in {f.name}: {f.line}" for f in frames[-4:]]
    return "\n".join(lines + [f"{type(exc).__name__}: {exc}"])


def make_materials(bp):
    mats = {}
    for name, m in bp.get("materials", {}).items():
        mats[name] = K.material(name, tuple(m.get("color", (0.5, 0.5, 0.5))),
                                m.get("metallic", 0.0), m.get("roughness", 0.5))
    return mats


def auto_shape(part, name):
    shape = part.get("shape", "box")
    sx, sy, sz = part["size"]
    axis = part.get("axis", "Z").upper()
    seg = part.get("segments", 24)
    depth = {"X": sx, "Y": sy, "Z": sz}[axis]
    across = [s for a, s in zip("XYZ", (sx, sy, sz)) if a != axis]
    radius = min(across) / 2
    if shape == "box":
        return K.box(name, (sx, sy, sz), bevel=part.get("bevel", 0.0))
    if shape == "cylinder":
        return K.cylinder(name, radius, depth, seg, axis)
    if shape == "cone":
        return K.cone(name, radius, part.get("radius_top", 0.0), depth, seg, axis)
    if shape == "tube":
        return K.tube(name, radius, part.get("radius_inner", radius * 0.6), depth, seg, axis)
    if shape == "sphere":
        ob = K.sphere(name, 0.5, seg, max(seg // 2, 6))
        return K.fit(ob, (sx, sy, sz))
    raise ValueError(f"unknown shape {shape!r}")


def build_part(mod, part, mats, defaults, build_path, tier="prototype"):
    """Build one part in its own frame. Returns (object or None, record)."""
    pid = part["id"]
    fname = fn_name(BP.region_id(pid, tier))
    rec = {"id": pid, "status": "pass", "error": "", "checks": [], "stats": {}}
    coll = bpy.data.collections.new(f"P_{pid}")
    bpy.context.scene.collection.children.link(coll)
    K._COLL = coll
    before = set(bpy.data.objects)
    t0 = time.time()
    try:
        if part.get("owner") == "auto":
            result = auto_shape(part, f"P_{pid}")
        else:
            fn = getattr(mod, fname, None) if mod else None
            if fn is None:
                raise NameError(f"{fname} is not defined in build.py")
            result = fn(dict(part))
    except NotImplementedError:
        rec.update(status="missing", error="stub not implemented")
        _cleanup(before)
        return None, rec
    except Exception as exc:  # noqa: BLE001
        rec.update(status="error", error=short_tb(exc, build_path))
        _cleanup(before)
        return None, rec
    finally:
        rec["seconds"] = round(time.time() - t0, 2)

    objs = result if isinstance(result, (list, tuple)) else [result]
    bad = [o for o in objs if not isinstance(o, bpy.types.Object) or o.type != "MESH"]
    if not objs or bad:
        rec.update(status="error", error=f"{fname} must return a mesh object (or a list of them), "
                                         f"got {type(result).__name__}")
        _cleanup(before)
        return None, rec
    leftovers = [o for o in set(bpy.data.objects) - before if o not in objs]
    if leftovers:
        rec["checks"].append({"name": "no_leftover_objects", "ok": False,
                              "detail": "created but not returned (delete or join them): "
                                        + ", ".join(sorted(o.name for o in leftovers))})
        for o in leftovers:
            K.delete(o)
    ob = K.join(f"P_{pid}", objs) if len(objs) > 1 else objs[0]
    ob.name = f"P_{pid}"
    if ob.parent is not None:
        ob.parent = None
    K.bake_transform(ob)
    K.center(ob)
    K.shade_auto(ob, defaults.get("hard_edge_deg", 40))   # renders show curves as curves, like the export
    if not any(m is not None for m in ob.data.materials) and part.get("material") in mats:
        K.assign(ob, mats[part["material"]])
    ob["af_part"] = pid
    found, stats = checks.part_checks(ob, part, defaults)
    rec["checks"] += found
    rec["stats"] = stats
    if any(not c["ok"] for c in rec["checks"]):
        rec["status"] = "fail"
    return ob, rec


def _cleanup(before):
    for o in set(bpy.data.objects) - before:
        K.delete(o)


def placements(part):
    insts = part.get("instances") or [{"location": part.get("location", [0, 0, 0]),
                                       "rotation": part.get("rotation", [0, 0, 0])}]
    out = []
    for inst in insts:
        if isinstance(inst, (list, tuple)):
            inst = {"location": inst, "rotation": part.get("rotation", [0, 0, 0])}
        loc = inst.get("location", [0, 0, 0])
        rot = inst.get("rotation", part.get("rotation", [0, 0, 0]))
        out.append((loc, rot, False))
        if part.get("mirror_x"):
            out.append((loc, rot, True))
    return out


def place(ob, part):
    """Bake every placement of a centred part into world space. Returns [(part, obj, is_base)]."""
    placed = []
    spots = placements(part)
    targets = [ob] + [K.copy(ob, f"P_{part['id']}.{i}") for i in range(1, len(spots))]  # copy before baking
    for i, ((loc, rot, mirrored), target) in enumerate(zip(spots, targets)):
        target["af_part"] = part["id"]
        target["af_base"] = i == 0
        target["af_mirrored"] = bool(mirrored)
        target.matrix_world = (Matrix.Translation(loc)
                               @ Euler([math.radians(a) for a in rot], "XYZ").to_matrix().to_4x4())
        K.bake_transform(target)
        if mirrored:
            target.data.transform(Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0)))
            bm = bmesh.new()
            bm.from_mesh(target.data)
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(target.data)
            bm.free()
            target.data.update()
        placed.append((part, target, i == 0))
    return placed


def final_part(bp, part):
    """The part as the final tier builds it: final budget/features; auto shapes get more segments."""
    view = BP.final_view(bp, part)
    if part.get("owner") == "auto" and part.get("role", "visual") == "visual" and "segments" not in (part.get("final") or {}):
        view["segments"] = min(64, max(16, part.get("segments", 24) * 2))
    if part.get("role") == "component":
        view = dict(part)                 # hitboxes stay boxes
    return view


def build_all(job, bp, cfg, only=None, blockout=False, tier="prototype"):
    defaults = dict(cfg.get("checks", {}))
    if tier == "final":
        defaults.update(cfg.get("checks_final", {}))
    mats = make_materials(bp)
    build_path = os.path.join(job, "build.py")
    mod = None
    load_error = ""
    if not blockout:
        try:
            mod = load_build(build_path)
        except Exception as exc:  # noqa: BLE001
            load_error = short_tb(exc, build_path)
    records, placed = [], []
    for part in bp["parts"]:
        if only and part["id"] not in only:
            continue
        if tier == "final":
            part = final_part(bp, part)
        if blockout:
            p = dict(part, owner="auto")
            if p.get("shape") not in AUTO_SHAPES:
                p["shape"] = "box"
            ob, rec = build_part(None, p, mats, defaults, build_path)
            if ob is not None and part.get("material") in mats:
                K.assign(ob, mats[part["material"]])
        elif load_error and part.get("owner") != "auto":
            ob, rec = None, {"id": part["id"], "status": "error", "checks": [], "stats": {},
                             "error": "build.py failed to import:\n" + load_error}
        else:
            ob, rec = build_part(mod, part, mats, defaults, build_path, tier)
        records.append(rec)
        if ob is not None:
            placed += place(ob, part)
    bpy.context.view_layer.update()
    return records, placed


GAME_STAGES = ("uv", "bake", "texture", "finalize", "export")


def game_stage(a, bp, cfg):
    """The deterministic stages after the final model. Each saves final/stage_<mode>.blend."""
    import gamemesh as GM
    profile = GM.load_profile(bp)
    final = os.path.join(a.job, "final")
    res = {"engine": profile["engine"]}
    if a.mode == "uv":
        records, placed = build_all(a.job, bp, cfg, tier="final")
        bad = [r["id"] for r in records if r["status"] != "pass"]
        if bad:
            raise RuntimeError(f"final parts not passing: {', '.join(bad)} (af.py check --tier final)")
        meshes, comps = GM.build_groups(placed, bp, cfg)
        import uv
        res["uv"] = uv.run(meshes, bp, cfg, os.path.join(final, "uv"), profile)
        res["checks"] = res["uv"].pop("checks")
        GM.write_json(os.path.join(final, "uv", "uv.json"), dict(res["uv"], checks=res["checks"]))
    else:
        prev = GAME_STAGES[GAME_STAGES.index(a.mode) - 1]
        GM.open_stage(a.job, prev)
        mod = __import__({"bake": "bake", "texture": "texture", "finalize": "finalize",
                          "export": "export"}[a.mode])
        res.update(mod.run(bp, cfg, a.job, profile))
    if a.mode != "export":
        res["blend"] = os.path.relpath(GM.save_stage(a.job, a.mode), a.job)
    return res


def main():
    a = parse_args()
    cfg = {}
    if a.config and os.path.exists(a.config):
        with open(a.config) as fh:
            cfg = json.load(fh)
    reset_scene()
    out = {"mode": a.mode, "blender": bpy.app.version_string}
    try:
        if a.mode == "dump-api":
            import dump_api
            idx = dump_api.dump(a.out)
            print(f"API index: Blender {idx['blender']}, {len(idx['names'])} names")
            return
        with open(os.path.join(a.job, "blueprint.json")) as fh:
            bp = json.load(fh)
        if a.mode in GAME_STAGES:
            out.update(game_stage(a, bp, cfg))
            return
        only = set(a.part) or None
        tier = getattr(a, "tier", "prototype")
        records, placed = build_all(a.job, bp, cfg, only, blockout=a.mode == "blockout", tier=tier)
        out["tier"] = tier
        out["parts"] = records
        complete = only is None and all(r["status"] == "pass" for r in records)
        if a.mode == "blockout" or (only is None and placed):
            found, extra = checks.assembly_checks(placed, bp, dict(cfg.get("checks", {}), tier=tier))
            out["assembly"] = found
            out["assembly_stats"] = extra
        if a.mode in ("blockout", "render") and placed:
            import render
            objs = [o for p, o, _ in placed if p.get("role", "visual") == "visual"]
            for p, o, _ in placed:
                if p.get("role") == "component":
                    o.hide_render = True          # hitboxes stay out of review renders
            ids = [p["id"] for p in bp["parts"] if p.get("role", "visual") == "visual"]
            colors = render.part_colors(ids)
            outdir = os.path.dirname(a.out)
            stem = "blockout" if a.mode == "blockout" else a.stem
            engines = cfg.get("render", {}).get("engines")
            out["engine"] = render.contact_sheet(objs, os.path.join(outdir, f"{stem}_parts.png"),
                                                 "parts", colors, engines=engines)
            if a.mode == "render":
                render.contact_sheet(objs, os.path.join(outdir, f"{stem}.png"), "materials",
                                     colors, engines=engines)
            built = {o.get("af_part") for o in objs}
            out["legend"] = {pid: colors[pid][0] for pid in ids if pid in built}
        if a.mode == "render" and a.save:
            for o in list(bpy.data.objects):
                if o.name.startswith("af_cam_") or o.name.startswith("af_sun"):
                    bpy.data.objects.remove(o, do_unlink=True)
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=a.save, check_existing=False)
        if a.mode == "prep":
            if not complete:
                raise RuntimeError("prep needs every part to pass; run checks first")
            import prep
            out["metrics"] = prep.run(placed, bp, cfg, os.path.join(a.job, "export"))
    except Exception:  # noqa: BLE001
        out["crash"] = traceback.format_exc()
    finally:
        if a.mode != "dump-api":
            with open(a.out, "w") as fh:
                json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
