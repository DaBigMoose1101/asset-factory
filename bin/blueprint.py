"""Blueprint validation and build.py scaffolding. Standard library only."""
import hashlib
import json
import re

OWNERS = {"qwen", "claude", "auto"}
ROLES = {"visual", "component"}
SHAPES = {"box", "cylinder", "cone", "sphere", "tube"}
SLUG = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
BEGIN, END = "# FACTORY:BEGIN ", "# FACTORY:END "


def fn_name(pid):
    return "build_" + re.sub(r"\W", "_", pid)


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
    for s in bp.get("sockets", []):
        if s.get("group") not in groups:
            err.append(f"socket {s.get('name')}: group {s.get('group')!r} is not defined")
        if not _vec3(s.get("location")):
            err.append(f"socket {s.get('name')}: location must be [x, y, z]")
    if len(bp["parts"]) > 40:
        warn.append(f"{len(bp['parts'])} parts; consider splitting the asset")
    return err, warn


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


def scaffold(bp, existing_src=None, state=None):
    """Return (build_py_source, parts_state). Keeps code for parts whose blueprint entry is unchanged."""
    state = state or {}
    old = regions(existing_src) if existing_src else {}
    chunks = [HEADER.format(asset=bp["asset"])]
    new_state = {}
    for p in bp["parts"]:
        h = part_hash(p)
        owner = p.get("owner", "qwen")
        prev = state.get(p["id"], {})
        keep = existing_src and p["id"] in old and prev.get("hash") == h
        if owner == "auto":
            new_state[p["id"]] = {"owner": "auto", "status": "pass" if keep else "pending",
                                  "hash": h, "attempts": 0}
            continue
        if keep:
            s, e = old[p["id"]]
            chunks.append(existing_src[s:e] + "\n\n")
            new_state[p["id"]] = prev
        else:
            chunks.append(stub(p) + "\n\n")
            new_state[p["id"]] = {"owner": owner, "status": "stub", "hash": h, "attempts": 0}
    return "".join(chunks).rstrip() + "\n", new_state


def check_stubs(src, bp):
    """Validate the planner's typed stubs. Returns a list of problems (empty = OK)."""
    import ast
    problems = []
    regs = regions(src)
    for p in bp["parts"]:
        if p.get("owner", "qwen") == "auto":
            continue
        pid, fn = p["id"], fn_name(p["id"])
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
