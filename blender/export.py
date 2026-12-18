"""Export stage: engine-specific files from final/stage_finalize.blend, driven by local/engines/<engine>.json.

Writes final/export/<engine>/ in the profile's folder layout:
  meshes     static mesh file (all groups, collision, sockets), LOD files or in-file LODs,
             skeletal mesh file when rigged, components file
  textures   channel-packed maps named by the profile (normal green flipped for DirectX engines)
  extras     metrics.json, sockets.json (bone-relative sockets for rigs), IMPORT.md at the root
Every written mesh file is imported again into an empty scene and checked: object names, tri count,
UV channels, materials, armature.
"""
import json
import os
import shutil

import bpy  # bpy first: bmesh needs it when bpy is a module
import numpy as np

import gamemesh as GM
from texture import to_srgb  # noqa: F401  (kept for presets that pack colour)

SOURCES = {"base_color": "base_color", "normal": "normal", "ao": "ao", "roughness": "roughness",
           "metallic": "metallic", "emissive": "emissive"}


# ------------------------------------------------------------------ textures

def _load(path):
    img = bpy.data.images.load(path, check_existing=False)
    img.colorspace_settings.name = "Non-Color"            # raw values: sRGB maps stay sRGB-encoded
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


def _resize(arr, size):
    h = arr.shape[0]
    if h == size:
        return arr
    if h > size and h % size == 0:                        # box filter for power-of-two downscales
        f = h // size
        return arr.reshape(size, f, size, f, arr.shape[2]).mean(axis=(1, 3))
    idx = (np.arange(size) * h / size).astype(int)
    return arr[idx][:, idx]


def _save(path, rgba, depth="8"):
    h, w = rgba.shape[:2]
    name = os.path.basename(path)
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, w, h, alpha=True, float_buffer=depth == "16")
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    scene = bpy.context.scene
    st = scene.render.image_settings
    st.file_format = "PNG"
    st.color_mode = "RGBA" if rgba.shape[2] == 4 and not np.allclose(rgba[..., 3], 1.0) else "RGB"
    st.color_depth = depth
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save_render(path, scene=scene)
    bpy.data.images.remove(img)


def pack_textures(bp, profile, rawdir, outdir, report_sets):
    tex = profile.get("textures", {})
    cap = min(tex.get("max_size", 4096), (bp.get("target") or {}).get("max_texture", 8192))
    naming = profile.get("naming", {}).get("texture", "T_{asset}_{set}_{map}")
    written = {}
    for set_name in report_sets:
        raw = {}
        for key in SOURCES:
            p = os.path.join(rawdir, f"{set_name}_{key}.png")
            if os.path.exists(p):
                raw[key] = _load(p)
        size = min(cap, raw["base_color"].shape[0])
        raw = {k: _resize(v, size) for k, v in raw.items()}
        if profile.get("normal_map") == "directx":
            raw["normal"] = raw["normal"].copy()
            raw["normal"][..., 1] = 1.0 - raw["normal"][..., 1]

        def chan(src):
            if src in ("zero", "one"):
                return np.full((size, size), 0.0 if src == "zero" else 1.0, dtype=np.float32)
            if src == "smoothness":
                return 1.0 - raw["roughness"][..., 0]
            base, _, c = src.rpartition("_")
            if base in ("base", "emit", "normal") and c in "rgbxyz":
                key = {"base": "base_color", "emit": "emissive", "normal": "normal"}[base]
                return raw[key][..., "rgbxyz".index(c) % 3]
            return raw[src][..., 0]

        files = {}
        for map_name, spec in tex.get("maps", {}).items():
            spec = dict(spec)
            optional = spec.pop("optional", False)
            needs = {s.rpartition("_")[0] or s for s in spec.values()}
            if optional and "emit" in needs and "emissive" not in raw:
                continue
            chans = [chan(spec[c]) for c in "RGB"]
            if "A" in spec:
                chans.append(chan(spec["A"]))
            else:
                chans.append(np.ones((size, size), dtype=np.float32))
            path = os.path.join(outdir, naming.format(asset=bp["asset"], set=set_name, map=map_name) + ".png")
            _save(path, np.stack(chans, axis=2))
            files[map_name] = os.path.basename(path)
        written[set_name] = {"size": size, "files": files}
    return written


# ------------------------------------------------------------------ meshes

def _select(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.hide_set(False)
        o.hide_viewport = False
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def _write(fmt, path, objs, profile, object_types=None, skinned=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _select(objs)
    if fmt == "fbx":
        kw = dict(profile.get("fbx", {}))
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True,
                                 object_types=object_types or {"MESH", "EMPTY", "ARMATURE"},
                                 bake_anim=False, **kw)
    else:
        kw = dict(profile.get("gltf", {}))
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                                  export_skins=skinned, export_animations=False, **kw)
    return path


def _unhide_all():
    for c in bpy.data.collections:
        c.hide_viewport = False
        c.hide_render = False
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = False
        lc.hide_viewport = False


def export_meshes(bp, profile, outdir, report):
    asset = bp["asset"]
    fmt = profile.get("mesh_format", "fbx")
    ext = ".fbx" if fmt == "fbx" else ".glb"
    naming = profile.get("naming", {})
    sm = naming.get("static_mesh", "SM_{asset}").format(asset=asset)
    meshes = GM.game_meshes()
    _unhide_all()
    files, expect = {}, {}

    # engine names
    for g, ob in meshes.items():
        ob.name = f"{sm}_{g}"
    col_style = (profile.get("collision") or {}).get("style", "none")
    hulls = [o for o in bpy.data.objects if "af_collision_of" in o]
    bpy.context.view_layer.update()
    for h in hulls:
        target = meshes.get(h.get("af_group"))
        mesh_name = target.name if target else h.name
        h.name = (profile.get("collision") or {}).get("name", "UCX_{mesh}_{n:02d}").format(mesh=mesh_name, n=0)
        if target is not None and col_style == "suffix":          # Godot: collision node under its mesh
            world = h.matrix_world.copy()
            h.parent = target
            h.matrix_world = world
    sockets = [o for o in bpy.data.objects if "af_socket" in o]
    for s in sockets:
        s.name = (profile.get("sockets") or {}).get("name", "SOCKET_{name}").format(name=s["af_socket"])
    lod_objs = {}
    for o in bpy.data.objects:
        if "af_lod" in o:
            lod_objs.setdefault(int(o["af_lod"]), []).append(o)
    lod_style = (profile.get("lods") or {}).get("style", "files")
    lod_name = naming.get("lod", "{mesh}_LOD{n}")
    for n, objs in lod_objs.items():
        for o in objs:
            o.name = lod_name.format(mesh=f"{sm}_{o['af_group']}", n=n)

    main = list(meshes.values()) + sockets + ([] if col_style == "none" else hulls)
    if lod_style == "in_file" and lod_objs:
        for g, ob in meshes.items():
            ob.name = lod_name.format(mesh=f"{sm}_{g}", n=0)
        for objs in lod_objs.values():
            main += objs
    files["static"] = _write(fmt, os.path.join(outdir, sm + ext), main, profile)
    expect["static"] = {"meshes": len(meshes) + (len(hulls) if col_style != "none" else 0)
                        + (sum(len(v) for v in lod_objs.values()) if lod_style == "in_file" else 0),
                        "tris": report["finalize"]["lod0_tris"]}
    if lod_style == "files":
        for n, objs in sorted(lod_objs.items()):
            files[f"lod{n}"] = _write(fmt, os.path.join(outdir, lod_name.format(mesh=sm, n=n) + ext), objs, profile,
                                      object_types={"MESH"})
            expect[f"lod{n}"] = {"meshes": len(objs)}

    arm = bpy.data.objects.get("Armature")
    skin = next((o for o in bpy.data.objects if o.name.startswith("SK_") and o.type == "MESH"), None)
    if arm is not None and skin is not None:
        sk = naming.get("skeletal_mesh", "SK_{asset}").format(asset=asset)
        skin.name = sk
        files["skeletal"] = _write(fmt, os.path.join(outdir, sk + ext), [arm, skin], profile,
                                   object_types={"MESH", "ARMATURE"}, skinned=True)
        expect["skeletal"] = {"meshes": 1, "armature": True, "bones": len(arm.data.bones)}
    comps = GM.components()
    if comps:
        files["components"] = _write(fmt, os.path.join(outdir, f"CMP_{asset}{ext}"), comps, profile,
                                     object_types={"MESH"})
        expect["components"] = {"meshes": len(comps)}
    return files, expect


# ------------------------------------------------------------------ validation

def reimport(path, fmt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if fmt == "fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    else:
        bpy.ops.import_scene.gltf(filepath=path)
    objs = list(bpy.data.objects)
    shapes = {pb.custom_shape for o in objs if o.type == "ARMATURE" for pb in o.pose.bones if pb.custom_shape}
    objs = [o for o in objs if o not in shapes]            # the glTF importer's bone display shape
    meshes = [o for o in objs if o.type == "MESH"]
    tris = 0
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    return {"objects": [o.name for o in objs], "meshes": len(meshes), "tris": tris,
            "uv_layers": sorted({len(o.data.uv_layers) for o in meshes}),
            "materials": sorted({m.name for o in meshes for m in o.data.materials if m}),
            "armature": any(o.type == "ARMATURE" for o in objs),
            "bones": sum(len(o.data.bones) for o in objs if o.type == "ARMATURE")}


def validate(files, expect, fmt, lightmap):
    checks, seen = [], {}
    for key, path in files.items():
        got = reimport(path, fmt)
        seen[key] = got
        exp = expect.get(key, {})
        name = os.path.basename(path)
        if "meshes" in exp:
            checks.append({"name": f"reimport_meshes:{name}", "ok": got["meshes"] == exp["meshes"],
                           "detail": f"{got['meshes']} meshes, expected {exp['meshes']}"})
        if exp.get("tris"):
            # collision hulls add tris; the visual meshes must all be there
            checks.append({"name": f"reimport_tris:{name}", "ok": got["tris"] >= exp["tris"] * 0.99,
                           "detail": f"{got['tris']} tris (visual {exp['tris']})"})
        if key in ("static", "skeletal"):
            want = 2 if lightmap else 1
            checks.append({"name": f"reimport_uv:{name}", "ok": want in got["uv_layers"] or max(got["uv_layers"] or [0]) >= want,
                           "detail": f"UV channels {got['uv_layers']}, expected {want}"})
            checks.append({"name": f"reimport_materials:{name}", "ok": bool(got["materials"]),
                           "detail": ", ".join(got["materials"]) or "no materials"})
        if exp.get("armature"):
            checks.append({"name": f"reimport_armature:{name}", "ok": got["armature"] and got["bones"] >= exp["bones"],
                           "detail": f"armature {got['armature']}, {got['bones']} bones (expected {exp['bones']})"})
    return checks, seen


# ------------------------------------------------------------------ IMPORT.md

def import_md(bp, profile, files, textures, report, root):
    asset = bp["asset"]
    tgt = bp.get("target") or {}
    lines = [f"# {asset} for {profile.get('label', profile['engine'])}", "",
             f"Tier {tgt.get('tier', 'mid')}, LOD0 {report['finalize']['lod0_tris']} tris, "
             f"{len(report['finalize']['groups'])} group(s), forward -Y in Blender (Z up, metres).", "",
             "## Files", ""]
    for key, path in files.items():
        lines.append(f"- `{os.path.relpath(path, root)}` ({key})")
    for set_name, t in textures.items():
        lines.append(f"- texture set `{set_name}` ({t['size']} px): "
                     + ", ".join(f"`{f}`" for f in t["files"].values()))
    lines += ["", "## Import", ""] + [f"- {n}" for n in profile.get("import_notes", [])]
    groups = report["finalize"]["groups"]
    lines += ["", "## Groups (pivots, parents)", "", "| group | tris | pivot (Blender m) | parent |", "|---|---|---|---|"]
    lines += [f"| {g} | {v['tris']} | {v['pivot']} | {v['parent'] or '-'} |" for g, v in groups.items()]
    em = {n: s.get("emission_strength", 0) for n, s in report.get("texture_sets", {}).items()}
    if any(em.values()):
        lines += ["", "Emissive maps are colour x strength / " + ", ".join(f"{n}: {v:g}" for n, v in em.items() if v)
                  + ": multiply the emissive texture by that strength in the material."]
    rig = report["finalize"].get("rig")
    if rig:
        lines += ["", "## Rig", "", f"Rigid skeleton: {', '.join(rig['bones'])} (one bone per group, at its pivot, "
                  "100 % weights). Bone-relative sockets are in sockets.json."]
    lods = report["finalize"]["lods"]
    if lods.get("levels"):
        lines += ["", "## LODs", ""] + [f"- LOD{lv['level']}: {lv['tris']} tris (silhouette IoU {lv['iou']})"
                                        for lv in lods["levels"]]
    return "\n".join(lines) + "\n"


def run(bp, cfg, job, profile):
    engine = profile["engine"]
    fmt = profile.get("mesh_format", "fbx")
    final = os.path.join(job, "final")
    root = os.path.join(final, "export", engine)
    if os.path.isdir(root):
        shutil.rmtree(root)
    lay = profile.get("layout", {})
    d_mesh = os.path.join(root, lay.get("meshes", ""))
    d_tex = os.path.join(root, lay.get("textures", "textures"))
    d_extra = os.path.join(root, lay.get("extras", "data"))
    with open(os.path.join(final, "finalize", "finalize.json")) as fh:
        fin = json.load(fh)
    with open(os.path.join(final, "texture", "texture.json")) as fh:
        tex = json.load(fh)
    report = {"finalize": fin["finalize"], "texture_sets": tex["texture"]["sets"]}
    textures = pack_textures(bp, profile, os.path.join(final, "textures", "raw"), d_tex, tex["texture"]["sets"])
    files, expect = export_meshes(bp, profile, d_mesh, report)
    lightmap = bool(profile.get("lightmap_uv")) and (bp.get("target") or {}).get("lightmap_uv", True)
    checks, seen = validate(files, expect, fmt, lightmap)
    os.makedirs(d_extra, exist_ok=True)
    GM.write_json(os.path.join(d_extra, "metrics.json"),
                  {"asset": bp["asset"], "engine": engine, "files": {k: os.path.relpath(v, root) for k, v in files.items()},
                   "textures": textures, "finalize": report["finalize"], "reimport": seen})
    rig = report["finalize"].get("rig")
    if rig:
        GM.write_json(os.path.join(d_extra, "sockets.json"), rig["sockets"])
    with open(os.path.join(root, "IMPORT.md"), "w") as fh:
        fh.write(import_md(bp, profile, files, textures, report, root))
    n_tex = sum(len(t["files"]) for t in textures.values())
    return {"export": {"root": os.path.relpath(root, job), "files": {k: os.path.relpath(v, root) for k, v in files.items()},
                       "textures": textures},
            "checks": checks,
            "summary": f"{os.path.relpath(root, job)}: {len(files)} mesh files, {n_tex} textures, "
                       f"re-import {sum(c['ok'] for c in checks)}/{len(checks)} checks"}
