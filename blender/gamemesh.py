"""Game meshes from the final tier: one mesh per export group, shared by uv/bake/texture/finalize/export.

The uv stage builds the final parts (runner.build_all with tier "final"), joins them per group with
`build_groups`, unwraps them and saves final/stage_uv.blend. Every later stage opens the previous
stage's .blend, so the geometry is built once and every stage sees the same meshes.

Scene layout of a stage .blend:
  collection GAME        SM_<asset>_<group> meshes (pivot = object origin, parent chain kept)
  collection COMPONENTS  CMP_<asset>_<part> hitboxes (never unwrapped or textured)
  custom props on each game mesh: af_group
"""
import json
import os

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
from mathutils import Vector

import afkit as K

GAME, COMPONENTS = "GAME", "COMPONENTS"


def _coll(name):
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
    return coll


def _move_to(ob, coll):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)


def clean(ob, weld, angle_deg):
    """Weld, drop degenerate and loose geometry, fix normals, hard edges by angle. Keeps quads/n-gons
    (unwrapping prefers them); finalize triangulates."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, dist=weld * 0.1, edges=bm.edges)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    K.shade_auto(ob, angle_deg)


def group_of(part, ob, groups):
    g = part.get("group", next(iter(groups)))
    # mirror_x copies of a left-side part go to the matching right-side group (thigh_l -> thigh_r)
    if ob.get("af_mirrored") and g.endswith("_l") and g[:-2] + "_r" in groups:
        g = g[:-2] + "_r"
    return g


def groups_of(bp):
    return bp.get("groups") or {"main": {"pivot": [0, 0, 0]}}


def build_groups(placed, bp, cfg):
    """Join placed final parts into SM_<asset>_<group> meshes with pivots and parents.
    Returns (meshes {group: ob}, components [ob])."""
    asset = bp["asset"]
    pcfg = cfg.get("prep", {})
    weld = pcfg.get("weld_m", 0.0005)
    angle = pcfg.get("hard_edge_deg", 40)
    groups = groups_of(bp)
    game, comp_coll = _coll(GAME), _coll(COMPONENTS)

    by_group, comps = {}, []
    for part, ob, _ in placed:
        if part.get("role") == "component":
            comps.append((part, ob))
        else:
            by_group.setdefault(group_of(part, ob, groups), []).append(ob)

    meshes = {}
    for g in [g for g in groups if g in by_group] + [g for g in by_group if g not in groups]:
        ob = K.join(f"SM_{asset}_{g}", by_group[g])
        clean(ob, weld, angle)
        pivot = Vector(groups.get(g, {}).get("pivot", [0, 0, 0]))
        K.move(ob, -pivot.x, -pivot.y, -pivot.z)
        ob.location = pivot
        ob["af_group"] = g
        _move_to(ob, game)
        meshes[g] = ob

    bpy.context.view_layer.update()          # matrix_world is stale until the depsgraph runs
    for g, spec in groups.items():
        parent = spec.get("parent")
        if parent and g in meshes and parent in meshes:
            child, par = meshes[g], meshes[parent]
            world = child.matrix_world.copy()
            child.parent = par
            child.matrix_parent_inverse = par.matrix_world.inverted()
            bpy.context.view_layer.update()
            child.matrix_world = world

    comp_objs = []
    for i, (part, ob) in enumerate(comps):
        ob.name = f"CMP_{asset}_{part['id']}" + ("" if ob.get("af_base") else f"_{i}")
        ob["af_component"] = part["id"]
        _move_to(ob, comp_coll)
        comp_objs.append(ob)
    for o in list(bpy.data.objects):          # anything else the build left behind
        if o.type == "MESH" and o not in meshes.values() and o not in comp_objs:
            K.delete(o)
    bpy.context.view_layer.update()
    return meshes, comp_objs


def game_meshes():
    """{group: ob} of the game meshes in an opened stage .blend, in collection order."""
    coll = bpy.data.collections.get(GAME)
    if coll is None:
        raise RuntimeError("no GAME collection: this .blend was not made by the uv stage")
    return {o["af_group"]: o for o in coll.objects if o.type == "MESH" and "af_group" in o}


def components():
    coll = bpy.data.collections.get(COMPONENTS)
    return [o for o in coll.objects if o.type == "MESH"] if coll else []


def open_stage(job, name):
    path = os.path.join(job, "final", f"stage_{name}.blend")
    if not os.path.exists(path):
        raise RuntimeError(f"final/stage_{name}.blend is missing: run `af.py {name}` first")
    bpy.ops.wm.open_mainfile(filepath=path)
    return path


def save_stage(job, name):
    path = os.path.join(job, "final", f"stage_{name}.blend")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1 backups
    bpy.ops.wm.save_as_mainfile(filepath=path, check_existing=False)
    return path


def texture_sets(bp, meshes):
    """[{name, materials, resolution}] with every visual material in exactly one set.

    The planner's `texture_sets` when given; otherwise one set "main" sized from the surface area and
    target texel density (power of two, capped at target.max_texture).
    """
    tgt = bp.get("target") or {}
    sets = bp.get("texture_sets")
    if sets:
        return [dict(s, resolution=int(s.get("resolution", 2048))) for s in sets]
    mats = []
    for ob in meshes.values():
        for m in ob.data.materials:
            if m is not None and m.name not in mats:
                mats.append(m.name)
    area = sum(p.area for ob in meshes.values() for p in ob.data.polygons)
    tpm = tgt.get("texel_px_per_m", 512)
    side = (area * tpm * tpm / 0.65) ** 0.5            # ~65 % of the square ends up covered
    res = 256
    while res < side and res < tgt.get("max_texture", 4096):
        res *= 2
    return [{"name": "main", "materials": mats, "resolution": res}]


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_profile(bp):
    """The engine profile (local/engines/<engine>.json) for the blueprint's target, tier overrides applied."""
    tgt = bp.get("target") or {}
    engine = tgt.get("engine", "gltf")
    path = os.path.join(ROOT, "local", "engines", f"{engine}.json")
    with open(path) as fh:
        prof = json.load(fh)
    over = (prof.get("tiers") or {}).get(tgt.get("tier", "mid"), {})
    for k, v in over.items():
        prof[k] = dict(prof.get(k, {}), **v) if isinstance(v, dict) else v
    if "lightmap_uv" in tgt:
        prof["lightmap_uv"] = bool(tgt["lightmap_uv"])
    if tgt.get("lod_ratios"):
        prof["lods"] = dict(prof.get("lods", {}), ratios=[1.0] + [float(r) for r in tgt["lod_ratios"]])
    return prof


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(data, fh, indent=1)
