"""Finalize stage (engine-agnostic): triangulate, collision hulls, sockets, LODs, optional rigid rig.

Scene after this stage (final/stage_finalize.blend), named generically; export applies engine names:
  GAME        SM_<asset>_<group> meshes, triangulated, one material per texture set
  COLLISION   COL_<group> convex hulls (custom prop af_collision_of = mesh name)
  SOCKETS     SOCKET_<name> empties parented to their group mesh (custom prop af_socket)
  LOD<n>      SM_<asset>_<group>_LOD<n> copies (custom props af_lod, af_lod_of)
  RIG         Armature + SK_<asset> (one skinned mesh, 100 % weights per group bone) when rig: rigid
  COMPONENTS  CMP_ hitboxes (unchanged)
LODs: collapse decimation at the profile's ratios. Each LOD must keep the silhouette (IoU of three
orthographic projections against LOD0 >= lod_iou[i]); a LOD that fails is retried at a higher ratio.
"""
import math

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import afkit as K
import gamemesh as GM
import uv as UV


def _coll(name):
    return GM._coll(name)


def triangulate(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def tri_count(objs):
    n = 0
    for o in objs:
        o.data.calc_loop_triangles()
        n += len(o.data.loop_triangles)
    return n


def hull(name, src, max_faces=250):
    bm = bmesh.new()
    mw = src.matrix_world
    for v in src.data.vertices:
        bm.verts.new(mw @ v.co)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    junk = list({g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    ob = K._new(name, bm)
    if len(ob.data.polygons) > max_faces:
        K._apply_modifier(ob, "DECIMATE", ratio=max_faces / len(ob.data.polygons))
    # same pivot as the mesh it collides for
    piv = mw.translation
    K.move(ob, -piv.x, -piv.y, -piv.z)
    ob.location = piv
    ob.display_type = "WIRE"
    ob["af_collision_of"] = src.name
    ob["af_group"] = src.get("af_group", "")
    return ob


# ------------------------------------------------------------------ silhouettes

def silhouettes(objs, res=256, bounds=None):
    """Binary masks of the world-space triangles projected along X, Y and Z."""
    tris = []
    for o in objs:
        mw = o.matrix_world
        me = o.data
        me.calc_loop_triangles()
        co = np.array([mw @ v.co for v in me.vertices])
        idx = np.array([lt.vertices[:] for lt in me.loop_triangles], dtype=np.int64)
        if len(idx):
            tris.append(co[idx])
    tris = np.concatenate(tris) if tris else np.zeros((0, 3, 3))
    if bounds is None:
        lo, hi = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
        pad = (hi - lo).max() * 0.02
        bounds = (lo - pad, hi + pad)
    lo, hi = bounds
    masks = []
    for drop in range(3):
        keep = [i for i in range(3) if i != drop]
        span = (hi[keep] - lo[keep]).max() or 1.0
        t2 = (tris[:, :, keep] - lo[keep]) / span
        ids = np.zeros(len(t2), dtype=np.int64)
        # every triangle counts for coverage; ccw/cw does not matter for a silhouette
        owner, _ = UV.rasterise(_ccw(t2), ids, res)
        masks.append(owner >= 0)
    return masks, bounds


def _ccw(t):
    area = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])
    flip = area < 0
    t = t.copy()
    t[flip] = t[flip][:, [0, 2, 1]]
    return t


def iou(a_masks, b_masks):
    vals = []
    for a, b in zip(a_masks, b_masks):
        union = (a | b).sum()
        vals.append(float((a & b).sum() / union) if union else 1.0)
    return min(vals)


# ------------------------------------------------------------------ LODs

def make_lod(meshes, ratio, level):
    coll = _coll(f"LOD{level}")
    out = {}
    for g, ob in meshes.items():
        c = K.copy(ob, f"{ob.name}_LOD{level}")
        for cc in list(c.users_collection):
            cc.objects.unlink(c)
        coll.objects.link(c)
        c.parent = None
        c.matrix_world = ob.matrix_world.copy()
        if ratio < 1.0:
            K._apply_modifier(c, "DECIMATE", decimate_type="COLLAPSE", ratio=ratio, use_symmetry=True,
                              symmetry_axis="X", use_collapse_triangulate=True)
        c["af_lod"] = level
        c["af_lod_of"] = ob.name
        c["af_group"] = g
        out[g] = c
    return out


def lods(meshes, profile, cfg):
    fcfg = cfg.get("finalize", {})
    style = (profile.get("lods") or {}).get("style", "files")
    if style == "none":
        return [], {"style": "none"}
    ratios = (profile.get("lods") or {}).get("ratios", [1.0, 0.5, 0.25])[1:]
    gates = fcfg.get("lod_iou", [0.97, 0.93, 0.9])
    base_masks, bounds = silhouettes(list(meshes.values()))
    base_tris = tri_count(meshes.values())
    report, levels = [], []
    for i, ratio in enumerate(ratios, start=1):
        gate = gates[min(i - 1, len(gates) - 1)]
        r = ratio
        while True:
            lod = make_lod(meshes, r, i)
            score = iou(base_masks, silhouettes(list(lod.values()), bounds=bounds)[0])
            if score >= gate or r >= 0.95:
                break
            for o in lod.values():
                K.delete(o)
            r = min(0.95, r + 0.1)
        tris = tri_count(lod.values())
        uv_ok = all(_uv_in_bounds(o) for o in lod.values())
        report.append({"level": i, "ratio_planned": ratio, "ratio_used": round(r, 2), "tris": tris,
                       "tri_ratio": round(tris / max(base_tris, 1), 3), "iou": round(score, 4), "gate": gate,
                       "uv_in_bounds": uv_ok})
        levels.append(lod)
    return levels, {"style": style, "lod0_tris": base_tris, "levels": report}


def _uv_in_bounds(ob):
    if UV.UV0 not in ob.data.uv_layers:
        return False
    a = UV._uv_array(ob, UV.UV0)
    return bool(len(a) == 0 or ((a > -1e-3) & (a < 1 + 1e-3)).all())


# ------------------------------------------------------------------ rig

def rigid_rig(meshes, bp, sockets):
    """Armature with one bone per group at its pivot, and one skinned mesh weighted 100 % per group."""
    groups = GM.groups_of(bp)
    coll = _coll("RIG")
    arm_data = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new("Armature", arm_data)
    coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    size = max(max(o.dimensions) for o in meshes.values())
    bones = {}
    for g in meshes:
        b = arm_data.edit_bones.new(g)
        head = Vector(groups.get(g, {}).get("pivot", [0, 0, 0]))
        b.head = head
        b.tail = head + Vector((0, 0, max(0.05, size * 0.08)))
        b.use_deform = True
        bones[g] = b
    for g, b in bones.items():
        parent = groups.get(g, {}).get("parent")
        if parent in bones:
            b.parent = bones[parent]
            b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = []
    for g, ob in meshes.items():
        c = K.copy(ob, f"skin_{g}")
        c.parent = None
        c.matrix_world = ob.matrix_world.copy()
        K.bake_transform(c)
        vg = c.vertex_groups.new(name=g)
        vg.add(list(range(len(c.data.vertices))), 1.0, "REPLACE")
        parts.append(c)
    skin = _join_keep_groups(f"SK_{bp['asset']}", parts)
    for cc in list(skin.users_collection):
        cc.objects.unlink(skin)
    coll.objects.link(skin)
    skin.parent = arm
    mod = skin.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    bone_sockets = []
    for s in sockets:
        g = s.parent["af_group"] if s.parent is not None and "af_group" in s.parent else None
        if g:
            bone_sockets.append({"name": s["af_socket"], "bone": g,
                                 "location": [round(x, 5) for x in (s.matrix_world.translation
                                                                    - Vector(groups.get(g, {}).get("pivot", [0, 0, 0])))]})
    return arm, skin, {"bones": list(bones), "skin_tris": tri_count([skin]), "sockets": bone_sockets}


def _join_keep_groups(name, objs):
    """Join meshes keeping vertex groups and UV layers (bpy join; afkit.join drops vertex groups)."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


# ------------------------------------------------------------------ stage

def run(bp, cfg, job, profile):
    meshes = GM.game_meshes()
    for ob in meshes.values():
        triangulate(ob)
    checks = []
    col = _coll("COLLISION")
    hulls = []
    if (profile.get("collision") or {}).get("style", "ucx") != "none":
        for g, ob in meshes.items():
            h = hull(f"COL_{g}", ob)
            for c in list(h.users_collection):
                c.objects.unlink(h)
            col.objects.link(h)
            hulls.append(h)
    bpy.context.view_layer.update()
    sock_coll = _coll("SOCKETS")
    sockets = []
    for s in bp.get("sockets", []):
        g = s.get("group")
        if g not in meshes:
            checks.append({"name": f"socket:{s['name']}", "ok": False, "detail": f"group {g!r} has no mesh"})
            continue
        emp = bpy.data.objects.new(f"SOCKET_{s['name']}", None)
        emp.empty_display_type = "ARROWS"
        emp.empty_display_size = 0.2
        sock_coll.objects.link(emp)
        emp.parent = meshes[g]
        emp.matrix_parent_inverse = meshes[g].matrix_world.inverted()
        emp.location = Vector(s["location"])
        emp["af_socket"] = s["name"]
        sockets.append(emp)
    bpy.context.view_layer.update()

    levels, lod_report = lods(meshes, profile, cfg)
    for lv in lod_report.get("levels", []):
        checks.append({"name": f"lod{lv['level']}_silhouette", "ok": lv["iou"] >= lv["gate"],
                       "detail": f"IoU {lv['iou']} (gate {lv['gate']}) at ratio {lv['ratio_used']}, {lv['tris']} tris"})
        checks.append({"name": f"lod{lv['level']}_uv", "ok": lv["uv_in_bounds"], "detail": "UVs inside 0-1"})

    rig = None
    if bp.get("rig") == "rigid":
        _, _, rig = rigid_rig(meshes, bp, sockets)
        checks.append({"name": "rig_bones", "ok": len(rig["bones"]) == len(meshes),
                       "detail": f"{len(rig['bones'])} bones for {len(meshes)} groups"})
    groups = {g: {"tris": tri_count([o]), "dims_m": [round(x, 3) for x in o.dimensions],
                  "pivot": [round(x, 4) for x in o.matrix_world.translation],
                  "parent": o.parent["af_group"] if o.parent is not None and "af_group" in o.parent else None,
                  "materials": [m.name for m in o.data.materials if m]} for g, o in meshes.items()}
    lod0 = sum(v["tris"] for v in groups.values())
    cap = (bp.get("budget") or {}).get("tris_final")
    if cap:
        checks.append({"name": "final_tri_budget", "ok": lod0 <= cap * 1.02, "detail": f"{lod0} tris, budget {cap}"})
    report = {"groups": groups, "lod0_tris": lod0, "lods": lod_report, "collision_hulls": len(hulls),
              "sockets": [s.name for s in sockets], "components": [o.name for o in GM.components()], "rig": rig}
    GM.write_json(f"{job}/final/finalize/finalize_report.json", report)
    lod_txt = ", ".join(f"LOD{lv['level']} {lv['tris']} (IoU {lv['iou']})" for lv in lod_report.get("levels", []))
    return {"finalize": report, "checks": checks,
            "summary": f"LOD0 {lod0} tris" + (f"; {lod_txt}" if lod_txt else "; no LODs")
                       + f"; {len(hulls)} hulls; {len(sockets)} sockets"
                       + (f"; rig {len(rig['bones'])} bones" if rig else "")}
