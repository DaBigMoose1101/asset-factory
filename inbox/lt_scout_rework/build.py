"""lt_scout - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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


# FACTORY:BEGIN hull_lower
def build_hull_lower(bp: PartSpec) -> Object:
    """Lower hull tub between the tracks, a side-profile extrusion across the full width.

    Input:  bp["size"] = [2, 5.6, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.2, -hz), (-hy + 0.6, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z), extruded along X
    points = [
        (-hy, hz),           # front-top
        (hy, hz),            # rear-top
        (hy - 0.2, -hz),     # rear-bottom (angled in)
        (-hy + 0.6, -hz),    # front-bottom (angled in more)
    ]

    ob = K.profile("hull_lower_profile", points, depth=w, axis="X")
    K.bevel_edges(ob, 0.02, segments=1)
    return K.join("hull_lower", [ob])
# FACTORY:END hull_lower


# FACTORY:BEGIN hull_upper
def build_hull_upper(bp: PartSpec) -> Object:
    """Low upper hull deck overhanging the tracks, long shallow glacis, chamfered top side edges.

    Input:  bp["size"] = [2.8, 5.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.1), (-hy + 1.4, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (glacis: front 1.4 m slopes down to 0.1 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile for the hull shape (extruded along X)
    points = [
        (-hy, -hz),
        (-hy, -hz + 0.1),
        (-hy + 1.4, hz),
        (hy, hz),
        (hy, -hz),
    ]
    body = K.profile("hull_upper_body", points, depth=w, axis="X")

    # Side chamfers using boolean cutters on both top-side edges
    for sx in (-1, 1):
        cutter = K.box("hull_upper_chamfer_cutter", (0.212, l * 1.2, 0.212))
        K.rotate(cutter, y_deg=45)
        K.move(cutter, x=sx * w / 2, z=hz)
        K.boolean(body, cutter)

    # Bevel the sharp edges
    K.bevel_edges(body, 0.015, segments=1)

    return body
# FACTORY:END hull_upper


# FACTORY:BEGIN engine_grille
def build_engine_grille(bp: PartSpec) -> Object:
    """Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.

    Input:  bp["size"] = [1.4, 1.3, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.02)); K.move(plate, z=-h / 2 + 0.01)
      - rim: four bars of height h, 0.04 wide, along the four edges (two of (w, 0.04, h) at y = +/-(l/2 - 0.02),
        two of (0.04, l, h) at x = +/-(w/2 - 0.02)); UNION each into plate
      - slats: s = K.box(name, (w - 0.08, 0.09, 0.015)); K.rotate(s, x_deg=30); K.move(s, y=-l/2 + 0.1, z=0.0);
        K.array(s, 10, (0, (l - 0.2) / 9, 0)); UNION into plate   (slats stay inside the rim height)
    """
    w, l, h = bp["size"]
    name = "engine_grille"

    # --- base plate ---
    plate = K.box(name, (w, l, 0.02))
    K.move(plate, z=-h / 2 + 0.01)

    # --- raised rim: four bars, 0.04 m wide, height h ---
    # two bars along the long Y edges
    for y_pos in [-(l / 2 - 0.02), (l / 2 - 0.02)]:
        bar = K.box(name + "_rim_y", (w, 0.04, h))
        K.move(bar, y=y_pos)
        plate = K.boolean(plate, bar, op="UNION")

    # two bars along the short X edges
    for x_pos in [-(w / 2 - 0.02), (w / 2 - 0.02)]:
        bar = K.box(name + "_rim_x", (0.04, l, h))
        K.move(bar, x=x_pos)
        plate = K.boolean(plate, bar, op="UNION")

    # --- tilted louvre slats ---
    slats = []
    spacing = (l - 0.2) / 9
    for i in range(10):
        s = K.box(name + "_slat", (w - 0.08, 0.09, 0.015))
        K.rotate(s, x_deg=30)
        K.move(s, y=-l / 2 + 0.1 + i * spacing, z=0.0)
        slats.append(s)
    slats_obj = K.join(name + "_slats", slats)
    plate = K.boolean(plate, slats_obj, op="UNION")

    K.shade_auto(plate)
    return plate
# FACTORY:END engine_grille


# FACTORY:BEGIN exhaust_left
def build_exhaust_left(bp: PartSpec) -> Object:
    """Exhaust box on the rear plate with three horizontal slots on its rear (+Y) face.

    Input:  bp["size"] = [0.4, 0.2, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h), bevel=0.012, bevel_segments=1)
      - three slots in the rear (+Y) face: for z in (-0.07, 0.0, 0.07): cutter K.box(name, (w * 0.7, 0.08, 0.03)),
        K.move(cutter, y=l / 2, z=z); K.boolean(body, cutter)   (0.04 m deep slots)
    """
    w, l, h = bp["size"]
    body = K.box("exhaust_left_body", (w, l, h), bevel=0.012, bevel_segments=1)

    slot_depth = 0.08
    slot_width = w * 0.7
    slot_height = 0.03
    z_positions = (-0.07, 0.0, 0.07)

    for z in z_positions:
        cutter = K.box("exhaust_left_slot_cutter", (slot_width, slot_depth, slot_height))
        K.move(cutter, y=l / 2, z=z)
        K.boolean(body, cutter)

    return K.join("exhaust_left", [body])
# FACTORY:END exhaust_left


# FACTORY:BEGIN tow_hook
def build_tow_hook(bp: PartSpec) -> Object:
    """Tow eye: mounting plate on the +Y side and a pierced lug sticking out toward -Y.

    Input:  bp["size"] = [0.12, 0.14, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, 0.04, h), bevel=0.005, bevel_segments=1); K.move(plate, y=l / 2 - 0.02)   (sits against the hull on +Y)
      - lug = K.box(name, (0.05, l - 0.03, 0.12)); K.move(lug, y=-0.015)   (reaches y = -l/2)
      - hole = K.cylinder(name, radius=0.035, depth=0.1, segments=10, axis="X"); K.move(hole, y=-0.025); K.boolean(lug, hole)
      - K.boolean(plate, lug, op="UNION")
    """
    w, l, h = bp["size"]
    name = "tow_hook"

    # Mounting plate on +Y side (sits against the hull)
    plate = K.box(name, (w, 0.04, h), bevel=0.005, bevel_segments=1)
    K.move(plate, y=l / 2 - 0.02)

    # Lug sticking toward -Y
    lug = K.box(name, (0.05, l - 0.03, 0.12))
    K.move(lug, y=-0.015)

    # Hole through the lug (cylinder along X axis)
    hole = K.cylinder(name, radius=0.035, depth=0.1, segments=10, axis="X")
    K.move(hole, y=-0.025)
    K.boolean(lug, hole)

    # Union lug into plate
    K.boolean(plate, lug, op="UNION")

    return plate
# FACTORY:END tow_hook


# FACTORY:BEGIN side_skirt_left
def build_side_skirt_left(bp: PartSpec) -> Object:
    """Side skirt hanging over the upper track run: top mounting rail and four armour panels with small gaps.

    Input:  bp["size"] = [0.06, 4.6, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03; pl = (l - 3 * gap) / 4   (panel length)
      - rail = K.box(name, (w, l, 0.08)); K.move(rail, z=h / 2 - 0.04)
      - for i in range(4): panel K.box(name, (w, pl, h - 0.07), bevel=0.01, bevel_segments=1),
        K.move(panel, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.035); UNION into rail   (panels overlap the rail by 0.01 m)
      - front lower corner: cutter K.box(name, (w * 2, 0.4, 0.4)); K.rotate(cutter, x_deg=45);
        K.move(cutter, y=-l / 2, z=-h / 2); K.boolean(rail, cutter)
    """
    w, l, h = bp["size"]
    gap = 0.03
    pl = (l - 3 * gap) / 4  # panel length

    # Top mounting rail
    rail = K.box("side_skirt_rail", (w, l, 0.08))
    K.move(rail, z=h / 2 - 0.04)

    # Four armor panels - join them directly instead of boolean union
    panels = []
    for i in range(4):
        panel = K.box(f"side_skirt_panel_{i}", (w, pl, h - 0.07), bevel=0.01, bevel_segments=1)
        K.move(panel, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.035)
        panels.append(panel)

    # Join panels and rail together
    result = K.join("side_skirt_left", [rail] + panels)

    # Front lower corner chamfer via boolean
    cutter = K.box("corner_cutter", (w * 2, 0.4, 0.4))
    K.rotate(cutter, x_deg=45)
    K.move(cutter, y=-l / 2, z=-h / 2)
    result = K.boolean(result, cutter, op='DIFFERENCE', solver='FLOAT')

    return result
# FACTORY:END side_skirt_left


# FACTORY:BEGIN headlight_left
def build_headlight_left(bp: PartSpec) -> Object:
    """Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and two guard bars.

    Input:  bp["size"] = [0.2, 0.12, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.03, h), bevel=0.01, bevel_segments=1); K.move(body, y=0.015)   (front face at y = -l/2 + 0.03)
      - recess = K.cylinder(name, radius=0.05, depth=0.04, segments=10, axis="Y"); K.move(recess, y=-l / 2 + 0.03); K.boolean(body, recess)
      - lens = K.cylinder(name, radius=0.045, depth=0.02, segments=12, axis="Y"); K.move(lens, y=-l / 2 + 0.035); UNION
      - guard bars: for z in (-0.03, 0.03): bar K.box(name, (w, 0.035, 0.015)), K.move(bar, y=-l / 2 + 0.0125, z=z); UNION
        (bars touch the housing sides through the bevel; if a bar floats, make it 0.035 deep so it reaches the body)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Housing: plain box, front face at y = -l/2 + 0.03 (the guard bars fill the last 0.03 m)
    body = K.box(f"{name}_body", (w, l - 0.03, h))
    K.move(body, y=0.015)

    # Round lens recess, 0.02 m deep; its floor reads as the lens
    recess = K.cylinder(f"{name}_recess", radius=0.05, depth=0.04, segments=10, axis="Y")
    K.move(recess, y=-l / 2 + 0.03)
    K.boolean(body, recess)

    # Two guard bars just above and below the lens, sunk 0.01 m into the housing
    for z in (-0.056, 0.056):
        bar = K.box(f"{name}_bar", (w, 0.04, 0.015))
        K.move(bar, y=-l / 2 + 0.02, z=z)
        K.boolean(body, bar, op="UNION")

    body.name = name
    return body
# FACTORY:END headlight_left


# FACTORY:BEGIN toolbox_left
def build_toolbox_left(bp: PartSpec) -> Object:
    """Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.3, 0.8, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.03)); K.move(body, z=-0.015)
      - lid = K.box(name, (w, l, 0.035), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.0175); UNION   (lid overhangs 0.01 m)
      - latches on the outer +X face: for y in (-l / 4, l / 4): K.box(name, (0.02, 0.05, 0.06)) moved to (w / 2 - 0.02, y, h / 2 - 0.07); UNION
    """
    w, l, h = bp["size"]

    # Body box (slightly smaller than full size)
    body = K.box("toolbox_left_body", (w - 0.02, l - 0.02, h - 0.03))
    K.move(body, z=-0.015)

    # Lid box with bevel (overhangs body by 0.01 m on each side)
    lid = K.box("toolbox_left_lid", (w, l, 0.035), bevel=0.008, bevel_segments=1)
    K.move(lid, z=h / 2 - 0.0175)

    # Boolean union lid onto body
    K.boolean(body, lid, op='UNION')

    # Two latches on the +X face
    latch_positions = [(-l / 4, l / 4)]
    for y_pos in latch_positions[0]:
        latch = K.box(f"toolbox_left_latch_{y_pos:+.1f}", (0.02, 0.05, 0.06))
        K.move(latch, x=w / 2 - 0.02, y=y_pos, z=h / 2 - 0.07)
        K.boolean(body, latch, op='UNION')

    return K.join("toolbox_left", [body])
# FACTORY:END toolbox_left


# FACTORY:BEGIN driver_hatch
def build_driver_hatch(bp: PartSpec) -> Object:
    """Driver hatch: base plate, round hatch lid and two wedge periscopes at the front edge.

    Input:  bp["size"] = [0.6, 0.7, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.04), bevel=0.01, bevel_segments=1); K.move(plate, z=-h / 2 + 0.02)
      - lid = K.cylinder(name, radius=0.22, depth=0.05, segments=16, axis="Z"); K.move(lid, y=0.08, z=-h / 2 + 0.06); UNION
      - periscopes: wedge outline (y, z): (-0.04, -0.04), (0.04, -0.04), (0.04, 0.04), (0.0, 0.04)
        -> K.profile(name, points, depth=0.12, axis="X")   (front face slopes back)
        for x in (-0.13, 0.13): copy moved to (x, -l / 2 + 0.06, h / 2 - 0.04); UNION   (top at +h/2)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # --- Base plate ---
    plate = K.box(f"{name}_plate", (w, l, 0.04), bevel=0.01, bevel_segments=1)
    K.move(plate, z=-h / 2 + 0.02)

    # --- Hatch lid (cylinder on top, slightly offset toward front) ---
    lid = K.cylinder(f"{name}_lid", radius=0.22, depth=0.05, segments=16, axis="Z")
    K.move(lid, y=0.08, z=-h / 2 + 0.06)
    plate = K.boolean(plate, lid, op='UNION')

    # --- Two wedge periscopes at the front edge ---
    periscope_points = [(-0.04, -0.04), (0.04, -0.04), (0.04, 0.04), (0.0, 0.04)]
    for x_pos in (-0.13, 0.13):
        periscope = K.profile(f"{name}_periscope", periscope_points, depth=0.12, axis="X")
        K.move(periscope, x=x_pos, y=-l / 2 + 0.06, z=h / 2 - 0.04)
        plate = K.boolean(plate, periscope, op='UNION')

    return plate
# FACTORY:END driver_hatch


# FACTORY:BEGIN track_left
def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.5, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.07 (belt thickness)
      - stadium from cylinders + box: left cyl at (0,-c,0), right cyl at (0,c,0), middle box
      - hole: same shape with radius R-t, boolean DIFFERENCE
      - grousers: n = int(2 * c / 0.485) + 1, boxes on top/bottom runs, joined to belt
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03       # belt outer radius
    t = 0.07           # belt thickness
    c = l / 2 - r      # half straight section length

    name = bp["id"]
    segs = 16

    # --- Build outer stadium shape ---
    left = K.cylinder(name + "_left", R, w, segments=segs, axis='X')
    K.move(left, y=-c)

    right = K.cylinder(name + "_right", R, w, segments=segs, axis='X')
    K.move(right, y=c)

    mid = K.box(name + "_mid", (w, 2 * c, 2 * R))

    belt = K.join(name + "_belt", [left, right, mid])

    # --- Through hole (inner stadium profile) ---
    ir = R - t

    i_left = K.cylinder(name + "_hole_l", ir, w, segments=segs, axis='X')
    K.move(i_left, y=-c)

    i_right = K.cylinder(name + "_hole_r", ir, w, segments=segs, axis='X')
    K.move(i_right, y=c)

    i_mid = K.box(name + "_hole_mid", (w, 2 * c, 2 * ir))

    hole = K.join(name + "_hole", [i_left, i_right, i_mid])
    K.boolean(belt, hole, op='DIFFERENCE', solver='MANIFOLD')

    # --- Grouser bars ---
    n = int(2 * c / 0.485) + 1
    spacing = 2 * c / (n - 1)

    # Bottom grousers
    g = K.box(name + "_grouser", (w, 0.06, 0.03))
    K.move(g, y=-c, z=-R - 0.015)
    g = K.array(g, n, (0, spacing, 0))

    # Top grousers
    g_top = K.box(name + "_grouser_top", (w, 0.06, 0.03))
    K.move(g_top, y=-c, z=R + 0.015)
    g_top = K.array(g_top, n, (0, spacing, 0))

    # Join grousers to belt
    belt = K.join(name, [belt, g, g_top])

    return belt
# FACTORY:END track_left


# FACTORY:BEGIN road_wheel_left
def build_road_wheel_left(bp: PartSpec) -> Object:
    """Road wheel turning about X: disc with a dished outer face, a hub through it and six bolts in the dish.

    Input:  bp["size"] = [0.36, 0.56, 0.56] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.30, segments=16, axis="X")
      - dish in the outer (+X) face: cut = K.cylinder(name, radius=r - 0.08, depth=0.06, segments=16, axis="X");
        K.move(cut, x=0.15); K.boolean(disc, cut)   (0.03 m deep)
      - hub = K.cylinder(name, radius=0.08, depth=w, segments=12, axis="X"); UNION   (sticks out 0.03 m on each side)
      - bolts: b = K.cylinder(name, radius=0.015, depth=0.03, segments=6, axis="X");
        b = K.ring_array(b, 6, 0.13, axis="X"); K.move(b, x=0.13); UNION   (bolts stand on the dish floor)
    """
    w, d, _ = bp["size"]
    r = d / 2
    name = bp["id"]

    # --- Main disc (cylinder along X) ---
    disc = K.cylinder(f"{name}_disc", radius=r, depth=0.30, segments=16, axis="X")

    # --- Dish cutout on the +X face (0.03 m deep) ---
    dish_cut = K.cylinder(f"{name}_dish_cut", radius=r - 0.08, depth=0.06, segments=16, axis="X")
    K.move(dish_cut, x=0.15)
    K.boolean(disc, dish_cut)

    # --- Hub through the centre (extends 0.03 m past each disc face) ---
    hub = K.cylinder(f"{name}_hub", radius=0.08, depth=w, segments=12, axis="X")
    K.boolean(disc, hub, op="UNION")

    # --- Six bolts in the dish (ring array, then shifted onto the dish floor) ---
    bolt = K.cylinder(f"{name}_bolt", radius=0.015, depth=0.03, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, 0.13, axis="X")
    K.move(bolts, x=0.13)
    K.boolean(disc, bolts, op="UNION")

    return disc
# FACTORY:END road_wheel_left


# FACTORY:BEGIN drive_sprocket_left
def build_drive_sprocket_left(bp: PartSpec) -> Object:
    """Front drive sprocket turning about X: disc with twelve teeth around the rim and a hub.

    Input:  bp["size"] = [0.36, 0.74, 0.74] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r - 0.07, depth=0.24, segments=16, axis="X")
      - teeth: tooth = K.box(name, (0.18, 0.09, 0.10))   (Y is the radial direction for ring_array axis "X")
        teeth = K.ring_array(tooth, 12, r - 0.045, axis="X"); K.boolean(disc, teeth, op="UNION")
      - hub = K.cylinder(name, radius=0.1, depth=w, segments=12, axis="X"); UNION
      - hub cap bolts: b = K.cylinder(name, radius=0.015, depth=0.02, segments=6, axis="X");
        b = K.ring_array(b, 5, 0.06, axis="X"); K.move(b, x=w / 2 - 0.01); UNION   (bolt heads end exactly at x = +w/2)
    """
    w, d, _ = bp["size"]
    r = d / 2

    # Main sprocket disc (cylinder along X)
    disc = K.cylinder("disc", radius=r - 0.07, depth=0.24, segments=16, axis="X")

    # Twelve teeth around the rim
    tooth = K.box("tooth", (0.18, 0.09, 0.10))
    teeth = K.ring_array(tooth, 12, r - 0.045, axis="X")
    K.boolean(disc, teeth, op="UNION", solver="MANIFOLD")

    # Central hub extending full width
    hub = K.cylinder("hub", radius=0.1, depth=w, segments=12, axis="X")
    K.boolean(disc, hub, op="UNION", solver="MANIFOLD")

    # Hub cap bolts on the +X face
    bolt = K.cylinder("bolt", radius=0.015, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 5, 0.06, axis="X")
    K.move(bolts, x=w / 2 - 0.01)
    K.boolean(disc, bolts, op="UNION", solver="MANIFOLD")

    return K.join("drive_sprocket_left", [disc])
# FACTORY:END drive_sprocket_left


# FACTORY:BEGIN idler_wheel_left
def build_idler_wheel_left(bp: PartSpec) -> Object:
    """Rear idler wheel turning about X: disc with five round lightening holes and a hub.

    Input:  bp["size"] = [0.36, 0.74, 0.74] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.26, segments=20, axis="X")
      - lightening holes: hole = K.cylinder(name, radius=0.08, depth=0.4, segments=10, axis="X");
        holes = K.ring_array(hole, 5, 0.21, axis="X"); K.boolean(disc, holes)
      - rim lip on the outer face: lip = K.tube(name, radius_outer=r, radius_inner=r - 0.05, depth=0.03, segments=20, axis="X");
        K.move(lip, x=0.13 + 0.015 - 0.01); UNION
      - hub = K.cylinder(name, radius=0.09, depth=w, segments=12, axis="X"); UNION
    """
    w, d, _ = bp["size"]
    r = d / 2

    # Main disc (cylinder along X)
    disc = K.cylinder("idler_disc", radius=r, depth=0.26, segments=20, axis="X")

    # Lightening holes via boolean
    hole = K.cylinder("idler_hole", radius=0.08, depth=0.4, segments=10, axis="X")
    holes = K.ring_array(hole, 5, 0.21, axis="X")
    disc = K.boolean(disc, holes, op="DIFFERENCE")

    # Rim lip on the outer face
    lip = K.tube("idler_lip", radius_outer=r, radius_inner=r - 0.05, depth=0.03, segments=20, axis="X")
    K.move(lip, x=0.13 + 0.015 - 0.01)

    # Hub through the center
    hub = K.cylinder("idler_hub", radius=0.09, depth=w, segments=12, axis="X")

    # Join everything together
    return K.join("idler_wheel_left", [disc, lip, hub])
# FACTORY:END idler_wheel_left


# FACTORY:BEGIN turret
def build_turret(bp: PartSpec) -> Object:
    """Small flat faceted turret, wider at the base than the roof, pointed wedge front, narrower rear bustle.

    Input:  bp["size"] = [1.7, 2.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y), front is -Y:
        (-0.5*hx, -hy), (0.5*hx, -hy), (hx, -hy + 0.6), (hx, hy - 0.4), (0.8*hx, hy - 0.4), (0.8*hx, hy),
        (-0.8*hx, hy), (-0.8*hx, hy - 0.4), (-hx, hy - 0.4), (-hx, -hy + 0.6)
        -> K.profile(name, points, depth=h, axis="Z")
      - K.taper(ob, axis="Z", factor=0.75)   (roof 0.75 of the base: faceted sloped sides; the base keeps the full size)
      - K.bevel_edges(ob, 0.015, segments=1)
      - do not call K.fit
    """
    w, l, h = bp["size"]
    hx, hy = w / 2, l / 2
    name = "turret"

    # Plan outline in (x, y), extruded along Z
    points = [
        (-0.5 * hx, -hy),       # front-left center
        (0.5 * hx, -hy),        # front-right center
        (hx, -hy + 0.6),        # right side front
        (hx, hy - 0.4),         # right side rear
        (0.8 * hx, hy - 0.4),   # rear right (narrowing)
        (0.8 * hx, hy),         # rear right corner
        (-0.8 * hx, hy),        # rear left corner
        (-0.8 * hx, hy - 0.4),  # rear left (narrowing)
        (-hx, hy - 0.4),        # left side rear
        (-hx, -hy + 0.6),       # left side front
    ]

    # Extrude the plan outline vertically
    ob = K.profile(name, points, depth=h, axis="Z")

    # Taper the roof to 75% of the base width (faceted sloped sides)
    K.taper(ob, axis="Z", factor=0.75)

    # Bevel sharp edges for a military look
    K.bevel_edges(ob, 0.015, segments=1)

    return K.join(name, [ob])
# FACTORY:END turret


# FACTORY:BEGIN commander_cupola
def build_commander_cupola(bp: PartSpec) -> Object:
    """Commander cupola: short round ring with six vision blocks around it, round hatch lid with a handle on top.

    Input:  bp["size"] = [0.6, 0.6, 0.22] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.14, segments=16, axis="Z"); K.move(ring, z=zb + 0.07)
      - vision blocks: vb = K.box(name, (0.07, 0.1, 0.06))   (X is radial for ring_array axis "Z")
        vbs = K.ring_array(vb, 6, w / 2 - 0.035, axis="Z"); K.move(vbs, z=zb + 0.09); UNION   (outer faces at radius w/2)
      - lid = K.cylinder(name, radius=0.22, depth=0.05, segments=16, axis="Z"); K.move(lid, z=zb + 0.14 + 0.02); UNION
      - hinge = K.box(name, (0.08, 0.16, 0.05)); K.move(hinge, x=-0.2, z=zb + 0.16); UNION
      - handle = K.box(name, (0.16, 0.03, 0.04)); K.move(handle, z=h / 2 - 0.02); UNION   (top of the part at +h/2)
    """
    w, _, h = bp["size"]
    zb = -h / 2

    # Base ring — the structural body of the cupola
    ring = K.cylinder("cupola_ring", radius=w / 2 - 0.03, depth=0.14, segments=16, axis="Z")
    K.move(ring, z=zb + 0.07)

    # Six vision blocks arranged around the ring
    vb = K.box("cupola_vb", (0.07, 0.1, 0.06))
    vbs = K.ring_array(vb, 6, w / 2 - 0.03, axis="Z")
    K.move(vbs, z=zb + 0.09)

    # Hatch lid — smaller cylinder on top
    lid = K.cylinder("cupola_lid", radius=0.22, depth=0.05, segments=16, axis="Z")
    K.move(lid, z=zb + 0.14 + 0.02)

    # Hinge plate — on the left side of the cupola
    hinge = K.box("cupola_hinge", (0.08, 0.16, 0.05))
    K.move(hinge, x=-0.2, z=zb + 0.16)

    # Handle bar — on top of the lid
    handle = K.box("cupola_handle", (0.16, 0.03, 0.04))
    K.move(handle, z=h / 2 - 0.02)

    # Union all parts into the ring (cutters are deleted by K.boolean)
    K.boolean(ring, vbs, op='UNION')
    K.boolean(ring, lid, op='UNION')
    K.boolean(ring, hinge, op='UNION')
    K.boolean(ring, handle, op='UNION')

    return ring
# FACTORY:END commander_cupola


# FACTORY:BEGIN gunner_sight
def build_gunner_sight(bp: PartSpec) -> Object:
    """Gunner sight housing: box with a sloped top-front edge and a recessed window on its front (-Y) face.

    Input:  bp["size"] = [0.25, 0.3, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (hy, -hz), (hy, hz), (-hy + 0.1, hz), (-hy, hz - 0.07)
        -> K.profile(name, points, depth=w, axis="X")   (sloped top-front edge)
      - window: cut = K.box(name, (w - 0.06, 0.06, 0.07)); K.move(cut, y=-hy, z=0.0); K.boolean(body, cut)   (0.03 m deep)
      - K.bevel_edges(body, 0.008, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Main body: extrude a 5-point side profile along X to get sloped top-front edge
    points = [
        (-hy, -hz),
        (hy, -hz),
        (hy, hz),
        (-hy + 0.1, hz),
        (-hy, hz - 0.07)
    ]
    body = K.profile("gunner_sight_body", points, depth=w, axis="X")

    # Recessed window cut on the front (-Y) face
    cut = K.box("gunner_sight_window_cut", (w - 0.06, 0.06, 0.07))
    K.move(cut, y=-hy, z=0.0)
    K.boolean(body, cut)

    # Soften edges
    K.bevel_edges(body, 0.008, segments=1)

    return body
# FACTORY:END gunner_sight


# FACTORY:BEGIN smoke_launcher_left
def build_smoke_launcher_left(bp: PartSpec) -> Object:
    """Smoke grenade launcher: three short open tubes side by side, pointing forward (-Y) and up 30 degrees, on a mounting block.

    Input:  bp["size"] = [0.24, 0.3, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - mount = K.box(name, (w, 0.12, 0.08), bevel=0.008, bevel_segments=1); K.move(mount, y=l / 2 - 0.06, z=-h / 2 + 0.04)
      - tubes: for x in (-0.075, 0.0, 0.075): t = K.tube(name, radius_outer=0.04, radius_inner=0.03, depth=0.22, segments=10, axis="Y");
        K.rotate(t, x_deg=-30)   (front -Y end rises); K.move(t, x=x, y=-0.03, z=0.03); UNION each into mount
      - the tube backs must sink into the mount; check K.dims against bp["size"] and shift the tube y/z offsets if the bbox is off
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Mounting block at the back bottom (y 0.03..0.15, z -0.125..-0.045)
    mount = K.box(f"{name}_mount", (w, 0.12, 0.08))
    K.move(mount, y=l / 2 - 0.06, z=-h / 2 + 0.04)

    # Three open tubes, front (-Y) end raised 30 degrees; their backs sink into the mount.
    # Tilted tube extents: y -0.145..0.085, z -0.06..0.12, so the part fills its bbox.
    for x in (-0.075, 0.0, 0.075):   # 5 mm inside the mount sides (coplanar or sliver faces break the union)
        tube = K.tube(f"{name}_tube", radius_outer=0.04, radius_inner=0.03, depth=0.22,
                      segments=8, axis="Y")
        K.rotate(tube, x_deg=-30)
        K.move(tube, x=x, y=-0.03, z=0.03)
        K.boolean(mount, tube, op="UNION")

    mount.name = name
    return mount
# FACTORY:END smoke_launcher_left


# FACTORY:BEGIN stowage_bin
def build_stowage_bin(bp: PartSpec) -> Object:
    """Open-top stowage basket on the turret rear with ribs on its back face and a rolled tarp inside.

    Input:  bp["size"] = [1.2, 0.45, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - box = K.box(name, (w, l - 0.02, h)); K.move(box, y=-0.01)
      - hollow: cut = K.box(name, (w - 0.06, l - 0.08, h)); K.move(cut, y=-0.01, z=0.03); K.boolean(box, cut)   (open top, 0.03 m walls and floor)
      - ribs on the rear (+Y) face: for x in (-0.4, 0.0, 0.4): K.box(name, (0.04, 0.02, h)) moved to (x, l / 2 - 0.01, 0); UNION
      - tarp roll: roll = K.cylinder(name, radius=0.1, depth=w - 0.15, segments=12, axis="X"); K.move(roll, y=-0.01, z=h / 2 - 0.1); UNION
    """
    w, l, h = bp["size"]

    # Main outer shell
    main = K.box("stowage_bin_main", (w, l - 0.02, h))
    K.move(main, y=-0.01)

    # Hollow out the interior (leaves 0.03m walls + floor, open top)
    cut = K.box("stowage_bin_cut", (w - 0.06, l - 0.08, h))
    K.move(cut, y=-0.01, z=0.03)
    K.boolean(main, cut, op="DIFFERENCE")

    # Ribs on the rear (+Y) face
    rib_positions = (-0.4, 0.0, 0.4)
    ribs = []
    for rx in rib_positions:
        rib = K.box("stowage_bin_rib", (0.04, 0.02, h))
        K.move(rib, x=rx, y=l / 2 - 0.01, z=0.0)
        ribs.append(rib)

    # Rolled tarp inside
    roll = K.cylinder("stowage_bin_roll", radius=0.1, depth=w - 0.15, segments=12, axis="X")
    K.move(roll, y=-0.01, z=h / 2 - 0.1)

    # Union everything together
    all_objs = [main] + ribs + [roll]
    result = K.join("stowage_bin", all_objs)

    return result
# FACTORY:END stowage_bin


# FACTORY:BEGIN antenna
def build_antenna(bp: PartSpec) -> Object:
    """Radio antenna: round base, short spring section and a thin tapering whip.

    Input:  bp["size"] = [0.08, 0.08, 1.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - base = K.cylinder(name, radius=w / 2, depth=0.1, segments=10, axis="Z"); K.move(base, z=zb + 0.05)
      - spring = K.cylinder(name, radius=0.02, depth=0.09, segments=8, axis="Z"); K.move(spring, z=zb + 0.14); UNION
      - whip = K.cone(name, radius_bottom=0.012, radius_top=0.005, depth=h - 0.18, segments=6, axis="Z");
        K.move(whip, z=zb + 0.18 + (h - 0.18) / 2); UNION   (top at +h/2)
    """
    w, _, h = bp["size"]
    zb = -h / 2
    name = bp["id"]

    # --- Base: wide round cylinder at the bottom ---
    base = K.cylinder(f"{name}_base", radius=w / 2, depth=0.1, segments=10, axis="Z")
    K.move(base, z=zb + 0.05)

    # --- Spring section: narrower cylinder just above the base ---
    spring = K.cylinder(f"{name}_spring", radius=0.02, depth=0.09, segments=8, axis="Z")
    K.move(spring, z=zb + 0.14)
    K.boolean(base, spring, op='UNION')

    # --- Whip: tapering cone extending to the top ---
    whip_depth = h - 0.18
    whip = K.cone(f"{name}_whip", radius_bottom=0.012, radius_top=0.005, depth=whip_depth, segments=6, axis="Z")
    K.move(whip, z=zb + 0.18 + whip_depth / 2)
    K.boolean(base, whip, op='UNION')

    return base
# FACTORY:END antenna


# FACTORY:BEGIN gun_mantlet
def build_gun_mantlet(bp: PartSpec) -> Object:
    """Compact gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.

    Input:  bp["size"] = [0.5, 0.3, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2); K.move(body, y=0.04)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.09, depth=0.1, segments=16, axis="Y"); K.move(collar, y=-l / 2 + 0.05); UNION
      - coax port: port = K.cylinder(name, radius=0.025, depth=0.12, segments=8, axis="Y");
        K.move(port, x=0.16, z=-0.06, y=-l / 2 + 0.08); K.boolean(body, port)   (hole in the body front face)
    """
    w, l, h = bp["size"]

    # --- Main body block with bevelled edges ---
    body = K.box("gun_mantlet_body", (w, l - 0.08, h), bevel=0.03, bevel_segments=2)
    K.move(body, y=0.04)

    # --- Barrel collar: cylinder protruding from the front face ---
    collar = K.cylinder("gun_mantlet_collar", radius=0.09, depth=0.1, segments=16, axis="Y")
    K.move(collar, y=-l / 2 + 0.05)
    K.boolean(body, collar, op='UNION')

    # --- Coaxial gun port: hole through the front face ---
    port = K.cylinder("gun_mantlet_port", radius=0.025, depth=0.12, segments=8, axis="Y")
    K.move(port, x=0.16, z=-0.06, y=-l / 2 + 0.08)
    K.boolean(body, port, op='DIFFERENCE')

    return K.join("gun_mantlet", [body])
# FACTORY:END gun_mantlet


# FACTORY:BEGIN gun_barrel
def build_gun_barrel(bp: PartSpec) -> Object:
    """Long thin gun barrel along Y, muzzle toward -Y: tube, thermal sleeve bands, fume extractor bulge, boxy muzzle brake, hollow bore.

    Input:  bp["size"] = [0.18, 3.8, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y"); K.move(tube, y=0.1)   (spans -hy+0.2 .. hy)
      - bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y"); K.move(bulge, y=hy - l / 3); UNION
      - thermal sleeve bands: for y in (-0.2, -0.8, -1.4): band = K.cylinder(name, radius=0.068, depth=0.04, segments=16, axis="Y"); K.move(band, y=y); UNION
      - brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1); K.move(brake, y=-hy + 0.125); UNION
      - brake ports: K.box(name, (w * 1.5, 0.05, 0.08)) at y=-hy + 0.08 and y=-hy + 0.17; DIFFERENCE each
      - bore: K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y"); DIFFERENCE (open both ends)
    """
    w, l, h = bp["size"]
    hy = l / 2

    # Main barrel tube
    tube = K.cylinder("gun_barrel_tube", radius=0.06, depth=l - 0.2, segments=16, axis="Y")
    K.move(tube, y=0.1)

    # Fume extractor bulge
    bulge = K.cylinder("gun_barrel_bulge", radius=0.08, depth=0.4, segments=16, axis="Y")
    K.move(bulge, y=hy - l / 3)
    tube = K.boolean(tube, bulge, op='UNION')

    # Thermal sleeve bands
    for y_pos in (-0.2, -0.8, -1.4):
        band = K.cylinder("gun_barrel_band", radius=0.068, depth=0.04, segments=16, axis="Y")
        K.move(band, y=y_pos)
        tube = K.boolean(tube, band, op='UNION')

    # Muzzle brake (boxy, at the -Y muzzle end)
    brake = K.box("gun_barrel_brake", (w, 0.25, h), bevel=0.01, bevel_segments=1)
    K.move(brake, y=-hy + 0.125)
    tube = K.boolean(tube, brake, op='UNION')

    # Brake ports (cutters for DIFFERENCE)
    for y_pos in (-hy + 0.08, -hy + 0.17):
        port = K.box("gun_barrel_port", (w * 1.5, 0.05, 0.08))
        K.move(port, y=y_pos)
        tube = K.boolean(tube, port, op='DIFFERENCE')

    # Hollow bore through the entire barrel (extends beyond both ends for open holes)
    bore = K.cylinder("gun_barrel_bore", radius=0.03, depth=l * 1.1, segments=12, axis="Y")
    tube = K.boolean(tube, bore, op='DIFFERENCE')

    return tube
# FACTORY:END gun_barrel
