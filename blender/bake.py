"""Bake stage: high-poly bake source, then normal / AO / curvature maps per texture set.

High-poly: a copy of each game mesh with an angle-limited bevel on exactly its hard edges (so the
low-poly's hard edges read as soft, chamfered edges) and weighted normals (flat faces stay flat).
Bakes go selected-to-active from the high-poly onto the low-poly in Cycles:
  normal     tangent space, OpenGL (+Y); the export flips green for DirectX engines
  ao         ambient occlusion of the whole asset (parts occlude each other)
  curvature  per-vertex convexity of the high-poly (0 = concave, 0.5 = flat, 1 = convex), via emission
Each mesh bakes into the shared set image with no margin; one dilation pass at the end pads every
island, so no mesh's margin paints over another mesh's texels.
Output: final/bake/<set>_<map>.png (normal 16-bit) and bake.json.
"""
import math
import os

import bpy  # bpy first: bmesh needs it when bpy is a module
import bmesh
import numpy as np

import afkit as K
import gamemesh as GM

MAPS = ("normal", "ao", "curvature")


# ------------------------------------------------------------------ cycles

def setup_cycles(cfg):
    bcfg = cfg.get("bake", {})
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    want = bcfg.get("device", "GPU").upper()
    used = "CPU"
    if want != "CPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = "GPU"
                used = kind
                break
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 0
    return used


# ------------------------------------------------------------------ high-poly

def high_poly(ob, cfg):
    """Bevelled, weighted-normal copy of a game mesh, in the same world position."""
    bcfg = cfg.get("bake", {})
    angle = cfg.get("prep", {}).get("hard_edge_deg", 40)
    hp = K.copy(ob, ob.name + "_HP")
    hp.parent = None
    hp.matrix_world = ob.matrix_world.copy()
    for layer in list(hp.data.uv_layers):
        hp.data.uv_layers.remove(layer)
    dims = sorted(ob.dimensions)
    width = min(bcfg.get("bevel_m", 0.012), max(dims[0], 1e-3) * 0.08)
    if width > 0.0005:
        K._apply_modifier(hp, "BEVEL", width=width, segments=bcfg.get("bevel_segments", 3),
                          limit_method="ANGLE", angle_limit=math.radians(angle), use_clamp_overlap=True,
                          profile=0.5)
    for p in hp.data.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(hp.data)
    for e in bm.edges:
        e.smooth = True
    bm.to_mesh(hp.data)
    bm.free()
    K._apply_modifier(hp, "WEIGHTED_NORMAL", mode="FACE_AREA", weight=50, thresh=0.01)
    hp["af_hp_of"] = ob.name
    return hp


def curvature_colors(hp):
    """Per-vertex convexity into a colour attribute `af_curv`."""
    bm = bmesh.new()
    bm.from_mesh(hp.data)
    bm.normal_update()
    vals = []
    for v in bm.verts:
        acc, n = 0.0, 0
        for e in v.link_edges:
            d = e.other_vert(v).co - v.co
            ln = d.length
            if ln > 1e-9:
                acc += v.normal.dot(d) / ln
                n += 1
        vals.append(-acc / n if n else 0.0)            # convex edges: neighbours lie below the normal
    bm.free()
    arr = np.array(vals)
    scale = np.percentile(np.abs(arr), 98) or 1.0
    arr = np.clip(0.5 + 0.5 * arr / scale, 0.0, 1.0)
    attr = hp.data.color_attributes.get("af_curv") or hp.data.color_attributes.new("af_curv", "FLOAT_COLOR", "POINT")
    rgba = np.repeat(arr[:, None], 4, axis=1)
    rgba[:, 3] = 1.0
    attr.data.foreach_set("color", rgba.astype(np.float32).ravel())


def _emit_material(name, attr=None, color=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True if hasattr(mat, "use_nodes") else None
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    if attr:
        ca = nt.nodes.new("ShaderNodeVertexColor")
        ca.layer_name = attr
        nt.links.new(ca.outputs["Color"], em.inputs["Color"])
    elif color is not None:
        em.inputs["Color"].default_value = color
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


# ------------------------------------------------------------------ images

def new_image(name, res, float_buffer=False):
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, res, res, alpha=True, float_buffer=float_buffer)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0.0, 0.0, 0.0, 0.0)
    return img


def target_nodes(objs, img):
    """Make img the active Image Texture node in every material of objs (the bake target)."""
    added = []
    for ob in objs:
        for slot in ob.material_slots:
            mat = slot.material
            if mat is None:
                continue
            if not mat.node_tree:
                mat.use_nodes = True
            nt = mat.node_tree
            node = nt.nodes.get("af_bake_target") or nt.nodes.new("ShaderNodeTexImage")
            node.name = "af_bake_target"
            node.image = img
            node.select = True
            nt.nodes.active = node
            added.append((nt, node))
    return added


def dilate(img, px):
    """Pad baked pixels (alpha > 0) outward by px pixels; empty pixels end opaque."""
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    filled = a[..., 3] > 0.5
    rgb = np.where(filled[..., None], a[..., :3], 0.0)
    for _ in range(px):
        if filled.all():
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros(filled.shape, dtype=np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            sh_f = np.roll(filled, (dy, dx), axis=(0, 1))
            sh_c = np.roll(rgb, (dy, dx), axis=(0, 1))
            acc += sh_c * sh_f[..., None]
            cnt += sh_f
        grow = (~filled) & (cnt > 0)
        rgb[grow] = acc[grow] / cnt[grow][:, None]
        filled = filled | grow
    coverage = float((a[..., 3] > 0.5).mean())
    out = np.concatenate([rgb, np.ones((h, w, 1), dtype=np.float32)], axis=2)
    img.pixels.foreach_set(out.ravel())
    return coverage


def save_image(img, path, depth="8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.filepath_raw = path
    img.file_format = "PNG"
    scene = bpy.context.scene
    st = scene.render.image_settings
    st.file_format = "PNG"
    st.color_mode = "RGB"
    st.color_depth = depth
    img.save_render(path, scene=scene)
    img.filepath_raw = path


# ------------------------------------------------------------------ baking

def _select(objs, active):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def bake_set(ts, lows, hps, cfg, outdir, res):
    bcfg = cfg.get("bake", {})
    names = set(ts["materials"])
    users = [o for o in lows if any(m and m.name in names for m in o.data.materials)]
    scene = bpy.context.scene
    dims = max(max(o.dimensions) for o in users)
    extrusion = bcfg.get("cage_extrusion_m", max(0.01, dims * 0.01))
    result = {}
    for kind in MAPS:
        img = new_image(f"af_{ts['name']}_{kind}", res, float_buffer=kind == "normal")
        nodes = target_nodes(users, img)
        if kind == "curvature":
            curv = _emit_material("af_bake_curv", attr="af_curv")
            saved = {}
            for hp in hps.values():
                saved[hp.name] = [s.material for s in hp.material_slots]
                for s in hp.material_slots:
                    s.material = curv
        scene.cycles.samples = bcfg.get("samples", 64) if kind == "ao" else bcfg.get("normal_samples", 4)
        for low in users:
            hp = hps[low.name]
            _select([hp, low], low)
            kw = dict(type={"normal": "NORMAL", "ao": "AO", "curvature": "EMIT"}[kind],
                      use_selected_to_active=True, cage_extrusion=extrusion, max_ray_distance=extrusion * 4,
                      margin=0, use_clear=False, target="IMAGE_TEXTURES", uv_layer="UVMap")
            if kind == "normal":
                kw.update(normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z")
            bpy.ops.object.bake(**kw)
        if kind == "curvature":
            for hp in hps.values():
                for s, m in zip(hp.material_slots, saved[hp.name]):
                    s.material = m
        if kind == "normal":
            _fill_empty(img, (0.5, 0.5, 1.0))
        cov = dilate(img, bcfg.get("dilate_px", 16))
        path = os.path.join(outdir, f"{ts['name']}_{kind}.png")
        save_image(img, path, "16" if kind == "normal" else "8")
        for nt, node in nodes:
            nt.nodes.remove(node)
        result[kind] = {"path": os.path.basename(path), "coverage_pct": round(100 * cov, 1)}
    return result


def _fill_empty(img, rgb):
    """Normal maps: dilation pads islands, and anything never reached stays flat (0.5, 0.5, 1)."""
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    empty = a[..., 3] <= 0.5
    a[empty, :3] = rgb
    img.pixels.foreach_set(a.ravel())


def run(bp, cfg, job, profile):
    bcfg = cfg.get("bake", {})
    device = setup_cycles(cfg)
    meshes = GM.game_meshes()
    for o in GM.components():
        o.hide_render = True
    sets = GM.texture_sets(bp, meshes)
    hps = {}
    for ob in meshes.values():
        hp = high_poly(ob, cfg)
        curvature_colors(hp)
        hps[ob.name] = hp
    outdir = os.path.join(job, "final", "bake")
    report = {"device": device, "sets": {}, "high_poly_tris": {}}
    for hp in hps.values():
        hp.data.calc_loop_triangles()
        report["high_poly_tris"][hp.name] = len(hp.data.loop_triangles)
    checks = []
    for ts in sets:
        res = int(bcfg.get("test_resolution") or ts["resolution"])
        r = bake_set(ts, list(meshes.values()), hps, cfg, outdir, res)
        report["sets"][ts["name"]] = dict(r, resolution=res)
        for kind, m in r.items():
            checks.append({"name": f"bake_coverage:{ts['name']}:{kind}", "ok": m["coverage_pct"] > 5.0,
                           "detail": f"{m['coverage_pct']} % of the image baked before padding"})
    for hp in hps.values():          # the bake source stays in its own hidden collection for reference
        coll = bpy.data.collections.get("HIGH_POLY") or bpy.data.collections.new("HIGH_POLY")
        if coll.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(coll)
        for c in list(hp.users_collection):
            c.objects.unlink(hp)
        coll.objects.link(hp)
        hp.hide_render = True
    coll = bpy.data.collections.get("HIGH_POLY")
    if coll:
        coll.hide_viewport = True
    GM.write_json(os.path.join(outdir, "bake_report.json"), report)
    return {"bake": report, "checks": checks,
            "summary": f"{device}; " + "; ".join(f"{n}: {', '.join(m for m in MAPS)} at {v['resolution']} px"
                                                 for n, v in report["sets"].items())}
