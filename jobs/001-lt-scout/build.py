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
    """Lower hull tub between the tracks: one side-profile extrusion across the full width.

    Input:  bp["size"] = [2, 5.6, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.2, -hz), (-hy + 0.6, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
      - K.assign(ob, K.material("armor_olive")) is done by the runner; skip it
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z) — front to rear to bottom rear to bottom front
    points = [
        (-hy, hz),       # top front
        (hy, hz),        # top rear
        (hy - 0.2, -hz), # bottom rear (0.2m in front of top rear)
        (-hy + 0.6, -hz),# bottom front (0.6m behind top front)
    ]

    ob = K.profile("hull_lower_profile", points, depth=w, axis="X")
    K.bevel_edges(ob, 0.02, segments=1)
    return ob
# FACTORY:END hull_lower


# FACTORY:BEGIN hull_upper
def build_hull_upper(bp: PartSpec) -> Object:
    """Low upper hull deck overhanging the tracks, long shallow glacis, chamfered sides, raised engine grille.

    Input:  bp["size"] = [2.8, 5.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2; zt = hz - 0.06 (deck top; the grille adds the last 0.06)
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.1), (-hy + 1.4, zt), (hy, zt), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (glacis: front 1.4 m slopes down to 0.1 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(size=(0.212, l * 1.2, 0.212)), K.rotate(y_deg=45),
        K.move(x=sx * w / 2, z=zt), K.boolean(body, cutter)   (removes a 0.15 m chamfer along each top side edge)
      - engine grille: K.box(size=(1.4, 1.2, 0.08)) moved to (0, hy - 0.8, zt + 0.02) so its top is at hz;
        K.boolean(body, grille, op="UNION")
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    zt = hz - 0.06  # deck top; the grille adds the last 0.06 to reach hz

    # Side profile with glacis - extruded along X
    points = [
        (-hy, -hz),
        (-hy, -hz + 0.1),
        (-hy + 1.4, zt),
        (hy, zt),
        (hy, -hz),
    ]
    body = K.profile("hull_upper_profile", points, depth=w, axis="X")

    # Side chamfers: 45° rotated boxes cut into top side edges
    for sx in (-1, 1):
        cutter = K.box("chamfer_cutter", size=(0.212, l * 1.2, 0.212))
        K.rotate(cutter, y_deg=45)
        K.move(cutter, x=sx * w / 2, z=zt)
        body = K.boolean(body, cutter, op="DIFFERENCE")

    # Engine grille block at the rear top, unioned into body
    grille = K.box("engine_grille", size=(1.4, 1.2, 0.08))
    K.move(grille, x=0, y=hy - 0.8, z=zt + 0.02)
    body = K.boolean(body, grille, op="UNION")

    return K.join("hull_upper", [body])
# FACTORY:END hull_upper


# FACTORY:BEGIN track_left
def build_track_left(bp: PartSpec) -> Object:
    """One track run seen from the side: stadium-shaped belt with five road wheels on the outer (+X) face.

    Input:  bp["size"] = [0.6, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; c = l / 2 - r   (centres of the two end arcs at y = -c and y = +c)
      - stadium outline (y, z): 12 segments per end; front arc points (-c - r*sin(t), r*cos(t)) for t in 0..pi,
        rear arc (c + r*sin(t), -r*cos(t)) for t in 0..pi   (13 points each, no duplicates)
      - belt = K.profile(name, points, depth=w - 0.05, axis="X"); K.move(belt, x=-0.025)   (outer face at x = w/2 - 0.05)
      - wheel = K.cylinder(name, radius=0.3, depth=0.1, segments=16, axis="X"), moved to (w/2 - 0.05, -2*s, -0.1)
        with s = 2 * c / 4; K.array(wheel, 5, (0, s, 0))   (five wheels from y = -c to y = +c, protruding 0.05 m)
      - K.boolean(belt, wheel, op="UNION")
    """
    w, l, h = bp["size"]
    r = h / 2
    c = l / 2 - r

    # Stadium outline in (y, z): front arc (left) + rear arc (right)
    front_arc = []
    for i in range(13):
        t = i * math.pi / 12
        front_arc.append((-c - r * math.sin(t), r * math.cos(t)))

    rear_arc = []
    for i in range(13):
        t = i * math.pi / 12
        rear_arc.append((c + r * math.sin(t), -r * math.cos(t)))

    points = front_arc + rear_arc  # 26 points forming the closed stadium shape

    # Extrude the profile along X to form the track belt
    belt = K.profile("track_belt", points, depth=w - 0.05, axis="X")
    K.move(belt, x=-0.025)  # shift so outer face is at x = w/2 - 0.05

    # Road wheels on the outer (+X) face
    s = 2 * c / 4  # spacing between wheels
    wheel = K.cylinder("track_wheel", radius=0.3, depth=0.1, segments=16, axis="X")
    K.move(wheel, x=w / 2 - 0.05, y=-2 * s, z=-0.1)
    wheel = K.array(wheel, 5, (0, s, 0))  # 5 wheels from y=-c to y=+c

    # Union wheels into the belt
    K.boolean(belt, wheel, op="UNION")

    return belt
# FACTORY:END track_left


# FACTORY:BEGIN turret
def build_turret(bp: PartSpec) -> Object:
    """Small flat faceted turret: plan outline with a pointed wedge front and a narrower rear bustle, sides leaning in.

    Input:  bp["size"] = [1.7, 2.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y), front is -Y:
        (-0.5*hx, -hy), (0.5*hx, -hy), (hx, -hy + 0.6), (hx, hy - 0.4), (0.8*hx, hy - 0.4), (0.8*hx, hy),
        (-0.8*hx, hy), (-0.8*hx, hy - 0.4), (-hx, hy - 0.4), (-hx, -hy + 0.6)
        -> K.profile(name, points, depth=h, axis="Z")
      - K.taper(ob, axis="Z", factor=0.75)   (roof 0.75 of the base: faceted sloped sides)
      - K.bevel_edges(ob, 0.015, segments=1)
      - K.fit(ob, bp["size"]) at the end only if the bbox drifted outside 5 %
    """
    w, l, h = bp["size"]
    hx, hy = w / 2, l / 2

    # Plan outline points (x, y) in metres
    points = [
        (-0.5 * hx, -hy),
        (0.5 * hx, -hy),
        (hx, -hy + 0.6),
        (hx, hy - 0.4),
        (0.8 * hx, hy - 0.4),
        (0.8 * hx, hy),
        (-0.8 * hx, hy),
        (-0.8 * hx, hy - 0.4),
        (-hx, hy - 0.4),
        (-hx, -hy + 0.6),
    ]

    # Extrude the 2D profile along Z to get the base shape
    base = K.profile("turret_base", points, depth=h, axis="Z")

    # Taper the sides inward on Z (roof is 0.75 of the base width)
    K.taper(base, axis="Z", factor=0.75)

    # Bevel sharp edges for a faceted military look
    K.bevel_edges(base, 0.015, segments=1)

    # Fit to final size if bbox drifted outside 5%
    actual = K.dims(base)
    for i, (a, s) in enumerate(zip(actual, bp["size"])):
        if abs(a - s) / s > 0.05:
            K.fit(base, bp["size"])
            break

    return base
# FACTORY:END turret


# FACTORY:BEGIN gun_mantlet
def build_gun_mantlet(bp: PartSpec) -> Object:
    """Compact gun mantlet block with bevelled edges and a round barrel collar on its front (-Y) face.

    Input:  bp["size"] = [0.5, 0.3, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2); K.move(body, y=0.04)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.09, depth=0.1, segments=16, axis="Y"); K.move(collar, y=-l/2 + 0.05)
      - K.boolean(body, collar, op="UNION")   (collar front face at y = -l/2)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body: bevelled box, shifted so back face is at +l/2
    body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2)
    K.move(body, y=0.04)

    # Barrel collar: cylinder on the front (-Y) face
    collar = K.cylinder(name + "_collar", radius=0.09, depth=0.1, segments=16, axis="Y")
    K.move(collar, y=-l / 2 + 0.05)

    # Union collar into body
    K.boolean(body, collar, op="UNION")

    # Shade and return
    K.shade_auto(body)
    return body
# FACTORY:END gun_mantlet


# FACTORY:BEGIN gun_barrel
def build_gun_barrel(bp: PartSpec) -> Object:
    """Long thin gun barrel along Y, muzzle toward -Y: tube, fume extractor bulge, boxy muzzle brake, hollow bore.

    Input:  bp["size"] = [0.18, 3.8, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y"); K.move(tube, y=0.1)   (spans -hy+0.2 .. hy)
      - bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y"); K.move(bulge, y=hy - l / 3); UNION into tube
      - brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1); K.move(brake, y=-hy + 0.125); UNION into tube
      - brake ports: K.box(name, (w * 1.5, 0.05, 0.08)) at y=-hy + 0.08 and y=-hy + 0.17; DIFFERENCE from tube
      - bore: K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y"); DIFFERENCE from tube (open both ends)
    """
    w, l, h = bp["size"]
    hy = l / 2
    name = "gun_barrel"

    # Main tube (radius 0.06, slightly shorter than full length)
    tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y")
    K.move(tube, y=0.1)

    # Fume extractor bulge (one third from +Y end)
    bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y")
    K.move(bulge, y=hy - l / 3)
    tube = K.boolean(tube, bulge, op='UNION')

    # Muzzle brake (boxy, at the -Y / muzzle end)
    brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1)
    K.move(brake, y=-hy + 0.125)
    tube = K.boolean(tube, brake, op='UNION')

    # Bore (hollow center, goes through entire assembly)
    bore = K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y")
    tube = K.boolean(tube, bore, op='DIFFERENCE')

    # Lateral exhaust ports on the muzzle brake
    port1 = K.box(name, (w * 1.5, 0.05, 0.08))
    K.move(port1, y=-hy + 0.08)
    tube = K.boolean(tube, port1, op='DIFFERENCE')

    port2 = K.box(name, (w * 1.5, 0.05, 0.08))
    K.move(port2, y=-hy + 0.17)
    tube = K.boolean(tube, port2, op='DIFFERENCE')

    return tube
# FACTORY:END gun_barrel
