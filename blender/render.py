"""Contact-sheet renders: front, right, top (orthographic) and a 3/4 perspective, 2x2.

Workbench is used because it is fast and deterministic. If it cannot start
(no GPU context), Cycles on the CPU at a few samples is used instead.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

# Distinct, nameable colours so a vision model can be told "turret = red".
PALETTE = [
    ("red", (0.85, 0.10, 0.10)), ("blue", (0.10, 0.25, 0.90)), ("yellow", (0.95, 0.85, 0.10)),
    ("green", (0.10, 0.70, 0.20)), ("magenta", (0.85, 0.10, 0.75)), ("cyan", (0.10, 0.80, 0.85)),
    ("orange", (0.95, 0.50, 0.05)), ("purple", (0.45, 0.15, 0.75)), ("lime", (0.60, 0.95, 0.20)),
    ("pink", (0.98, 0.55, 0.70)), ("brown", (0.45, 0.28, 0.12)), ("white", (0.92, 0.92, 0.92)),
    ("navy", (0.05, 0.08, 0.40)), ("olive", (0.45, 0.45, 0.10)), ("teal", (0.05, 0.45, 0.45)),
    ("grey", (0.40, 0.40, 0.40)),
]


def part_colors(part_ids):
    return {pid: PALETTE[i % len(PALETTE)] for i, pid in enumerate(part_ids)}


def _bounds(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector((min(p[i] for p in pts) for i in range(3)))
    hi = Vector((max(p[i] for p in pts) for i in range(3)))
    return lo, hi


def _camera(scene, name, ortho, loc, rot=None, target=None, ortho_scale=1.0, lens=50):
    cam_data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = loc
    if target is not None:
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    else:
        cam.rotation_euler = rot
    cam_data.type = "ORTHO" if ortho else "PERSP"
    cam_data.ortho_scale = ortho_scale
    cam_data.lens = lens
    cam_data.clip_end = 10000
    return cam


def _setup_engine(scene, engine, color_mode):
    scene.render.engine = engine
    if engine == "BLENDER_WORKBENCH":
        sh = scene.display.shading
        sh.light = "STUDIO"
        sh.color_type = "OBJECT" if color_mode == "parts" else "MATERIAL"
        sh.show_cavity = True
        sh.show_object_outline = True
        sh.object_outline_color = (0.0, 0.0, 0.0)
        sh.background_type = "VIEWPORT"
        sh.background_color = (0.82, 0.84, 0.86)
    else:
        scene.cycles.device = "CPU"
        scene.cycles.samples = 8
        scene.cycles.use_denoising = False
        world = scene.world or bpy.data.worlds.new("af_world")
        scene.world = world
        world.color = (0.8, 0.82, 0.85)
        if world.node_tree is not None:
            bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
            if bg is not None:
                bg.inputs["Color"].default_value = (0.8, 0.82, 0.85, 1.0)
                bg.inputs["Strength"].default_value = 1.0
        if not any(o.type == "LIGHT" for o in scene.objects):
            sun = bpy.data.lights.new("af_sun", "SUN")
            sun.energy = 3.0
            so = bpy.data.objects.new("af_sun", sun)
            so.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
            scene.collection.objects.link(so)


def _cycles_part_materials(objs, colors):
    """Cycles ignores object colour, so give each part a temporary flat material."""
    saved = {}
    for o in objs:
        pid = o.get("af_part")
        if pid not in colors:
            continue
        saved[o.name] = list(o.data.materials)
        name = "af_col_" + colors[pid][0]
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        c = colors[pid][1]
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (*c, 1.0)
        o.data.materials.clear()
        o.data.materials.append(m)
    return saved


def contact_sheet(objs, out_path, color_mode="materials", colors=None, size=512, engines=None, samples=None):
    """Render four views of objs into one 2x2 PNG at out_path. Returns the engine used.
    samples: Cycles samples with denoising (textured review sheets); default 8, no denoising."""
    scene = bpy.context.scene
    colors = colors or {}
    for o in objs:
        pid = o.get("af_part")
        if pid in colors:
            o.color = (*colors[pid][1], 1.0)
    lo, hi = _bounds(objs)
    c = (lo + hi) / 2
    d = hi - lo
    span = max(d) or 1.0
    far = span * 4
    views = [
        ("front", True, (c.x, lo.y - far, c.z), (math.radians(90), 0, 0), max(d.x, d.z)),
        ("right", True, (hi.x + far, c.y, c.z), (math.radians(90), 0, math.radians(90)), max(d.y, d.z)),
        ("top", True, (c.x, c.y, hi.z + far), (0, 0, 0), max(d.x, d.y)),
    ]
    radius = d.length / 2
    dist = radius / math.sin(math.radians(17)) * 1.05
    persp_dir = Vector((0.75, -1.0, 0.6)).normalized()
    persp_loc = c + persp_dir * dist

    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    tmpdir = os.path.dirname(out_path)
    os.makedirs(tmpdir, exist_ok=True)

    engines = engines or ["BLENDER_WORKBENCH", "CYCLES"]
    used = None
    saved_mats = {}
    for engine in engines:
        try:
            _setup_engine(scene, engine, color_mode)
            if engine == "CYCLES" and samples:
                scene.cycles.samples = samples
                scene.cycles.use_denoising = True
            if engine == "CYCLES" and color_mode == "parts":
                saved_mats = _cycles_part_materials(objs, colors)
            cams = [_camera(scene, f"af_cam_{n}", True, loc, rot=rot, ortho_scale=s * 1.15)
                    for n, _, loc, rot, s in views]
            cams.append(_camera(scene, "af_cam_persp", False, persp_loc, target=c, lens=50))
            tiles = []
            for i, cam in enumerate(cams):
                scene.camera = cam
                tile = os.path.join(tmpdir, f"_tile{i}.png")
                scene.render.filepath = tile
                bpy.ops.render.render(write_still=True)
                tiles.append(tile)
            for cam in cams:
                bpy.data.objects.remove(cam, do_unlink=True)
            used = engine
            break
        except Exception:  # noqa: BLE001 - try the next engine
            for o in list(scene.objects):
                if o.name.startswith("af_cam_"):
                    bpy.data.objects.remove(o, do_unlink=True)
            continue
    if used is None:
        raise RuntimeError("no render engine could produce an image")

    sheet = np.zeros((size * 2, size * 2, 4), dtype=np.float32)
    order = [(0, 0), (0, 1), (1, 0), (1, 1)]  # front, right / top, persp (image rows top-down)
    for (row, col), tile in zip(order, tiles):
        img = bpy.data.images.load(tile)
        px = np.empty(size * size * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(size, size, 4)
        # Blender pixel rows start at the bottom; sheet rows are stored bottom-up too.
        sheet[(1 - row) * size:(2 - row) * size, col * size:(col + 1) * size] = px
        bpy.data.images.remove(img)
        os.remove(tile)
    out = bpy.data.images.new("af_sheet", size * 2, size * 2, alpha=True)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw = out_path
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)

    for name, mats in saved_mats.items():
        o = bpy.data.objects[name]
        o.data.materials.clear()
        for m in mats:
            o.data.materials.append(m)
    return used
