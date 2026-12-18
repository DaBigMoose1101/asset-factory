"""UV stage: seams, unwrap, texel density, packing per texture set, lightmap channel, UV checks.

UV0 ("UVMap"): per texture set, every face whose material belongs to the set shares one 0-1 square.
  islands: smart projection at the hard-edge angle (hard edges always become seams, so baked
  normals do not smear across them), relaxed with a minimum-stretch unwrap (kept only when it does not
  add overlaps), scaled to equal texel density (average islands scale), packed with concave shapes
  and `pad_px` padding at the set's resolution.
UV1 ("lightmap"): one non-overlapping 0-1 square per mesh, for engines that bake lightmaps.

Checks (rasterised at the set resolution, max 1024): overlap, utilisation, texel density spread,
achieved texel density vs target, flipped faces. Layout images: final/uv/uv_<set>.png.
"""
import math
import os

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
import numpy as np

import gamemesh as GM

UV0, UV1 = "UVMap", "lightmap"


# ------------------------------------------------------------------ edit-mode helpers

def _edit(objs):
    _object_mode()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.context.scene.tool_settings.use_uv_select_sync = False


def _object_mode():
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")


def _select_faces(objs, pred):
    """In edit mode: select the faces for which pred(ob, face) is true, in every object."""
    for ob in objs:
        bm = bmesh.from_edit_mesh(ob.data)
        for f in bm.faces:
            f.select_set(bool(pred(ob, f)))
        bm.select_flush_mode()
        bmesh.update_edit_mesh(ob.data)


def _uv_layer(ob, name, active=True):
    uvl = ob.data.uv_layers.get(name) or ob.data.uv_layers.new(name=name)
    if active:
        ob.data.uv_layers.active = uvl
    return uvl


def _snapshot(objs, name):
    return {o.name: _uv_array(o, name).copy() for o in objs}


def _uv_array(ob, name):
    uvl = ob.data.uv_layers[name]
    arr = np.empty(len(ob.data.loops) * 2, dtype=np.float32)
    uvl.uv.foreach_get("vector", arr)
    return arr.reshape(-1, 2)


def _restore(objs, name, snap):
    for o in objs:
        o.data.uv_layers[name].uv.foreach_set("vector", snap[o.name].ravel())
        o.data.update()


# ------------------------------------------------------------------ measuring

def _tris(objs, name, face_pred=None, with_xyz=False):
    """UV triangles (N,3,2), their 3D areas (N,) and an id per source polygon (N,)
    [, world-space corners (N,3,3) when with_xyz]."""
    uvs, areas, ids, xyz = [], [], [], []
    base = 0
    for ob in objs:
        me = ob.data
        me.calc_loop_triangles()
        uv = _uv_array(ob, name)
        scale = ob.matrix_world.to_scale()
        s2 = abs(scale.x * scale.y * scale.z) ** (2.0 / 3.0)
        mats = [m.name if m else "" for m in me.materials]
        for lt in me.loop_triangles:
            if face_pred is not None and not face_pred(mats[lt.material_index] if mats else "", lt):
                continue
            uvs.append(uv[list(lt.loops)])
            areas.append(lt.area * s2)
            ids.append(base + lt.polygon_index)
            if with_xyz:
                mw = ob.matrix_world
                xyz.append([tuple(mw @ me.vertices[v].co) for v in lt.vertices])
        base += len(me.polygons)
    if not uvs:
        empty = (np.zeros((0, 3, 2)), np.zeros(0), np.zeros(0, dtype=np.int64))
        return empty + ((np.zeros((0, 3, 3)),) if with_xyz else ())
    out = (np.array(uvs, dtype=np.float64), np.array(areas), np.array(ids, dtype=np.int64))
    return out + ((np.array(xyz, dtype=np.float64),) if with_xyz else ())


def stretch(tris, xyz):
    """Per-triangle anisotropy of the 3D -> UV map: ratio of the Jacobian's singular values (1 = none)."""
    e1, e2 = xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]
    l1 = np.linalg.norm(e1, axis=1)
    ok = l1 > 1e-12
    ux = np.where(ok[:, None], e1 / np.where(ok, l1, 1)[:, None], 0)
    n = np.cross(e1, e2)
    uy = np.cross(n, ux)
    uy /= np.maximum(np.linalg.norm(uy, axis=1), 1e-12)[:, None]
    P = np.stack([np.stack([l1, np.zeros_like(l1)], 1),
                  np.stack([(e2 * ux).sum(1), (e2 * uy).sum(1)], 1)], 2)        # columns: e1, e2 in 2D
    U = np.stack([tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]], 2)
    det = P[:, 0, 0] * P[:, 1, 1] - P[:, 0, 1] * P[:, 1, 0]
    good = np.abs(det) > 1e-14
    inv = np.zeros_like(P)
    inv[good] = np.linalg.inv(P[good])
    J = U @ inv
    sv = np.linalg.svd(J, compute_uv=False)
    ratio = np.where(good & (sv[:, 1] > 1e-12), sv[:, 0] / np.maximum(sv[:, 1], 1e-12), 1.0)
    return ratio


def _signed_area(t):
    return 0.5 * ((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1])
                  - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1]))


def rasterise(tris, ids, res):
    """Coverage of UV triangles on a res x res grid. Returns (owner id map, overlap mask)."""
    owner = np.full((res, res), -1, dtype=np.int64)
    overlap = np.zeros((res, res), dtype=bool)
    px = tris * res
    for t, fid in zip(px, ids):
        x0, y0 = np.floor(t.min(axis=0)).astype(int)
        x1, y1 = np.ceil(t.max(axis=0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, res), min(y1, res)
        if x1 <= x0 or y1 <= y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        w2 = 1.0 - w0 - w1
        inside = (w0 > 1e-6) & (w1 > 1e-6) & (w2 > 1e-6)
        if not inside.any():
            continue
        sub = owner[y0:y1, x0:x1]
        clash = inside & (sub >= 0) & (sub != fid)
        overlap[y0:y1, x0:x1] |= clash
        sub[inside] = fid
    return owner, overlap


def measure(objs, name, res, face_pred=None, target_tpm=None):
    tris, areas, ids, xyz = _tris(objs, name, face_pred, with_xyz=True)
    if not len(tris):
        return {"faces": 0, "overlap_pct": 0.0, "utilisation_pct": 0.0, "texel_px_per_m": 0.0,
                "density_spread": 0.0, "flipped_pct": 0.0, "out_of_bounds": 0, "stretch_p95": 1.0}, None, None
    grid = min(res, 1024)
    owner, overlap = rasterise(tris, ids, grid)
    covered = int((owner >= 0).sum())
    uv_area = np.abs(_signed_area(tris))
    ok = (areas > 1e-10) & (uv_area > 1e-14)
    dens = np.sqrt(uv_area[ok] / areas[ok]) * res                 # pixels per metre, per triangle
    w = areas[ok]
    order = np.argsort(dens)
    cum = np.cumsum(w[order]) / w.sum()
    p10, p50, p90 = (float(dens[order][np.searchsorted(cum, q)]) for q in (0.1, 0.5, 0.9))
    out = {
        "faces": int(len(np.unique(ids))),
        "overlap_pct": round(100.0 * overlap.sum() / max(covered, 1), 3),
        "utilisation_pct": round(100.0 * covered / (grid * grid), 1),
        "texel_px_per_m": round(p50, 1),
        "density_spread": round(p90 / max(p10, 1e-9) - 1.0, 3),
        "flipped_pct": round(100.0 * float((_signed_area(tris) < 0).sum()) / len(tris), 2),
        "out_of_bounds": int(((tris < -1e-4) | (tris > 1 + 1e-4)).any(axis=(1, 2)).sum()),
    }
    st = stretch(tris, xyz)[ok]
    cum_order = np.argsort(st)
    cw = np.cumsum(w[cum_order]) / w.sum()
    out["stretch_p95"] = round(float(st[cum_order][min(np.searchsorted(cw, 0.95), len(st) - 1)]), 3)
    if target_tpm:
        out["texel_target"] = target_tpm
    return out, owner, overlap


PALETTE = [(0.85, 0.45, 0.35), (0.35, 0.6, 0.85), (0.5, 0.8, 0.4), (0.9, 0.75, 0.3), (0.7, 0.45, 0.85),
           (0.35, 0.8, 0.75), (0.85, 0.5, 0.65), (0.6, 0.6, 0.6)]


def layout_image(owner, overlap, path, poly_mat=None):
    """Islands coloured by material (PALETTE order = the set's material list), island outlines dark,
    overlaps red, empty space near black. Rows bottom-up like the UV square."""
    res = owner.shape[0]
    covered = owner >= 0
    rgba = np.zeros((res, res, 4), dtype=np.float32)
    rgba[..., 3] = 1.0
    rgba[..., :3] = 0.06
    if covered.any():
        if poly_mat is None:
            poly_mat = np.zeros(int(owner.max()) + 1, dtype=np.int64)
        pal = np.array(PALETTE, dtype=np.float32)
        mats = poly_mat[np.clip(owner, 0, len(poly_mat) - 1)] % len(pal)
        rgba[covered, :3] = pal[mats[covered]]
        edge = np.zeros_like(covered)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            edge |= covered & ~np.roll(covered, (dy, dx), axis=(0, 1))
        rgba[edge, :3] *= 0.35
    rgba[overlap, :3] = (1.0, 0.0, 0.0)
    img = bpy.data.images.new(os.path.basename(path), res, res, alpha=True)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save()
    bpy.data.images.remove(img)


def poly_materials(objs, names):
    """Material index (in names) per polygon, concatenated in _tris order."""
    out = []
    for ob in objs:
        mats = [m.name if m else "" for m in ob.data.materials]
        out += [names.index(mats[p.material_index]) if mats and mats[p.material_index] in names else 0
                for p in ob.data.polygons]
    return np.array(out, dtype=np.int64)


# ------------------------------------------------------------------ unwrapping

def _seams_from_uv(objs, eps=1e-5):
    """Mark a seam on every edge whose two faces disagree about its UVs (smart-project island borders).
    Done by hand: uv.seams_from_islands depends on the UV editor's selection state and misses them
    in background mode."""
    for ob in objs:
        bm = bmesh.from_edit_mesh(ob.data)
        uvl = bm.loops.layers.uv.active
        for e in bm.edges:
            if len(e.link_loops) != 2:
                continue
            l1, l2 = e.link_loops
            # the two loops run in opposite directions along the edge
            a1, b1 = l1[uvl].uv, l1.link_loop_next[uvl].uv
            a2, b2 = l2.link_loop_next[uvl].uv, l2[uvl].uv
            if (a1 - a2).length > eps or (b1 - b2).length > eps:
                e.seam = True
        bmesh.update_edit_mesh(ob.data)


def _hard_edge_seams(objs):
    for ob in objs:
        bm = bmesh.from_edit_mesh(ob.data)
        for e in bm.edges:
            if not e.smooth or e.is_boundary:
                e.seam = True
        bmesh.update_edit_mesh(ob.data)


def unwrap_set(objs, ts, cfg):
    """UV0 for the faces of one texture set across objs."""
    ucfg = cfg.get("uv", {})
    res = ts["resolution"]
    names = set(ts["materials"])
    in_set = lambda ob, f: (ob.data.materials[f.material_index].name  # noqa: E731
                            if ob.data.materials and ob.data.materials[f.material_index] else "") in names
    angle = math.radians(min(ucfg.get("project_angle_deg", 60), cfg.get("prep", {}).get("hard_edge_deg", 40) + 20))
    _edit(objs)
    _select_faces(objs, in_set)
    bpy.ops.uv.smart_project(angle_limit=angle, island_margin=0.0, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    _seams_from_uv(objs)
    _hard_edge_seams(objs)
    _object_mode()
    snap = _snapshot(objs, UV0)
    pred = lambda mat, lt: mat in names  # noqa: E731
    method = ucfg.get("relax", "MINIMUM_STRETCH")
    relaxed = False
    if method:
        before = measure(objs, UV0, 512, pred)[0]
        _edit(objs)
        _select_faces(objs, in_set)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method=method, fill_holes=True, correct_aspect=True, margin=0.0,
                          **({"iterations": ucfg.get("iterations", 10), "no_flip": True}
                             if method == "MINIMUM_STRETCH" else {}))
        _object_mode()
        after = measure(objs, UV0, 512, pred)[0]
        ts["_relax"] = {k: (before[k], after[k]) for k in ("overlap_pct", "flipped_pct", "stretch_p95",
                                                            "density_spread")}
        if (after["overlap_pct"] > before["overlap_pct"] + 0.05 or after["flipped_pct"] > before["flipped_pct"] + 0.5
                or after["stretch_p95"] > max(before["stretch_p95"] * 1.25, ucfg.get("max_stretch_p95", 2.5))):
            _restore(objs, UV0, snap)
        else:
            relaxed = True
    pad = ucfg.get("pad_px", 8) / res
    _edit(objs)
    _select_faces(objs, in_set)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True,
                            margin_method="FRACTION", margin=pad, shape_method="CONCAVE")
    _object_mode()
    return relaxed


def lightmap(ob, cfg):
    ucfg = cfg.get("uv", {})
    res = ucfg.get("lightmap_res", 256)
    uvl = _uv_layer(ob, UV1)
    _edit([ob])
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION",
                            margin=ucfg.get("lightmap_pad_px", 4) / res, shape_method="CONCAVE")
    _object_mode()
    ob.data.uv_layers.active = ob.data.uv_layers[UV0]
    ob.data.uv_layers[UV0].active_render = True
    return uvl


# ------------------------------------------------------------------ stage

def check(name, ok, detail):
    return {"name": name, "ok": bool(ok), "detail": detail}


def run(meshes, bp, cfg, outdir, profile):
    ucfg = cfg.get("uv", {})
    tgt = bp.get("target") or {}
    tpm = tgt.get("texel_px_per_m", 512)
    objs = list(meshes.values())
    for ob in objs:
        for layer in list(ob.data.uv_layers):
            ob.data.uv_layers.remove(layer)
        _uv_layer(ob, UV0)
    sets = GM.texture_sets(bp, meshes)
    report = {"sets": {}, "lightmap": {}, "checks": []}
    for ts in sets:
        names = set(ts["materials"])
        users = [o for o in objs if any(m and m.name in names for m in o.data.materials)]
        if not users:
            report["checks"].append(check(f"set_used:{ts['name']}", False, "no mesh uses this texture set"))
            continue
        relaxed = unwrap_set(users, ts, cfg)
        pred = lambda mat, lt, names=names: mat in names  # noqa: E731
        m, owner, overlap = measure(users, UV0, ts["resolution"], pred, tpm)
        m.update(resolution=ts["resolution"], materials=ts["materials"], relaxed=relaxed, relax=ts.pop("_relax", None),
                 meshes=[o.name for o in users])
        report["sets"][ts["name"]] = m
        if owner is not None:
            layout_image(owner, overlap, os.path.join(outdir, f"uv_{ts['name']}.png"),
                         poly_materials(users, list(ts["materials"])))
        n = ts["name"]
        report["checks"] += [
            check(f"uv_overlap:{n}", m["overlap_pct"] <= ucfg.get("max_overlap_pct", 0.5),
                  f"{m['overlap_pct']} % of covered pixels overlap"),
            check(f"uv_utilisation:{n}", m["utilisation_pct"] >= ucfg.get("min_utilisation_pct", 45),
                  f"{m['utilisation_pct']} % of the square is used"),
            check(f"uv_density_spread:{n}", m["density_spread"] <= ucfg.get("max_density_spread", 0.35),
                  f"p90/p10 texel density - 1 = {m['density_spread']} (stretch inside islands)"),
            check(f"uv_texel_density:{n}", m["texel_px_per_m"] >= ucfg.get("min_density_ratio", 0.8) * tpm,
                  f"{m['texel_px_per_m']} px/m at {ts['resolution']} px, target {tpm}: "
                  + ("ok" if m["texel_px_per_m"] >= 0.8 * tpm else
                     f"raise this set's resolution to {min(8192, ts['resolution'] * 2)} or split the set")),
            check(f"uv_bounds:{n}", m["out_of_bounds"] == 0, f"{m['out_of_bounds']} triangles outside 0-1"),
            check(f"uv_stretch:{n}", m["stretch_p95"] <= ucfg.get("max_stretch_p95", 2.5),
                  f"95 % of the surface has anisotropic stretch <= {m['stretch_p95']} (1 = none)"),
        ]
    if profile.get("lightmap_uv", True) and tgt.get("lightmap_uv", True):
        for g, ob in meshes.items():
            lightmap(ob, cfg)
            m, owner, overlap = measure([ob], UV1, ucfg.get("lightmap_res", 256))
            report["lightmap"][g] = m
            report["checks"].append(check(f"lightmap_overlap:{g}", m["overlap_pct"] <= 0.5,
                                          f"{m['overlap_pct']} % overlap in UV1"))
    for ob in objs:
        ob.data.uv_layers.active = ob.data.uv_layers[UV0]
    report["texture_sets"] = sets
    return report
