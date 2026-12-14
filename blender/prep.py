"""Game-ready prep and export. Deterministic: no model is involved after the build.

Per export group: join parts, weld, triangulate, hard edges by angle, box UVs at
a fixed texel scale, set the pivot, convex-hull collision (UCX_), sockets
(SOCKET_), optional LODs. Components (hitboxes / internal modules) go to their
own file. Writes FBX, GLB, .blend and metrics.json.
"""
import json
import os

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
from mathutils import Vector

import afkit as K
import checks


def _clean(ob, weld, angle_deg):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, dist=weld * 0.1, edges=bm.edges)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(ob.data)
    bm.free()
    K.shade_auto(ob, angle_deg)


def _box_uv(ob, texel_scale):
    """World-aligned box projection: 1 UV unit per 1/texel_scale metres. Good for tiling/trim."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        u_i, v_i = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = (co[u_i] * texel_scale, co[v_i] * texel_scale)
    bm.to_mesh(ob.data)
    bm.free()


def _hull(name, src, max_faces=250):
    bm = bmesh.new()
    me = src.data
    for v in me.vertices:
        bm.verts.new(v.co)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    junk = list({g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    hull = K._new(name, bm)
    if len(hull.data.polygons) > max_faces:
        K._apply_modifier(hull, "DECIMATE", ratio=max_faces / len(hull.data.polygons))
    hull.location = src.location
    hull.display_type = "WIRE"
    return hull


def _select_only(objs):
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def run(placed, blueprint, cfg, outdir):
    os.makedirs(outdir, exist_ok=True)
    asset = blueprint["asset"]
    pcfg = cfg.get("prep", {})
    weld = pcfg.get("weld_m", 0.0005)
    angle = pcfg.get("hard_edge_deg", 30)
    texel = pcfg.get("uv_units_per_m", 1.0)
    lods = pcfg.get("lod_ratios", [1.0])
    groups = blueprint.get("groups") or {"main": {"pivot": [0, 0, 0]}}

    by_group, comps = {}, []
    for part, ob, _ in placed:
        if part.get("role") == "component":
            comps.append((part, ob))
        else:
            g = part.get("group", next(iter(groups)))
            # mirror_x copies of a left-side part go to the matching right-side group when the
            # blueprint defines one (mech limbs: thigh_l -> thigh_r), so each side gets its own pivot
            if ob.get("af_mirrored") and g.endswith("_l") and g[:-2] + "_r" in groups:
                g = g[:-2] + "_r"
            by_group.setdefault(g, []).append(ob)

    meshes, colliders, sockets = {}, [], []
    for g, objs in by_group.items():
        ob = K.join(f"SM_{asset}_{g}", objs)
        _clean(ob, weld, angle)
        _box_uv(ob, texel)
        pivot = Vector(groups.get(g, {}).get("pivot", [0, 0, 0]))
        K.move(ob, -pivot.x, -pivot.y, -pivot.z)
        ob.location = pivot
        meshes[g] = ob
        if pcfg.get("collision", True):
            colliders.append(_hull(f"UCX_SM_{asset}_{g}_00", ob))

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

    for s in blueprint.get("sockets", []):
        g = s.get("group")
        if g not in meshes:
            continue
        emp = bpy.data.objects.new(f"SOCKET_{s['name']}", None)
        emp.empty_display_type = "ARROWS"
        emp.empty_display_size = 0.2
        bpy.context.scene.collection.objects.link(emp)
        emp.parent = meshes[g]
        emp.matrix_parent_inverse = meshes[g].matrix_world.inverted()
        emp.location = Vector(s["location"])    # world position via the parent inverse
        sockets.append(emp)
    bpy.context.view_layer.update()

    comp_objs = []
    for part, ob in comps:
        ob.name = f"CMP_{asset}_{part['id']}" + ("" if ob.get("af_base") else f"_{len(comp_objs)}")
        comp_objs.append(ob)

    fbx_kw = dict(pcfg.get("fbx", {}))
    files = {}
    main = list(meshes.values()) + colliders + sockets
    _select_only(main)
    files["fbx"] = os.path.join(outdir, f"SM_{asset}.fbx")
    bpy.ops.export_scene.fbx(filepath=files["fbx"], use_selection=True,
                             object_types={"MESH", "EMPTY"}, **fbx_kw)

    if comp_objs:
        _select_only(comp_objs)
        files["components_fbx"] = os.path.join(outdir, f"CMP_{asset}.fbx")
        bpy.ops.export_scene.fbx(filepath=files["components_fbx"], use_selection=True,
                                 object_types={"MESH"}, **fbx_kw)

    lod_tris = {"LOD0": sum(checks.mesh_stats(o)["tris"] for o in meshes.values())}
    for i, ratio in enumerate(lods[1:], start=1):
        lod_objs = []
        for g, ob in meshes.items():
            c = K.copy(ob, f"SM_{asset}_{g}_LOD{i}")
            c.parent = None
            c.matrix_world = ob.matrix_world.copy()
            K._apply_modifier(c, "DECIMATE", ratio=ratio)
            lod_objs.append(c)
        lod_tris[f"LOD{i}"] = sum(checks.mesh_stats(o)["tris"] for o in lod_objs)
        _select_only(lod_objs)
        files[f"lod{i}_fbx"] = os.path.join(outdir, f"SM_{asset}_LOD{i}.fbx")
        bpy.ops.export_scene.fbx(filepath=files[f"lod{i}_fbx"], use_selection=True,
                                 object_types={"MESH"}, **fbx_kw)
        for o in lod_objs:
            K.delete(o)

    if pcfg.get("glb", True):
        _select_only(list(meshes.values()) + sockets)
        files["glb"] = os.path.join(outdir, f"{asset}.glb")
        bpy.ops.export_scene.gltf(filepath=files["glb"], export_format="GLB", use_selection=True)

    for o in colliders:
        o.hide_set(True)
    files["blend"] = os.path.join(outdir, f"{asset}.blend")
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1 backups
    bpy.ops.wm.save_as_mainfile(filepath=files["blend"], check_existing=False)

    metrics = {
        "asset": asset,
        "groups": {g: {"tris": checks.mesh_stats(o)["tris"],
                       "dims_m": [round(x, 3) for x in o.dimensions],
                       "pivot": list(groups.get(g, {}).get("pivot", [0, 0, 0])),
                       "materials": [m.name for m in o.data.materials if m]}
                   for g, o in meshes.items()},
        "lod_tris": lod_tris,
        "collision_hulls": len(colliders),
        "sockets": [s.name for s in sockets],
        "components": [o.name for o in comp_objs],
        "files": {k: {"path": os.path.basename(v), "kb": round(os.path.getsize(v) / 1024, 1)}
                  for k, v in files.items()},
    }
    with open(os.path.join(outdir, "metrics.json"), "w") as fh:
        json.dump(metrics, fh, indent=2)
    return metrics
