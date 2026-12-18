"""Blueprint validation and build.py scaffolding. Standard library only."""
import hashlib
import json
import re

OWNERS = {"qwen", "claude", "auto"}
ROLES = {"visual", "component"}
SHAPES = {"box", "cylinder", "cone", "sphere", "tube"}
SLUG = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
BEGIN, END = "# FACTORY:BEGIN ", "# FACTORY:END "
FINAL = "@final"                     # region id suffix of a part's final-tier function
ENGINES = {"ue5", "unity_urp", "unity_hdrp", "godot4", "gltf"}
TIERS = {"low", "mid", "high", "nanite"}
TIER_FACTOR = {"low": 1.5, "mid": 3.0, "high": 6.0, "nanite": 12.0}   # default final budget vs prototype
RIGS = {"none", "rigid"}
LOOKS = {"clean_stylized"}
TEXTURE_SIZES = {256, 512, 1024, 2048, 4096, 8192}


def fn_name(pid):
    return "build_" + re.sub(r"\W", "_", pid)


def region_id(pid, tier="prototype"):
    return pid + FINAL if tier == "final" else pid


def base_id(rid):
    return rid[:-len(FINAL)] if rid.endswith(FINAL) else rid


def has_final(bp):
    """The final tier is planned once the blueprint has a target block."""
    return isinstance(bp.get("target"), dict)


def final_budget(bp, part):
    fin = part.get("final") or {}
    if fin.get("max_tris"):
        return int(fin["max_tris"])
    tier = (bp.get("target") or {}).get("tier", "mid")
    return int(round((part.get("max_tris") or 500) * TIER_FACTOR.get(tier, 3.0)))


def final_view(bp, part):
    """The part's blueprint entry as the final tier sees it: final budget, features and segments."""
    fin = part.get("final") or {}
    out = dict(part)
    out["max_tris"] = final_budget(bp, part)
    for key in ("features", "segments", "desc", "tol"):
        if key in fin:
            out[key] = fin[key]
    out["tier"] = "final"
    return out


def final_hash(part):
    blob = json.dumps({"size": part.get("size"), "final": part.get("final"), "owner": part.get("owner")},
                      sort_keys=True)
    return hashlib.sha1(blob.encode()).hexdigest()[:10]


def part_hash(part):
    keys = ("size", "desc", "features", "material", "max_tris", "open", "shape", "axis", "owner")
    blob = json.dumps({k: part.get(k) for k in keys}, sort_keys=True)
    return hashlib.sha1(blob.encode()).hexdigest()[:10]


def _vec3(v):
    return isinstance(v, (list, tuple)) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v)


def validate(bp):
    """Return (errors, warnings)."""
    err, warn = [], []
    for key in ("asset", "category", "parts"):
        if key not in bp:
            err.append(f"missing top-level key {key!r}")
    if err:
        return err, warn
    if not SLUG.match(bp["asset"]):
        err.append(f"asset {bp['asset']!r} must be a lowercase slug (a-z, 0-9, _)")
    groups = bp.get("groups") or {}
    mats = bp.get("materials") or {}
    ids = [p.get("id") for p in bp["parts"]]
    seen = set()
    for g, spec in groups.items():
        if "pivot" in spec and not _vec3(spec["pivot"]):
            err.append(f"group {g}: pivot must be [x, y, z]")
        if spec.get("parent") and spec["parent"] not in groups:
            err.append(f"group {g}: parent {spec['parent']!r} is not a group")
    for p in bp["parts"]:
        pid = p.get("id", "?")
        where = f"part {pid}"
        if not SLUG.match(str(pid)):
            err.append(f"{where}: id must be a lowercase slug")
        if pid in seen:
            err.append(f"{where}: duplicate id")
        seen.add(pid)
        if not _vec3(p.get("size")) or min(p["size"]) <= 0:
            err.append(f"{where}: size must be three positive numbers (metres)")
        if "location" in p and not _vec3(p["location"]):
            err.append(f"{where}: location must be [x, y, z]")
        if "rotation" in p and not _vec3(p["rotation"]):
            err.append(f"{where}: rotation must be [x, y, z] degrees")
        owner = p.get("owner", "qwen")
        if owner not in OWNERS:
            err.append(f"{where}: owner must be one of {sorted(OWNERS)}")
        if owner == "auto" and p.get("shape") not in SHAPES:
            err.append(f"{where}: owner 'auto' needs shape in {sorted(SHAPES)}")
        if p.get("role", "visual") not in ROLES:
            err.append(f"{where}: role must be one of {sorted(ROLES)}")
        if groups and p.get("group") not in groups:
            err.append(f"{where}: group {p.get('group')!r} is not defined in groups")
        if p.get("material") and p["material"] not in mats:
            err.append(f"{where}: material {p['material']!r} is not defined in materials")
        if p.get("attach_to") and p["attach_to"] not in ids:
            err.append(f"{where}: attach_to {p['attach_to']!r} is not a part id")
        if p.get("same_as") and p["same_as"] not in ids:
            err.append(f"{where}: same_as {p['same_as']!r} is not a part id")
        if p.get("same_as") and ids.index(p["same_as"]) > ids.index(pid):
            warn.append(f"{where}: same_as {p['same_as']!r} comes later in the list, so its code is not ready yet")
        if owner == "qwen" and not p.get("desc"):
            warn.append(f"{where}: no desc; the local model will only know the size")
        if owner == "qwen" and not p.get("max_tris"):
            warn.append(f"{where}: no max_tris; the part has no poly budget")
        if p.get("size") and _vec3(p["size"]) and max(p["size"]) > 50:
            warn.append(f"{where}: a {max(p['size'])} m dimension; sizes are metres, not cm")
        for inst in p.get("instances") or []:
            loc = inst.get("location") if isinstance(inst, dict) else inst
            if not _vec3(loc):
                err.append(f"{where}: each instance needs a [x, y, z] location")
    _validate_final(bp, err, warn, mats)
    for s in bp.get("sockets", []):
        if s.get("group") not in groups:
            err.append(f"socket {s.get('name')}: group {s.get('group')!r} is not defined")
        if not _vec3(s.get("location")):
            err.append(f"socket {s.get('name')}: location must be [x, y, z]")
    if len(bp["parts"]) > 40:
        warn.append(f"{len(bp['parts'])} parts; consider splitting the asset")
    return err, warn


def _validate_final(bp, err, warn, mats):
    tgt = bp.get("target")
    if tgt is None:
        return
    if not isinstance(tgt, dict):
        err.append("target must be an object")
        return
    if tgt.get("engine") not in ENGINES:
        err.append(f"target.engine must be one of {sorted(ENGINES)}")
    if tgt.get("tier", "mid") not in TIERS:
        err.append(f"target.tier must be one of {sorted(TIERS)}")
    tpm = tgt.get("texel_px_per_m", 512)
    if not isinstance(tpm, (int, float)) or not 32 <= tpm <= 4096:
        err.append("target.texel_px_per_m must be a number in 32..4096 (pixels per metre)")
    if tgt.get("max_texture", 4096) not in TEXTURE_SIZES:
        err.append(f"target.max_texture must be one of {sorted(TEXTURE_SIZES)}")
    lr = tgt.get("lod_ratios")
    if lr is not None and (not isinstance(lr, list) or not all(isinstance(r, (int, float)) and 0 < r < 1 for r in lr)):
        err.append("target.lod_ratios must be a list of ratios below 1 for LOD1, LOD2, ... (e.g. [0.5, 0.25])")
    if bp.get("rig", "none") not in RIGS:
        err.append(f"rig must be one of {sorted(RIGS)}")
    if bp.get("rig") == "rigid" and len(bp.get("groups") or {}) < 2:
        warn.append("rig rigid with fewer than two groups: the skeleton has one bone")
    look = bp.get("look") or {}
    if look.get("preset", "clean_stylized") not in LOOKS:
        err.append(f"look.preset must be one of {sorted(LOOKS)}")
    visual_mats = {p.get("material") for p in bp["parts"] if p.get("role", "visual") == "visual"} - {None}
    sets = bp.get("texture_sets")
    if sets is not None:
        seen = {}
        for ts in sets:
            name = ts.get("name", "?")
            if not SLUG.match(str(name)):
                err.append(f"texture set {name!r}: name must be a lowercase slug")
            if ts.get("resolution", 2048) not in TEXTURE_SIZES:
                err.append(f"texture set {name}: resolution must be one of {sorted(TEXTURE_SIZES)}")
            if ts.get("resolution", 2048) > tgt.get("max_texture", 4096):
                err.append(f"texture set {name}: resolution above target.max_texture")
            for m in ts.get("materials", []):
                if m not in mats:
                    err.append(f"texture set {name}: material {m!r} is not defined")
                if m in seen:
                    err.append(f"material {m!r} is in texture sets {seen[m]} and {name}")
                seen[m] = name
        missing = visual_mats - set(seen)
        if missing:
            err.append(f"materials in no texture set: {', '.join(sorted(missing))}")
        if len(sets) > 4:
            warn.append(f"{len(sets)} texture sets; 1-3 is usual")
    total = 0
    for p in bp["parts"]:
        if p.get("role", "visual") != "visual":
            continue
        fin = p.get("final")
        if p.get("owner", "qwen") == "qwen" and not fin:
            warn.append(f"part {p['id']}: no final contract; the final tier uses the prototype desc and "
                        f"{final_budget(bp, p)} tris")
        if fin is not None and not isinstance(fin, dict):
            err.append(f"part {p['id']}: final must be an object")
        n = len(p.get("instances") or []) or 1
        total += final_budget(bp, p) * n * (2 if p.get("mirror_x") else 1)
    cap = (bp.get("budget") or {}).get("tris_final")
    if cap and total > cap:
        warn.append(f"final part budgets add up to {total} tris, above budget.tris_final {cap}")


def stub(part):
    """Typed skeleton the planner (Opus) refines into the part's contract."""
    sx, sy, sz = part["size"]
    desc = (part.get("desc") or "").replace('"""', "'")
    feats = "".join(f"\n      - {f}" for f in part.get("features", [])) or "\n      - (planner: list the build steps)"
    tris = part.get("max_tris", "budget")
    return (f"{BEGIN}{part['id']}\n"
            f"def {fn_name(part['id'])}(bp: PartSpec) -> Object:\n"
            f'    """{desc}\n\n'
            f"    Input:  bp[\"size\"] = [{sx:g}, {sy:g}, {sz:g}] m (x width, y length, z height)\n"
            f"    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= {tris} tris\n"
            f"    Frame:  asset faces -Y; +X is the asset's left; Z up\n"
            f"    Build:{feats}\n"
            f'    """\n'
            f'    raise NotImplementedError("{part["id"]}")\n'
            f"{END}{part['id']}\n")


def stub_final(bp, part):
    """Typed skeleton of a part's final-tier function; the planner refines it like the prototype stub."""
    pid = part["id"]
    sx, sy, sz = part["size"]
    fin = part.get("final") or {}
    desc = (fin.get("desc") or part.get("desc") or "").replace('"""', "'")
    feats = fin.get("features") or part.get("features") or []
    feats = "".join(f"\n      - {f}" for f in feats) or "\n      - (planner: list the final detail steps)"
    tier = (bp.get("target") or {}).get("tier", "mid")
    rid = region_id(pid, "final")
    return (f"{BEGIN}{rid}\n"
            f"def {fn_name(rid)}(bp: PartSpec) -> Object:\n"
            f'    """FINAL ({tier} tier). {desc}\n\n'
            f"    Input:  bp[\"size\"] = [{sx:g}, {sy:g}, {sz:g}] m (x width, y length, z height)\n"
            f"    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, "
            f"<= {final_budget(bp, part)} tris\n"
            f"    Frame:  asset faces -Y; +X is the asset's left; Z up\n"
            f"    Reference: the accepted prototype {fn_name(pid)} (same silhouette and proportions)\n"
            f"    Build:{feats}\n"
            f'    """\n'
            f'    raise NotImplementedError("{rid}")\n'
            f"{END}{rid}\n")


HEADER = '''"""{asset} - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

The planner (Claude) writes each stub's typed signature and contract docstring.
The local model implements the body in place, between the FACTORY markers.
Build around the origin; the runner centres the result and places it.
"""
from __future__ import annotations

import math
import random
from typing import TypedDict

import bpy  # noqa: F401
import bmesh  # noqa: F401
from bpy.types import Object
from mathutils import Matrix, Vector  # noqa: F401

import afkit as K

random.seed(7)


class PartSpec(TypedDict, total=False):
    """The part's blueprint entry, passed as bp."""
    id: str
    size: list[float]        # [x, y, z] metres: the part's bounding box
    desc: str
    features: list[str]
    material: str
    max_tris: int
    open: bool               # True if the mesh may have open edges


'''


def regions(src):
    """Map part id -> (start, end) character offsets of its marker region (inclusive of markers)."""
    out = {}
    for m in re.finditer(r"^# FACTORY:BEGIN (\S+)\n", src, re.M):
        pid = m.group(1)
        end_marker = f"{END}{pid}\n"
        e = src.find(end_marker, m.end())
        if e != -1:
            out[pid] = (m.start(), e + len(end_marker))
    return out


def get_region(src, pid):
    r = regions(src).get(pid)
    if not r:
        return None
    body = src[r[0]:r[1]]
    return body.split("\n", 1)[1].rsplit(END, 1)[0]


def set_region(src, pid, code):
    r = regions(src).get(pid)
    if not r:
        raise KeyError(f"no FACTORY markers for {pid}")
    code = code.rstrip("\n") + "\n"
    return src[:r[0]] + f"{BEGIN}{pid}\n" + code + f"{END}{pid}\n" + src[r[1]:]


def scaffold(bp, existing_src=None, state=None, final_state=None):
    """Return (build_py_source, parts_state, final_state).

    Keeps code for parts whose blueprint entry is unchanged. Once the blueprint has a `target` block,
    every non-auto part also gets a `<id>@final` region (build_<id>_final) right after its prototype
    region, kept while the part's final contract is unchanged.
    """
    state = state or {}
    final_state = final_state or {}
    old = regions(existing_src) if existing_src else {}
    chunks = [HEADER.format(asset=bp["asset"])]
    new_state, new_final = {}, {}
    final = has_final(bp)
    for p in bp["parts"]:
        h = part_hash(p)
        owner = p.get("owner", "qwen")
        prev = state.get(p["id"], {})
        keep = existing_src and p["id"] in old and prev.get("hash") == h
        if owner == "auto":
            new_state[p["id"]] = {"owner": "auto", "status": "pass" if keep else "pending",
                                  "hash": h, "attempts": 0}
            if final:
                fprev = final_state.get(p["id"], {})
                fh = final_hash(p)
                new_final[p["id"]] = {"owner": "auto", "hash": fh, "attempts": 0,
                                      "status": fprev.get("status", "pending") if fprev.get("hash") == fh
                                      else "pending"}
            continue
        if keep:
            s, e = old[p["id"]]
            chunks.append(existing_src[s:e] + "\n\n")
            new_state[p["id"]] = prev
        else:
            chunks.append(stub(p) + "\n\n")
            new_state[p["id"]] = {"owner": owner, "status": "stub", "hash": h, "attempts": 0}
        if final:
            rid = region_id(p["id"], "final")
            fh = final_hash(p)
            fprev = final_state.get(p["id"], {})
            if existing_src and rid in old and fprev.get("hash") == fh:
                s, e = old[rid]
                chunks.append(existing_src[s:e] + "\n\n")
                new_final[p["id"]] = fprev
            else:
                chunks.append(stub_final(bp, p) + "\n\n")
                new_final[p["id"]] = {"owner": owner, "status": "stub", "hash": fh, "attempts": 0}
    return "".join(chunks).rstrip() + "\n", new_state, new_final


def check_stubs(src, bp, tier="prototype"):
    """Validate the planner's typed stubs (of one tier). Returns a list of problems (empty = OK)."""
    import ast
    problems = []
    regs = regions(src)
    for p in bp["parts"]:
        if p.get("owner", "qwen") == "auto":
            continue
        pid = region_id(p["id"], tier)
        fn = fn_name(pid)
        body = get_region(src, pid)
        if body is None:
            problems.append(f"{pid}: no FACTORY region in build.py")
            continue
        try:
            tree = ast.parse(body)
        except SyntaxError as exc:
            problems.append(f"{pid}: syntax error line {exc.lineno}: {exc.msg}")
            continue
        funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn]
        if not funcs:
            problems.append(f"{pid}: region must define {fn}")
            continue
        f = funcs[0]
        if [a.arg for a in f.args.args] != ["bp"] or ast.unparse(f.args.args[0].annotation or ast.Constant(None)) != "PartSpec":
            problems.append(f"{pid}: signature must be {fn}(bp: PartSpec) -> Object")
        if f.returns is None or ast.unparse(f.returns) != "Object":
            problems.append(f"{pid}: return type must be Object")
        doc = ast.get_docstring(f) or ""
        for key in ("Input:", "Output:", "Build:"):
            if key not in doc:
                problems.append(f"{pid}: docstring needs an '{key}' section")
        for inner in [n for n in ast.walk(f) if isinstance(n, ast.FunctionDef) and n is not f]:
            missing = [a.arg for a in inner.args.args if a.annotation is None]
            if missing or inner.returns is None:
                problems.append(f"{pid}: helper {inner.name} needs type hints on every argument and the return")
    del regs
    return problems
