"""mbt_heavy - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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

    Input:  bp["size"] = [2.4, 7.2, 0.85] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.25, -hz), (-hy + 0.7, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (lower front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z) space, extruded along X
    points = [
        (-hy, hz),       # top-rear corner
        (hy, hz),        # top-front corner
        (hy - 0.25, -hz), # bottom-front corner (slightly inset)
        (-hy + 0.7, -hz), # bottom-rear corner (more inset, steeper front slope)
    ]

    ob = K.profile("hull_lower_body", points, depth=w, axis="X")
    K.bevel_edges(ob, 0.02, segments=1)
    return K.join("hull_lower", [ob])
# FACTORY:END hull_lower


# FACTORY:BEGIN hull_upper
def build_hull_upper(bp: PartSpec) -> Object:
    """Upper hull deck overhanging the tracks: long heavy shallow glacis, chamfered top side edges, two shallow panel grooves on the engine deck.

    Input:  bp["size"] = [3.7, 7.6, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.08), (-hy + 2.2, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (heavy glacis: front 2.2 m slopes down to 0.08 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - deck panel grooves: for y in (1.6, 2.7): g = K.box(name, (w * 0.6, 0.03, 0.04)); K.move(g, y=y, z=hz); K.boolean(body, g)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    name = bp["id"]

    # Side profile: heavy glacis, front 2.2 m slopes down to 0.08 m at the nose
    pts = [(-hy, -hz), (-hy, -hz + 0.08), (-hy + 2.2, hz), (hy, hz), (hy, -hz)]
    body = K.profile(name, pts, depth=w, axis="X")

    # 0.15 m chamfers along both top side edges
    for sx in (-1, 1):
        c = K.box(f"{name}_chamfer", (0.212, l * 1.2, 0.212))
        K.rotate(c, y_deg=45)
        K.move(c, x=sx * w / 2, z=hz)
        K.boolean(body, c)

    # Two shallow panel grooves across the engine deck
    for y in (1.6, 2.7):
        g = K.box(f"{name}_groove", (w * 0.6, 0.03, 0.04))
        K.move(g, y=y, z=hz)
        K.boolean(body, g)

    return body
# FACTORY:END hull_upper


# FACTORY:BEGIN engine_grille
def build_engine_grille(bp: PartSpec) -> Object:
    """Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.

    Input:  bp["size"] = [1.1, 0.7, 0.05] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.02)); K.move(plate, z=-h / 2 + 0.01)
      - rim: two bars (w, 0.04, h) at y = +/-(l/2 - 0.02) and two bars (0.04, l, h) at x = +/-(w/2 - 0.02); UNION each into plate
      - slats: s = K.box(name, (w - 0.08, 0.07, 0.012)); K.rotate(s, x_deg=30); K.move(s, y=-l / 2 + 0.08, z=0.0);
        K.array(s, 8, (0, (l - 0.16) / 7, 0)); UNION into plate   (slats stay inside the rim height)
    """
    w, l, h = bp["size"]
    name = bp.get("name", "engine_grille")
    bar_thick = 0.04

    # Base plate
    plate = K.box(name, (w, l, 0.02))
    K.move(plate, z=-h / 2 + 0.01)

    # Rim pieces (non-overlapping bars, joined with plate)
    rim_pieces = []

    # Left and right edges (full length along Y)
    for x_pos in [-w / 2 + bar_thick / 2, w / 2 - bar_thick / 2]:
        bar = K.box(f"{name}_rim_x", (bar_thick, l, h))
        K.move(bar, x=x_pos)
        rim_pieces.append(bar)

    # Top and bottom edges (inset along X, don't overlap with side edges)
    for y_pos in [l / 2 - bar_thick / 2, -l / 2 + bar_thick / 2]:
        bar = K.box(f"{name}_rim_y", (w - 2 * bar_thick, bar_thick, h))
        K.move(bar, y=y_pos)
        rim_pieces.append(bar)

    # Louvre slats
    slat = K.box(f"{name}_slat", (w - 0.08, 0.07, 0.012))
    K.rotate(slat, x_deg=30)
    K.move(slat, y=-l / 2 + 0.08, z=0.0)
    K.array(slat, 8, (0.0, (l - 0.16) / 7, 0.0))
    rim_pieces.append(slat)

    # Join everything into one object
    return K.join(name, [plate] + rim_pieces)
# FACTORY:END engine_grille


# FACTORY:BEGIN rear_exhaust
def build_rear_exhaust(bp: PartSpec) -> Object:
    """Wide exhaust grille on the rear plate: frame with a deep recess on its rear (+Y) face filled with horizontal louvres.

    Input:  bp["size"] = [2, 0.12, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - frame = K.box(name, (w, l, h), bevel=0.01, bevel_segments=1)
      - recess in the rear (+Y) face: cut = K.box(name, (w - 0.1, 0.1, h - 0.08)); K.move(cut, y=l / 2); K.boolean(frame, cut)   (0.05 m deep)
      - louvres: s = K.box(name, (w - 0.1, 0.05, 0.015)); K.rotate(s, x_deg=-30); K.move(s, y=l / 2 - 0.035, z=-h / 2 + 0.07);
        K.array(s, 6, (0, 0, (h - 0.14) / 5)); UNION into frame   (louvres sit inside the recess, never past y = +l/2)
    """
    w, l, h = bp["size"]

    # --- Frame ---
    frame = K.box("rear_exhaust_frame", (w, l, h), bevel=0.01, bevel_segments=1)

    # --- Recess cut on the rear (+Y) face ---
    # The cut box is (w-0.1, 0.1, h-0.08) centred at origin, then shifted to y=l/2
    # so it removes a 0.05 m deep pocket from the rear face.
    cut = K.box("rear_exhaust_cut", (w - 0.1, 0.1, h - 0.08))
    K.move(cut, y=l / 2)
    K.boolean(frame, cut)

    # --- Louvres inside the recess ---
    # Each louvre is a thin plate, tilted back 30° around X.
    # They are arrayed vertically (along Z) across the recess.
    louvre_template = K.box("rear_exhaust_louvre_tpl", (w - 0.1, 0.05, 0.015))
    K.rotate(louvre_template, x_deg=-30)
    K.move(louvre_template, y=l / 2 - 0.035, z=-h / 2 + 0.07)

    # Build an array of 6 louvres manually so we can join them into one object
    spacing = (h - 0.14) / 5
    louvre_list = [louvre_template]
    for i in range(1, 6):
        dup = K.copy(louvre_template, f"rear_exhaust_louvre_{i}")
        K.move(dup, z=spacing * i)
        louvre_list.append(dup)

    louvres = K.join("rear_exhaust_louvres", louvre_list)

    # Union the louvres into the frame
    K.boolean(frame, louvres, op='UNION')

    return K.join("rear_exhaust", [frame])
# FACTORY:END rear_exhaust


# FACTORY:BEGIN tow_hook
def build_tow_hook(bp: PartSpec) -> Object:
    """Tow eye: mounting plate on the +Y side and a pierced lug sticking out toward -Y.

    Input:  bp["size"] = [0.14, 0.16, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, 0.04, h), bevel=0.005, bevel_segments=1); K.move(plate, y=l / 2 - 0.02)   (sits against the hull on +Y)
      - lug = K.box(name, (0.06, l - 0.03, 0.13)); K.move(lug, y=-0.015)   (reaches y = -l/2)
      - hole = K.cylinder(name, radius=0.04, depth=0.12, segments=10, axis="X"); K.move(hole, y=-0.03); K.boolean(lug, hole)
      - K.boolean(plate, lug, op="UNION")
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Mounting plate on the +Y side (sits against the hull)
    plate = K.box(name + "_plate", (w, 0.04, h), bevel=0.005, bevel_segments=1)
    K.move(plate, y=l / 2 - 0.02)

    # Lug sticking out toward -Y
    lug = K.box(name + "_lug", (0.06, l - 0.03, 0.13))
    K.move(lug, y=-0.015)

    # Pierce hole through the lug (along X axis)
    hole = K.cylinder(name + "_hole", radius=0.04, depth=0.12, segments=10, axis="X")
    K.move(hole, y=-0.03)
    K.boolean(lug, hole)

    # Union the lug into the plate
    K.boolean(plate, lug, op="UNION")

    return plate
# FACTORY:END tow_hook


# FACTORY:BEGIN headlight_left
def build_headlight_left(bp: PartSpec) -> Object:
    """Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and guard bars above and below the lens.

    Input:  bp["size"] = [0.25, 0.14, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 220 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.03, h)); K.move(body, y=0.015)   (front face at y = -l/2 + 0.03)
      - lens recess: cut = K.cylinder(name, radius=0.055, depth=0.04, segments=12, axis="Y"); K.move(cut, y=-l / 2 + 0.03); K.boolean(body, cut)
      - guard bars: for z in (-0.065, 0.065): bar = K.box(name, (w, 0.04, 0.015)); K.move(bar, y=-l / 2 + 0.02, z=z); UNION
        (bars sit just above and below the lens and sink 0.01 m into the housing)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main housing body
    body = K.box(f"{name}_body", (w, l - 0.03, h))
    K.move(body, y=0.015)

    # Lens recess: cylinder cut into the front face
    cut = K.cylinder(f"{name}_cut", radius=0.055, depth=0.04, segments=12, axis="Y")
    K.move(cut, y=-l / 2 + 0.03)
    K.boolean(body, cut)

    # Guard bars above and below the lens
    for z in (-0.065, 0.065):
        bar = K.box(f"{name}_bar_{z:+.3f}", (w, 0.04, 0.015))
        K.move(bar, y=-l / 2 + 0.02, z=z)
        K.boolean(body, bar, op='UNION')

    return body
# FACTORY:END headlight_left


# FACTORY:BEGIN driver_hatch
def build_driver_hatch(bp: PartSpec) -> Object:
    """Driver hatch lying on the glacis: base plate, round hatch lid and three wedge periscopes along the front edge.

    Input:  bp["size"] = [0.7, 0.6, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.04), bevel=0.01, bevel_segments=1); K.move(plate, z=-h / 2 + 0.02)
      - lid = K.cylinder(name, radius=0.22, depth=0.04, segments=16, axis="Z"); K.move(lid, y=0.06, z=-h / 2 + 0.05); UNION
      - periscopes: wedge outline (y, z): (-0.04, -0.03), (0.04, -0.03), (0.04, 0.03), (0.0, 0.03)
        -> K.profile(name, points, depth=0.14, axis="X")   (front face slopes back)
        for x in (-0.2, 0.0, 0.2): copy moved to (x, -l / 2 + 0.05, h / 2 - 0.03); UNION   (top at +h/2)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Base plate - flat rectangular plate at the bottom
    plate = K.box(f"{name}_plate", (w, l, 0.04), bevel=0.01, bevel_segments=1)
    K.move(plate, z=-h / 2 + 0.02)

    # Hatch lid - round cylinder on the plate
    lid = K.cylinder(f"{name}_lid", radius=0.22, depth=0.04, segments=16, axis="Z")
    K.move(lid, y=0.06, z=-h / 2 + 0.05)
    K.boolean(plate, lid, op='UNION')

    # Three wedge periscopes along the front edge
    points = [(-0.04, -0.03), (0.04, -0.03), (0.04, 0.03), (0.0, 0.03)]
    periscope = K.profile(f"{name}_periscope", points, depth=0.14, axis="X")

    for x_pos in (-0.2, 0.0, 0.2):
        p_copy = K.copy(periscope, f"{name}_periscope_{x_pos}")
        K.move(p_copy, x=x_pos, y=-l / 2 + 0.05, z=h / 2 - 0.03)
        K.boolean(plate, p_copy, op='UNION')

    K.delete(periscope)

    return K.join(name, [plate])
# FACTORY:END driver_hatch


# FACTORY:BEGIN side_skirt_left
def build_side_skirt_left(bp: PartSpec) -> Object:
    """Heavy side skirt over the upper track run: top mounting rail with bolt heads and six armour panels with small gaps.

    Input:  bp["size"] = [0.1, 6.8, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03; pl = (l - 5 * gap) / 6   (panel length)
      - rail = K.box(name, (w, l, 0.1)); K.move(rail, z=h / 2 - 0.05)
      - for i in range(6): panel K.box(name, (w - 0.02, pl, h - 0.09), bevel=0.01, bevel_segments=1),
        K.move(panel, x=-0.01, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.045); UNION into rail   (panels overlap the rail by 0.01 m)
      - front lower corner: cutter K.box(name, (w * 2, 0.5, 0.5)); K.rotate(cutter, x_deg=45); K.move(cutter, y=-l / 2, z=-h / 2); K.boolean(rail, cutter)
      - bolt heads on the rail's outer (+X) face: b = K.cylinder(name, radius=0.025, depth=0.02, segments=6, axis="X");
        K.move(b, x=w / 2 - 0.01, y=-l / 2 + 0.3, z=h / 2 - 0.05); K.array(b, 12, (0, (l - 0.6) / 11, 0)); UNION   (heads end at x = +w/2)
    """
    w, l, h = bp["size"]
    gap = 0.03
    pl = (l - 5.0 * gap) / 6.0

    # Top mounting rail
    rail = K.box("sskirt_rail", (w, l, 0.1))
    K.move(rail, z=h / 2.0 - 0.05)

    # Six armour panels with small gaps, UNIONed into rail
    for i in range(6):
        panel = K.box(f"sskirt_panel_{i}", (w - 0.02, pl, h - 0.09), bevel=0.01, bevel_segments=1)
        K.move(panel, x=-0.01, y=-l / 2.0 + pl / 2.0 + i * (pl + gap), z=-0.045)
        rail = K.boolean(rail, panel, op='UNION')

    # Front lower corner chamfer via boolean difference
    cutter = K.box("sskirt_cutter", (w * 2.0, 0.5, 0.5))
    K.rotate(cutter, x_deg=45.0)
    K.move(cutter, y=-l / 2.0, z=-h / 2.0)
    rail = K.boolean(rail, cutter, op='DIFFERENCE')

    # Bolt heads on the rail's outer (+X) face — use 4-seg cylinders to stay under tri budget
    bolt = K.cylinder("sskirt_bolt", radius=0.025, depth=0.02, segments=4, axis="X")
    K.move(bolt, x=w / 2.0 - 0.01, y=-l / 2.0 + 0.3, z=h / 2.0 - 0.05)
    bolt_arr = K.array(bolt, 12, (0.0, (l - 0.6) / 11.0, 0.0))
    rail = K.boolean(rail, bolt_arr, op='UNION')

    return K.join("side_skirt_left", [rail])
# FACTORY:END side_skirt_left


# FACTORY:BEGIN toolbox_left
def build_toolbox_left(bp: PartSpec) -> Object:
    """Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.4, 0.8, 0.28] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.035)); K.move(body, z=-0.0175)
      - lid = K.box(name, (w, l, 0.04), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.02); UNION   (lid overhangs 0.01 m)
      - latches on the outer +X face: for y in (-l / 4, l / 4): K.box(name, (0.02, 0.06, 0.07)) moved to (w / 2 - 0.02, y, h / 2 - 0.08); UNION
    """
    w, l, h = bp["size"]
    pid = bp["id"]

    # Main body box
    body = K.box(f"{pid}_body", (w - 0.02, l - 0.02, h - 0.035))
    K.move(body, z=-0.0175)

    # Overhanging lid (slightly wider/longer than body, sits on top)
    lid = K.box(f"{pid}_lid", (w, l, 0.04), bevel=0.008, bevel_segments=1)
    K.move(lid, z=h / 2 - 0.02)
    K.boolean(body, lid, op='UNION')

    # Two latches on the outer +X face
    for y_pos in (-l / 4, l / 4):
        latch = K.box(f"{pid}_latch_{y_pos:+.2f}", (0.02, 0.06, 0.07))
        K.move(latch, x=w / 2 - 0.02, y=y_pos, z=h / 2 - 0.08)
        K.boolean(body, latch, op='UNION')

    return K.join(pid, [body])
# FACTORY:END toolbox_left


# FACTORY:BEGIN track_left
def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.65, 7.4, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 2000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.08 (belt thickness); c = l / 2 - r
      - def stadium(rad: float) -> list[tuple[float, float]]: 12 segments per end; front arc (-c - rad*sin(a), rad*cos(a))
        for a in 0..pi, rear arc (c + rad*sin(a), -rad*cos(a)) for a in 0..pi   (13 points each, (y, z), no duplicates)
      - belt = K.profile(name, stadium(R), depth=w, axis="X")
      - hole = K.profile(name, stadium(R - t), depth=w * 1.5, axis="X"); K.boolean(belt, hole)   (open loop: wheels show through)
      - grousers: n = int(2 * c / 0.2) + 1
        bottom: g = K.box(name, (w, 0.07, 0.04)); K.move(g, y=-c, z=-R - 0.01); K.array(g, n, (0, 2 * c / (n - 1), 0)); UNION into belt
        top:    same with z=+R + 0.01; UNION   (grousers stick out 0.03 m, so the bbox reaches +/- h/2)
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03          # belt outer radius (grousers add the last 0.03 m)
    t = 0.08              # belt thickness
    c = l / 2 - r         # half length of the straight runs
    name = bp["id"]
    segs = 16

    # Outer stadium: two end cylinders and a middle block, overlapping shells
    outer = K.join(f"{name}_outer", [
        K.move(K.cylinder(f"{name}_ol", R, w, segments=segs, axis="X"), y=-c),
        K.move(K.cylinder(f"{name}_or", R, w, segments=segs, axis="X"), y=c),
        K.box(f"{name}_om", (w, 2 * c, 2 * R)),
    ])
    # Inner stadium cut through along X: an open loop the wheels show through
    inner = K.join(f"{name}_inner", [
        K.move(K.cylinder(f"{name}_il", R - t, w * 1.5, segments=segs, axis="X"), y=-c),
        K.move(K.cylinder(f"{name}_ir", R - t, w * 1.5, segments=segs, axis="X"), y=c),
        K.box(f"{name}_im", (w * 1.5, 2 * c, 2 * (R - t))),
    ])
    K.boolean(outer, inner, op="DIFFERENCE", solver="MANIFOLD")

    # Grouser bars on the top and bottom runs, 0.25 m apart, standing on the belt
    n = int(2 * c / 0.25) + 1
    step = 2 * c / (n - 1)
    runs = []
    for sz in (-1, 1):
        g = K.box(f"{name}_grouser", (w, 0.07, 0.03))
        K.move(g, y=-c, z=sz * (R + 0.015))
        runs.append(K.array(g, n, (0, step, 0)))

    return K.join(name, [outer] + runs)
# FACTORY:END track_left


# FACTORY:BEGIN road_wheel_left
def build_road_wheel_left(bp: PartSpec) -> Object:
    """Paired road wheel turning about X: two discs with a gap between them, a hub through both, a dished outer face with six bolts.

    Input:  bp["size"] = [0.5, 0.66, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 360 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - two discs: for sx in (-1, 1): disc = K.cylinder(name, radius=r, depth=0.18, segments=16, axis="X"); K.move(disc, x=sx * 0.13)
        (discs span x 0.04..0.22 and -0.22..-0.04: an 0.08 m gap between them); join the two with K.join
      - dish in the outer (+X) face: cut = K.cylinder(name, radius=r - 0.09, depth=0.05, segments=16, axis="X"); K.move(cut, x=0.22); K.boolean(wheel, cut)
      - hub = K.cylinder(name, radius=0.09, depth=w, segments=12, axis="X"); K.boolean(wheel, hub, op="UNION")   (spans the full width, ties the discs together)
      - bolts: b = K.cylinder(name, radius=0.015, depth=0.03, segments=6, axis="X"); b = K.ring_array(b, 6, 0.15, axis="X");
        K.move(b, x=0.21); UNION   (bolts stand on the dish floor)
    """
    w, d, _ = bp["size"]
    r = d / 2
    name = bp["id"]

    # Inner disc and outer disc (0.18 m each, 0.08 m gap); the outer one gets a shallow dish
    inner = K.cylinder(f"{name}_inner", radius=r, depth=0.18, segments=14, axis="X")
    K.move(inner, x=-0.13)
    outer = K.cylinder(f"{name}_outer", radius=r, depth=0.18, segments=14, axis="X")
    K.move(outer, x=0.13)
    dish = K.cylinder(f"{name}_dish", radius=r - 0.09, depth=0.04, segments=14, axis="X")
    K.move(dish, x=0.22)
    K.boolean(outer, dish)

    # Full-width hub through both discs, and six bolt heads on the dish floor
    hub = K.cylinder(f"{name}_hub", radius=0.09, depth=w, segments=10, axis="X")
    bolts = K.ring_array(K.cylinder(f"{name}_bolt", radius=0.015, depth=0.02, segments=6, axis="X"), 6, 0.15, axis="X")
    K.move(bolts, x=0.21)

    # Closed shells joined into one object
    return K.join(name, [inner, outer, hub, bolts])
# FACTORY:END road_wheel_left


# FACTORY:BEGIN drive_sprocket_left
def build_drive_sprocket_left(bp: PartSpec) -> Object:
    """Rear drive sprocket turning about X: two toothed rings with a gap between them and a hub.

    Input:  bp["size"] = [0.5, 0.78, 0.78] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - for sx in (-1, 1): ring = K.cylinder(name, radius=r - 0.08, depth=0.12, segments=16, axis="X"); K.move(ring, x=sx * 0.12)
        teeth = K.ring_array(K.box(name, (0.12, 0.1, 0.1)), 13, r - 0.05, axis="X"); K.move(teeth, x=sx * 0.12); UNION teeth into ring
        (Y is the radial direction for ring_array axis "X"; the tooth tips reach radius r)
      - hub = K.cylinder(name, radius=0.12, depth=w, segments=12, axis="X"); UNION both rings into the hub
    """
    w, d, _ = bp["size"]
    r = d / 2
    name = bp["id"]

    pieces = []
    for sx in (-1, 1):
        # Toothed ring: disc plus 12 teeth whose tips reach radius r (Y is radial for axis "X")
        ring = K.cylinder(f"{name}_ring", radius=r - 0.08, depth=0.12, segments=16, axis="X")
        teeth = K.ring_array(K.box(f"{name}_tooth", (0.12, 0.1, 0.1)), 12, r - 0.05, axis="X")
        K.move(ring, x=sx * 0.12)
        K.move(teeth, x=sx * 0.12)
        pieces += [ring, teeth]

    hub = K.cylinder(f"{name}_hub", radius=0.12, depth=w, segments=12, axis="X")
    return K.join(name, pieces + [hub])
# FACTORY:END drive_sprocket_left


# FACTORY:BEGIN idler_wheel_left
def build_idler_wheel_left(bp: PartSpec) -> Object:
    """Front idler wheel turning about X: disc with six round lightening holes, a rim lip on the outer face and a hub.

    Input:  bp["size"] = [0.5, 0.78, 0.78] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.34, segments=20, axis="X")
      - lightening holes: holes = K.ring_array(K.cylinder(name, radius=0.07, depth=0.5, segments=10, axis="X"), 6, 0.23, axis="X"); K.boolean(disc, holes)
      - rim lip on the outer face: lip = K.tube(name, radius_outer=r, radius_inner=r - 0.05, depth=0.04, segments=20, axis="X"); K.move(lip, x=0.17 + 0.01); UNION
      - hub = K.cylinder(name, radius=0.1, depth=w, segments=12, axis="X"); UNION
    """
    w, d, _ = bp["size"]
    r = d / 2  # 0.39

    # Main disc - cylinder along X axis
    disc = K.cylinder("idler_disc", radius=r, depth=0.34, segments=16, axis="X")

    # Lightening holes - 6 holes in a ring, subtracted from disc
    hole_cyl = K.cylinder("idler_hole_template", radius=0.07, depth=0.5, segments=8, axis="X")
    holes = K.ring_array(hole_cyl, count=6, radius=0.23, axis="X")
    K.boolean(disc, holes, op="DIFFERENCE")

    # Rim lip on the outer face (at x = +0.17)
    lip = K.tube("idler_lip", radius_outer=r, radius_inner=r - 0.05, depth=0.04, segments=16, axis="X")
    K.move(lip, x=0.17 + 0.01)

    # Hub - cylinder spanning the full width, centered
    hub = K.cylinder("idler_hub", radius=0.1, depth=w, segments=8, axis="X")

    # Join all parts into one object
    result = K.join("idler_wheel_left", [disc, lip, hub])

    # Smooth shading
    K.shade_auto(result)

    return result
# FACTORY:END idler_wheel_left


# FACTORY:BEGIN turret_body
def build_turret_body(bp: PartSpec) -> Object:
    """Main turret block: wide flat plan with chamfered front corners, sides leaning in, front face sloped back.

    Input:  bp["size"] = [3, 3, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - plan outline (x, y): (-hx + 0.4, -hy), (hx - 0.4, -hy), (hx, -hy + 0.4), (hx, hy), (-hx, hy), (-hx, -hy + 0.4)
        -> K.profile(name, points, depth=h, axis="Z")   (front corners chamfered 0.4 m)
      - K.taper(ob, axis="Z", factor=0.85)   (sides lean in; the base keeps the full size)
      - front face slope: cutter K.box(name, (w * 1.2, 0.42, 0.42)); K.rotate(cutter, x_deg=45); K.move(cutter, y=-hy, z=hz); K.boolean(ob, cutter)
        (removes about 0.3 m from the top front edge)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # 1. Plan outline with chamfered front corners, extruded along Z
    points = [
        (-hx + 0.4, -hy),
        (hx - 0.4, -hy),
        (hx, -hy + 0.4),
        (hx, hy),
        (-hx, hy),
        (-hx, -hy + 0.4),
    ]
    ob = K.profile("turret_body_profile", points, depth=h, axis="Z")

    # 2. Taper: sides lean in toward top (factor=0.85)
    K.taper(ob, axis="Z", factor=0.85)

    # 3. Front face slope via boolean cutter
    # The cutter is a box that, when rotated 45° and positioned, slices the front top edge
    cutter = K.box("turret_slope_cutter", (w * 1.2, 0.42, 0.42))
    K.rotate(cutter, x_deg=45)
    K.move(cutter, y=-hy, z=hz)
    K.boolean(ob, cutter, op="DIFFERENCE", solver="EXACT")

    # 4. Bevel edges for softer look
    K.bevel_edges(ob, 0.02, segments=1)

    return ob
# FACTORY:END turret_body


# FACTORY:BEGIN turret_cheek_left
def build_turret_cheek_left(bp: PartSpec) -> Object:
    """Arrowhead cheek armour block on the turret front: in plan the front edge sweeps back toward the outer side, with three bolt heads on top.

    Input:  bp["size"] = [0.7, 1.2, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y): (-hx, -hy), (hx, -hy + 0.7), (hx, hy), (-hx, hy)
        -> K.profile(name, points, depth=h, axis="Z")   (inner front corner forward, outer side swept back: an arrowhead with its twin)
      - K.taper(ob, axis="Z", factor=0.92); K.bevel_edges(ob, 0.02, segments=1)
      - bolt heads on top: for y in (-0.1, 0.15, 0.4): b = K.cylinder(name, radius=0.03, depth=0.03, segments=8, axis="Z");
        K.move(b, x=0.0, y=y, z=h / 2 - 0.015); UNION   (heads sink 0.015 m, tops at +h/2)
    """
    w, l, h = bp["size"]
    hx, hy = w / 2, l / 2

    # --- Arrowhead profile in plan (XY plane), extruded along Z ---
    points = [
        (-hx, -hy),       # bottom-left  (-0.35, -0.6)
        (hx, -hy + 0.7),  # front-right swept back  (0.35, 0.1)
        (hx, hy),         # top-right  (0.35, 0.6)
        (-hx, hy),        # top-left  (-0.35, 0.6)
    ]
    cheek = K.profile("turret_cheek_left", points, depth=h, axis="Z")

    # --- Taper and bevel ---
    K.taper(cheek, axis="Z", factor=0.92)
    K.bevel_edges(cheek, 0.02, segments=1)

    # --- Bolt heads on top surface ---
    bolt_positions = (-0.1, 0.15, 0.4)
    for y_pos in bolt_positions:
        bolt = K.cylinder(
            f"bolt_{y_pos}", radius=0.03, depth=0.03, segments=8, axis="Z"
        )
        K.move(bolt, x=0.0, y=y_pos, z=h / 2 - 0.015)
        K.boolean(cheek, bolt, op="UNION")

    return cheek
# FACTORY:END turret_cheek_left


# FACTORY:BEGIN turret_bustle
def build_turret_bustle(bp: PartSpec) -> Object:
    """Rear turret bustle (ammo rack): box with a chamfered rear-lower edge, sides leaning in, three blow-out panels recessed into the roof.

    Input:  bp["size"] = [2.6, 1.3, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (hy - 0.35, -hz), (hy, -hz + 0.25), (hy, hz), (-hy, hz)
        -> K.profile(name, points, depth=w, axis="X")   (rear-lower edge chamfered)
      - K.taper(ob, axis="Z", factor=0.92)
      - blow-out panels: for x in (-0.8, 0.0, 0.8): cut = K.box(name, (0.65, 0.8, 0.04)); K.move(cut, x=x, z=hz); K.boolean(ob, cut)   (0.02 m deep recesses)
      - K.bevel_edges(ob, 0.015, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side outline with chamfered rear-lower edge, extruded along X
    points = [
        (-hy, -hz),           # left-bottom
        (hy - 0.35, -hz),     # chamfer start on right
        (hy, -hz + 0.25),     # chamfer end on right
        (hy, hz),             # right-top
        (-hy, hz),            # left-top
    ]
    ob = K.profile("turret_bustle_profile", points, depth=w, axis="X")

    # Taper so sides lean in toward the top
    K.taper(ob, axis="Z", factor=0.92)

    # Three blow-out panel recesses (0.02 m deep)
    for x_pos in (-0.8, 0.0, 0.8):
        cut = K.box("bustle_panel_cut", (0.65, 0.8, 0.06))
        K.move(cut, x=x_pos, z=hz - 0.01)
        K.boolean(ob, cut)

    # Soften edges
    K.bevel_edges(ob, 0.015, segments=1)

    return ob
# FACTORY:END turret_bustle


# FACTORY:BEGIN commander_cupola
def build_commander_cupola(bp: PartSpec) -> Object:
    """Commander cupola: round ring with eight vision blocks around it, round hatch lid with a hinge and handle on top.

    Input:  bp["size"] = [0.8, 0.8, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 550 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.16, segments=16, axis="Z"); K.move(ring, z=zb + 0.08)
      - vision blocks: vbs = K.ring_array(K.box(name, (0.07, 0.12, 0.07)), 8, w / 2 - 0.035, axis="Z"); K.move(vbs, z=zb + 0.1); UNION
        (X is radial for ring_array axis "Z"; outer faces at radius w/2)
      - lid = K.cylinder(name, radius=0.3, depth=0.06, segments=16, axis="Z"); K.move(lid, z=zb + 0.16 + 0.03); UNION
      - hinge = K.box(name, (0.1, 0.2, 0.05)); K.move(hinge, x=-0.28, z=zb + 0.2); UNION
      - handle = K.box(name, (0.2, 0.03, 0.05)); K.move(handle, z=h / 2 - 0.025); UNION
    """
    w, _, h = bp["size"]
    zb = -h / 2
    name = bp["id"]

    # --- Base ring (solid cylinder) ---
    ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.16, segments=16, axis="Z")
    K.move(ring, z=zb + 0.08)

    # --- 8 vision blocks around the ring ---
    vb = K.box(name + "_vb", (0.07, 0.12, 0.07))
    vbs = K.ring_array(vb, 8, w / 2 - 0.035, axis="Z")
    K.move(vbs, z=zb + 0.1)

    # Union vision blocks into ring
    ring = K.boolean(ring, vbs, op="UNION", solver="EXACT")

    # --- Hatch lid on top ---
    lid = K.cylinder(name + "_lid", radius=0.3, depth=0.06, segments=16, axis="Z")
    K.move(lid, z=zb + 0.16 + 0.03)
    ring = K.boolean(ring, lid, op="UNION", solver="EXACT")

    # --- Hinge on the side ---
    hinge = K.box(name + "_hinge", (0.1, 0.2, 0.05))
    K.move(hinge, x=-0.28, z=zb + 0.2)
    ring = K.boolean(ring, hinge, op="UNION", solver="EXACT")

    # --- Handle on top ---
    handle = K.box(name + "_handle", (0.2, 0.03, 0.05))
    K.move(handle, z=h / 2 - 0.025)
    ring = K.boolean(ring, handle, op="UNION", solver="EXACT")

    K.shade_auto(ring)
    return ring
# FACTORY:END commander_cupola


# FACTORY:BEGIN commander_sight
def build_commander_sight(bp: PartSpec) -> Object:
    """Independent commander sight: short round pedestal with a boxy head on top and a recessed window on its front (-Y) face.

    Input:  bp["size"] = [0.35, 0.35, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zb = -h / 2
      - pedestal = K.cylinder(name, radius=0.08, depth=0.22, segments=12, axis="Z"); K.move(pedestal, z=zb + 0.11)
      - head = K.box(name, (w, l, 0.28), bevel=0.02, bevel_segments=1); K.move(head, z=h / 2 - 0.14); UNION
      - window: cut = K.box(name, (0.22, 0.06, 0.12)); K.move(cut, y=-l / 2, z=h / 2 - 0.14); K.boolean(head, cut)   (0.03 m deep)
      - visor over the window: v = K.box(name, (0.26, 0.04, 0.03)); K.move(v, y=-l / 2 + 0.02, z=h / 2 - 0.05); UNION
    """
    w, l, h = bp["size"]
    zb = -h / 2
    name = "commander_sight"

    # Pedestal: short round cylinder at the base
    pedestal = K.cylinder(f"{name}_pedestal", radius=0.08, depth=0.22, segments=12, axis="Z")
    K.move(pedestal, z=zb + 0.11)

    # Head: boxy top section with bevelled edges
    head = K.box(f"{name}_head", (w, l, 0.28), bevel=0.02, bevel_segments=1)
    K.move(head, z=h / 2 - 0.14)

    # Union pedestal and head together
    body = K.join(f"{name}_body", [pedestal, head])

    # Window recess: boolean cut into the front (-Y) face of the head
    cut = K.box(f"{name}_cut", (0.22, 0.06, 0.12))
    K.move(cut, y=-l / 2, z=h / 2 - 0.14)
    K.boolean(body, cut, op='DIFFERENCE')

    # Visor: small box protruding over the window on the front face
    visor = K.box(f"{name}_visor", (0.26, 0.04, 0.03))
    K.move(visor, y=-l / 2 + 0.02, z=h / 2 - 0.05)
    K.boolean(body, visor, op='UNION')

    return body
# FACTORY:END commander_sight


# FACTORY:BEGIN gunner_sight
def build_gunner_sight(bp: PartSpec) -> Object:
    """Gunner sight doghouse: bevelled box with a recessed window on its front (-Y) face and a tilted armour hood above the window.

    Input:  bp["size"] = [0.6, 0.6, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h - 0.05), bevel=0.02, bevel_segments=1); K.move(body, z=-0.025)
      - window: cut = K.box(name, (w * 0.7, 0.06, 0.12)); K.move(cut, y=-l / 2, z=-0.04); K.boolean(body, cut)   (0.03 m deep)
      - hood: hood = K.box(name, (w * 0.75, 0.25, 0.03)); K.rotate(hood, x_deg=-20)   (front edge raised);
        K.move(hood, y=-l / 2 + 0.12, z=h / 2 - 0.057); UNION   (top of the part at +h/2)
    """
    w, l, h = bp["size"]

    # Main body: bevelled box, shifted down so top sits at +h/2
    body = K.box("gunner_sight_body", (w, l, h - 0.05), bevel=0.02, bevel_segments=1)
    K.move(body, z=-0.025)

    # Window recess: boolean cut into the front (-Y) face, 0.03m deep
    cut = K.box("gunner_sight_window_cut", (w * 0.7, 0.06, 0.12))
    K.move(cut, y=-l / 2, z=-0.04)
    K.boolean(body, cut, op='DIFFERENCE')

    # Tilted armour hood on top
    hood = K.box("gunner_sight_hood", (w * 0.75, 0.25, 0.03))
    K.rotate(hood, x_deg=-20)
    K.move(hood, y=-l / 2 + 0.12, z=h / 2 - 0.057)
    K.boolean(body, hood, op='UNION')

    return K.join("gunner_sight", [body])
# FACTORY:END gunner_sight


# FACTORY:BEGIN loader_hatch
def build_loader_hatch(bp: PartSpec) -> Object:
    """Loader hatch: flat ring with a round lid, hinge block and handle.

    Input:  bp["size"] = [0.7, 0.7, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]
      - ring = K.tube(name, radius_outer=w / 2, radius_inner=w / 2 - 0.08, depth=0.06, segments=16, axis="Z"); K.move(ring, z=-h / 2 + 0.03)
      - floor = K.cylinder(name, radius=w / 2 - 0.07, depth=0.03, segments=16, axis="Z"); K.move(floor, z=-h / 2 + 0.015); UNION   (closes the ring)
      - lid = K.cylinder(name, radius=w / 2 - 0.06, depth=0.05, segments=16, axis="Z"); K.move(lid, z=h / 2 - 0.025); UNION
      - hinge = K.box(name, (0.08, 0.18, 0.04)); K.move(hinge, x=-w / 2 + 0.1, z=h / 2 - 0.02); UNION
      - handle = K.box(name, (0.16, 0.03, 0.03)); K.move(handle, x=0.1, z=h / 2 - 0.015); UNION
    """
    w, _, h = bp["size"]
    segs = 12  # keep under 250 tri budget

    # Main ring body (tube)
    ring = K.tube("loader_hatch_ring", radius_outer=w / 2, radius_inner=w / 2 - 0.08, depth=0.06, segments=segs, axis="Z")
    K.move(ring, z=-h / 2 + 0.03)

    # Floor cylinder fills the entire inner hole to close the bottom
    floor = K.cylinder("loader_hatch_floor", radius=w / 2 - 0.07, depth=0.06, segments=segs, axis="Z")
    K.move(floor, z=-h / 2 + 0.03)
    K.boolean(ring, floor, op='UNION')

    # Lid cylinder sits on top of the ring
    lid = K.cylinder("loader_hatch_lid", radius=w / 2 - 0.06, depth=0.05, segments=segs, axis="Z")
    K.move(lid, z=h / 2 - 0.025)
    K.boolean(ring, lid, op='UNION')

    # Hinge block on the left side
    hinge = K.box("loader_hatch_hinge", (0.08, 0.18, 0.04))
    K.move(hinge, x=-w / 2 + 0.1, z=h / 2 - 0.02)
    K.boolean(ring, hinge, op='UNION')

    # Handle on the right side
    handle = K.box("loader_hatch_handle", (0.16, 0.03, 0.03))
    K.move(handle, x=0.1, z=h / 2 - 0.015)
    K.boolean(ring, handle, op='UNION')

    return ring
# FACTORY:END loader_hatch


# FACTORY:BEGIN roof_mg
def build_roof_mg(bp: PartSpec) -> Object:
    """Pintle-mounted machine gun pointing -Y: post, cradle, receiver, long thin barrel with flash hider, ammo box on the left, case bag on the right, spade grips at the back.

    Input:  bp["size"] = [0.3, 1.2, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zb = -h / 2; zg = zb + 0.26 (gun line)
      - post = K.cylinder(name, radius=0.04, depth=0.16, segments=8, axis="Z"); K.move(post, z=zb + 0.08)
      - cradle = K.box(name, (0.12, 0.3, 0.08)); K.move(cradle, y=0.1, z=zb + 0.19); UNION
      - receiver = K.box(name, (0.1, 0.45, 0.12)); K.move(receiver, y=0.15, z=zg); UNION
      - barrel = K.cylinder(name, radius=0.02, depth=0.55, segments=8, axis="Y"); K.move(barrel, y=-0.3, z=zg); UNION
      - flash hider = K.cylinder(name, radius=0.03, depth=0.08, segments=8, axis="Y"); K.move(it, y=-l / 2 + 0.04, z=zg); UNION   (front at -l/2)
      - ammo box = K.box(name, (0.12, 0.2, 0.15)); K.move(it, x=w / 2 - 0.06, y=0.15, z=zg - 0.03); UNION
      - case bag = K.box(name, (0.12, 0.15, 0.12)); K.move(it, x=-w / 2 + 0.06, y=0.15, z=zg - 0.04); UNION
      - spade grips = K.box(name, (0.12, 0.2, 0.1)); K.move(it, y=l / 2 - 0.1, z=zg); UNION   (back at +l/2)
      - rear sight = K.box(name, (0.03, 0.04, 0.04)); K.move(it, y=0.3, z=h / 2 - 0.02); UNION   (top at +h/2)
    """
    w, l, h = bp["size"]
    zb = -h / 2  # -0.175

    # Post (pintle mount base)
    post = K.cylinder("roof_mg_post", radius=0.04, depth=0.16, segments=8, axis="Z")
    K.move(post, z=zb + 0.08)

    # Cradle (supports receiver on post)
    cradle = K.box("roof_mg_cradle", (0.12, 0.3, 0.1))
    K.move(cradle, y=0.1, z=zb + 0.045)

    # Receiver (main body of the gun)
    receiver = K.box("roof_mg_receiver", (0.1, 0.45, 0.12))
    K.move(receiver, y=0.15, z=zb + 0.26)

    # Barrel (long tube pointing -Y)
    barrel = K.cylinder("roof_mg_barrel", radius=0.02, depth=0.55, segments=8, axis="Y")
    K.move(barrel, y=-0.3, z=zb + 0.26)

    # Flash hider (wider tip at front of barrel, -Y end)
    flash_hider = K.cylinder("roof_mg_flash_hider", radius=0.03, depth=0.08, segments=8, axis="Y")
    K.move(flash_hider, y=-0.51, z=zb + 0.26)

    # Ammo box (left side, +X)
    ammo_box = K.box("roof_mg_ammo_box", (0.12, 0.2, 0.15))
    K.move(ammo_box, x=w / 2 - 0.06, y=0.15, z=zb + 0.26 - 0.03)

    # Case bag (right side, -X)
    case_bag = K.box("roof_mg_case_bag", (0.12, 0.15, 0.12))
    K.move(case_bag, x=-w / 2 + 0.06, y=0.15, z=zb + 0.26 - 0.04)

    # Spade grips (back at +Y end)
    spade_grips = K.box("roof_mg_spade_grips", (0.12, 0.2, 0.1))
    K.move(spade_grips, y=0.55, z=zb + 0.26)

    # Rear sight (top of assembly, +Z end)
    rear_sight = K.box("roof_mg_rear_sight", (0.03, 0.04, 0.04))
    K.move(rear_sight, y=0.3, z=h / 2 - 0.02)

    # Join everything into one object
    return K.join("roof_mg", [post, cradle, receiver, barrel, flash_hider,
                               ammo_box, case_bag, spade_grips, rear_sight])
# FACTORY:END roof_mg


# FACTORY:BEGIN smoke_launcher_left
def build_smoke_launcher_left(bp: PartSpec) -> Object:
    """Smoke grenade launcher: six short open tubes in two rows of three, pointing forward (-Y) and up 30 degrees, on a mounting block.

    Input:  bp["size"] = [0.35, 0.4, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - mount = K.box(name, (w, 0.14, 0.1), bevel=0.008, bevel_segments=1); K.move(mount, y=l / 2 - 0.07, z=-h / 2 + 0.05)
      - six tubes: for x in (-0.11, 0.0, 0.11) and dz in (0.0, 0.09):
        t = K.tube(name, radius_outer=0.045, radius_inner=0.035, depth=0.25, segments=10, axis="Y"); K.rotate(t, x_deg=-30)   (front -Y end rises);
        K.move(t, x=x, y=-0.04, z=-0.03 + dz); UNION each into mount
      - the tube backs must sink into the mount; check K.dims against bp["size"] and shift the tube y/z offsets if the bbox is off
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Mounting block at the back, tall enough for both tube rows to sink into
    # (y 0.06..0.2, z -0.15..0.05)
    mount = K.box(f"{name}_mount", (w, 0.14, 0.2), bevel=0.008, bevel_segments=1)
    K.move(mount, y=l / 2 - 0.07, z=-h / 2 + 0.1)

    # Six open tubes in two rows of three, front (-Y) ends raised 30 degrees.
    # 0.28 m tubes centred at y -0.04 span y -0.184..0.104; rows 0.095 apart in z stay
    # 0.082 apart across the tilt, clear of each other (0.08 m diameter).
    tubes = []
    for dz in (0.0, 0.095):
        for x in (-0.11, 0.0, 0.11):
            t = K.tube(f"{name}_tube", radius_outer=0.04, radius_inner=0.031, depth=0.28,
                       segments=8, axis="Y")
            K.rotate(t, x_deg=-30)
            K.move(t, x=x, y=-0.04, z=-0.045 + dz)
            tubes.append(t)

    # Closed shells joined into one object (tube backs overlap the mount)
    return K.join(name, [mount] + tubes)
# FACTORY:END smoke_launcher_left


# FACTORY:BEGIN stowage_box_left
def build_stowage_box_left(bp: PartSpec) -> Object:
    """Turret side stowage box: body with an overhanging lid, three vertical ribs and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.35, 1.4, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.04)); K.move(body, x=-0.01, z=-0.02)
      - lid = K.box(name, (w, l, 0.04), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.02); UNION
      - ribs on the outer +X face: for y in (-0.45, 0.0, 0.45): K.box(name, (0.02, 0.05, h - 0.06)) moved to (w / 2 - 0.02, y, -0.03); UNION
      - latches: for y in (-0.22, 0.22): K.box(name, (0.02, 0.06, 0.07)) moved to (w / 2 - 0.02, y, h / 2 - 0.09); UNION
    """
    w, l, h = bp["size"]
    name = "stowage_box_left"

    # Main body
    body = K.box(name, (w - 0.02, l - 0.02, h - 0.04))
    K.move(body, x=-0.01, z=-0.02)

    # Overhanging lid with bevel
    lid = K.box(name + "_lid", (w, l, 0.04), bevel=0.008, bevel_segments=1)
    K.move(lid, z=h / 2 - 0.02)

    # Three vertical ribs on the outer +X face
    ribs = []
    for y_pos in (-0.45, 0.0, 0.45):
        rib = K.box(name + "_rib", (0.02, 0.05, h - 0.06))
        K.move(rib, x=w / 2 - 0.02, y=y_pos, z=-0.03)
        ribs.append(rib)

    # Two latches on the outer +X face
    latches = []
    for y_pos in (-0.22, 0.22):
        latch = K.box(name + "_latch", (0.02, 0.06, 0.07))
        K.move(latch, x=w / 2 - 0.02, y=y_pos, z=h / 2 - 0.09)
        latches.append(latch)

    # Union all parts together
    all_objs = [body, lid] + ribs + latches
    return K.join(name, all_objs)
# FACTORY:END stowage_box_left


# FACTORY:BEGIN sensor_mast
def build_sensor_mast(bp: PartSpec) -> Object:
    """Crosswind sensor mast: round base, thin pole and a small cross vane on top.

    Input:  bp["size"] = [0.1, 0.1, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - base = K.cylinder(name, radius=0.05, depth=0.05, segments=10, axis="Z"); K.move(base, z=zb + 0.025)
      - pole = K.cylinder(name, radius=0.015, depth=h - 0.1, segments=8, axis="Z"); K.move(pole, z=zb + 0.05 + (h - 0.1) / 2); UNION
      - vane: a = K.box(name, (w, 0.02, 0.06)); b = K.box(name, (0.02, w, 0.06)); move both to z = h / 2 - 0.03; UNION both
    """
    w, _, h = bp["size"]
    zb = -h / 2

    # Base disc
    base = K.cylinder("sensor_mast_base", radius=0.05, depth=0.05, segments=8, axis="Z")
    K.move(base, z=zb + 0.025)

    # Thin pole rising from base
    pole = K.cylinder("sensor_mast_pole", radius=0.015, depth=h - 0.1, segments=5, axis="Z")
    K.move(pole, z=zb + 0.05 + (h - 0.1) / 2)
    base = K.boolean(base, pole, op='UNION')

    # Cross vane on top
    vane_a = K.box("sensor_mast_vane_a", (w, 0.02, 0.06))
    K.move(vane_a, z=h / 2 - 0.03)

    vane_b = K.box("sensor_mast_vane_b", (0.02, w, 0.06))
    K.move(vane_b, z=h / 2 - 0.03)

    # Union both vanes into the assembly
    result = K.boolean(base, vane_a, op='UNION')
    result = K.boolean(result, vane_b, op='UNION')

    return result
# FACTORY:END sensor_mast


# FACTORY:BEGIN antenna
def build_antenna(bp: PartSpec) -> Object:
    """Radio antenna: round base, short spring section and a thin tapering whip.

    Input:  bp["size"] = [0.08, 0.08, 1] m (x width, y length, z height)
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

    # Round base cylinder at bottom of antenna
    base = K.cylinder("antenna_base", radius=w / 2, depth=0.1, segments=8, axis="Z")
    K.move(base, z=zb + 0.05)

    # Spring section (solid cylinder for simplicity)
    spring = K.cylinder("antenna_spring", radius=0.02, depth=0.09, segments=8, axis="Z")
    K.move(spring, z=zb + 0.14)

    # Tapering whip cone
    whip_depth = h - 0.18
    whip = K.cone("antenna_whip", radius_bottom=0.012, radius_top=0.005, depth=whip_depth, segments=6, axis="Z")
    K.move(whip, z=zb + 0.18 + whip_depth / 2)

    # Union all three into one object
    antenna = K.join("antenna", [base, spring, whip])
    return antenna
# FACTORY:END antenna


# FACTORY:BEGIN gun_mantlet
def build_gun_mantlet(bp: PartSpec) -> Object:
    """Gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.

    Input:  bp["size"] = [0.8, 0.5, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 350 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.1, h), bevel=0.04, bevel_segments=2); K.move(body, y=0.05)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.2, depth=0.12, segments=16, axis="Y"); K.move(collar, y=-l / 2 + 0.06); UNION   (front at -l/2)
      - coax port: port = K.cylinder(name, radius=0.03, depth=0.14, segments=8, axis="Y"); K.move(port, x=0.28, z=-0.1, y=-l / 2 + 0.1); K.boolean(body, port)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body box with bevelled edges
    body = K.box(f"{name}_body", (w, l - 0.1, h), bevel=0.04, bevel_segments=2)
    K.move(body, y=0.05)

    # Barrel collar cylinder — UNION into body
    collar = K.cylinder(f"{name}_collar", radius=0.2, depth=0.12, segments=16, axis="Y")
    K.move(collar, y=-l / 2 + 0.06)
    body = K.boolean(body, collar, op='UNION')

    # Coaxial gun port — DIFFERENCE cut into body
    port = K.cylinder(f"{name}_port", radius=0.03, depth=0.14, segments=8, axis="Y")
    K.move(port, x=0.28, z=-0.1, y=-l / 2 + 0.1)
    body = K.boolean(body, port, op='DIFFERENCE')

    return K.join(name, [body])
# FACTORY:END gun_mantlet


# FACTORY:BEGIN gun_barrel
def build_gun_barrel(bp: PartSpec) -> Object:
    """120 mm-class smoothbore gun along Y, muzzle toward -Y: slightly tapered tube, fume extractor, thermal sleeve bands, muzzle collar, muzzle reference sensor, hollow bore.

    Input:  bp["size"] = [0.3, 5.2, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.095, depth=l - 0.05, segments=20, axis="Y"); K.move(tube, y=0.025)   (spans -hy+0.05 .. hy)
      - K.taper(tube, axis="Y", factor=1.2)   (breech end (+Y) wider; muzzle radius 0.095)
      - muzzle collar = K.cylinder(name, radius=0.105, depth=0.08, segments=20, axis="Y"); K.move(it, y=-hy + 0.04); UNION   (front at -l/2)
      - fume extractor = K.cylinder(name, radius=w / 2, depth=0.6, segments=20, axis="Y"); K.bevel_edges(it, 0.03, segments=2);
        K.move(it, y=-hy + l * 0.55); UNION
      - thermal sleeve bands: for y in (-2.0, -1.5, -1.0, 1.0, 1.6): band radius = local tube radius + 0.012 (radius at y is
        0.095 * (1 + 0.2 * (y + hy - 0.05) / (l - 0.05))); band = K.cylinder(name, radius=..., depth=0.03, segments=20, axis="Y"); UNION
      - muzzle reference sensor = K.box(name, (0.06, 0.1, 0.05)); K.move(it, y=-hy + 0.2, z=0.12); UNION
      - bore = K.cylinder(name, radius=0.06, depth=l * 1.1, segments=16, axis="Y"); K.boolean(tube, bore)   (open both ends)
    """
    w, l, h = bp["size"]
    hy = l / 2

    # --- Main barrel tube (tapered) ---
    tube = K.cylinder("gun_barrel_tube", radius=0.095, depth=l - 0.05, segments=16, axis="Y")
    K.move(tube, y=0.025)
    K.taper(tube, axis="Y", factor=1.2)

    # --- Hollow bore on the tube FIRST (before joining other parts) ---
    bore = K.cylinder("gun_barrel_bore", radius=0.06, depth=l - 0.05, segments=16, axis="Y")
    K.boolean(tube, bore, op='DIFFERENCE')

    # --- Muzzle collar (front end, at -Y) ---
    collar = K.cylinder("gun_barrel_collar", radius=0.105, depth=0.08, segments=16, axis="Y")
    K.move(collar, y=-hy + 0.04)

    # --- Fume extractor (side ring around barrel) ---
    extractor = K.cylinder("gun_barrel_extractor", radius=w / 2, depth=0.6, segments=16, axis="Y")
    K.bevel_edges(extractor, 0.03, segments=2)
    K.move(extractor, y=-hy + l * 0.55)

    # --- Thermal sleeve bands ---
    bands = []
    band_ys = (-2.0, -1.5, -1.0, 1.0, 1.6)
    for y_pos in band_ys:
        tube_r = 0.095 * (1.0 + 0.2 * (y_pos + hy - 0.05) / (l - 0.05))
        band = K.cylinder("gun_barrel_band", radius=tube_r + 0.012, depth=0.03, segments=12, axis="Y")
        K.move(band, y=y_pos)
        bands.append(band)

    # --- Muzzle reference sensor (small box on side near muzzle) ---
    sensor = K.box("gun_barrel_sensor", (0.06, 0.1, 0.05))
    K.move(sensor, y=-hy + 0.2, z=0.12)

    # --- Join all parts into one assembly ---
    assembly = K.join("gun_barrel_assembly", [tube, collar, extractor] + bands + [sensor])

    return assembly
# FACTORY:END gun_barrel
