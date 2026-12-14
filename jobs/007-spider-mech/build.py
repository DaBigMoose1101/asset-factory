"""spider_mech - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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


# FACTORY:BEGIN chassis_frame
def build_chassis_frame(bp: PartSpec) -> Object:
    """Belly chassis under the armour shell: long frame block, wider at the top than the bottom, a flat skid plate underneath, four hip mount blocks on its side faces.

    Input:  bp["size"] = [1, 2.16, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.profile(name, points=[(-w / 2, h / 2), (w / 2, h / 2), (w / 2 - 0.12, -h / 2 + 0.08), (-w / 2 + 0.12, -h / 2 + 0.08)], depth=l, axis="Y")   (points are (x, z): a trapezoid, full width at the top)
      - K.bevel_edges(body, 0.02, segments=2)
      - skid = K.box(name, (w - 0.34, l - 0.3, 0.08), bevel=0.01); K.move(skid, z=-h / 2 + 0.04)   (bottom at -h/2)
      - hip mounts: for (sx, y) in ((1, -0.82), (1, 0.62), (-1, -0.82), (-1, 0.62)): m = K.box(name, (0.1, 0.32, 0.26), bevel=0.01); K.move(m, x=sx * (w / 2 - 0.05), y=y, z=h / 2 - 0.13)
      - side rails: for sx in (1, -1): rail = K.box(name, (0.03, l - 0.5, 0.05)); K.move(rail, x=sx * (w / 2 - 0.1), z=-0.02)
      - return K.join(name, [body, skid, mounts..., rails...])   (no booleans in this part)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body: trapezoidal profile, wider at top
    body = K.profile(name, points=[(-w / 2, h / 2), (w / 2, h / 2),
                                    (w / 2 - 0.12, -h / 2 + 0.08),
                                    (-w / 2 + 0.12, -h / 2 + 0.08)],
                     depth=l, axis="Y")
    K.bevel_edges(body, 0.02, segments=2)

    # Skid plate underneath
    skid = K.box(name, (w - 0.34, l - 0.3, 0.08))
    K.move(skid, z=-h / 2 + 0.04)

    # Four hip mount blocks on side faces
    mounts = []
    for sx, y in ((1, -0.82), (1, 0.62), (-1, -0.82), (-1, 0.62)):
        m = K.box(name, (0.1, 0.32, 0.26))
        K.move(m, x=sx * (w / 2 - 0.05), y=y, z=h / 2 - 0.13)
        mounts.append(m)

    # Side rails on both sides
    rails = []
    for sx in (1, -1):
        rail = K.box(name, (0.03, l - 0.5, 0.05))
        K.move(rail, x=sx * (w / 2 - 0.1), z=-0.02)
        rails.append(rail)

    return K.join(name, [body, skid] + mounts + rails)
# FACTORY:END chassis_frame


# FACTORY:BEGIN carapace
def build_carapace(bp: PartSpec) -> Object:
    """Upper armour shell over the crew cockpit (long enough for a seated human), one smooth curved form: a beetle-like carapace, low and narrow at the front (-Y), full and rounded through the middle, falling away to the rear, with a flat-ish belly; two raised armour bands wrap across it, a centre spine and a rounded hatch on top.

    Input:  bp["size"] = [1.3, 2.28, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl, hh = l / 2, h / 2
      - def sec(width: float, height: float) -> list: return K.outline_superellipse(width, height, n=2.6, segments=32, cy=-hh + height / 2, n_bottom=6)   (bottom of every section on z = -h/2)
      - shell = K.loft(name, [(-hl, sec(0.7, 0.25)), (-hl + 0.24, sec(1.0, 0.42)), (-hl + 0.66, sec(1.2, 0.55)), (0.0, sec(w - 0.04, h - 0.03)), (0.54, sec(w - 0.06, h - 0.04)), (hl - 0.18, sec(1.1, 0.42)), (hl, sec(0.9, 0.3))], axis="Y", smooth=3)
      - bands: for (y, bw, bh) in ((-hl + 0.66, 1.2, 0.55), (0.54, w - 0.06, h - 0.04)): o = K.outline_superellipse(bw + 0.03, bh + 0.03, n=2.6, segments=32, cy=-hh + (bh + 0.03) / 2, n_bottom=6); band = K.loft(name, [(y - 0.03, o), (y + 0.03, o)], axis="Y", smooth=1)
      - spine = K.box(name, (0.14, 1.08, 0.05), bevel=0.01); K.move(spine, y=0.12, z=hh - 0.025)   (top at +h/2)
      - hatch = K.profile(name, K.outline_rounded_rect(0.4, 0.35, 0.06), 0.04, axis="Z"); K.move(hatch, y=-0.36, z=hh - 0.06)
      - return K.join(name, [shell, band1, band2, spine, hatch])   (no booleans, no bevels: the loft is already smooth)
    """
    w, l, h = bp["size"]
    hl, hh = l / 2, h / 2
    name = bp["id"]

    # Cross-section helper: superellipse with flat belly (bottom at z = -hh)
    def sec(width: float, height: float) -> list:
        return K.outline_superellipse(width, height, n=2.6, segments=32,
                                      cy=-hh + height / 2, n_bottom=6)

    # Main shell: beetle-like carapace via loft along Y axis
    shell = K.loft(name, [
        (-hl, sec(0.7, 0.25)),
        (-hl + 0.24, sec(1.0, 0.42)),
        (-hl + 0.66, sec(1.2, 0.55)),
        (0.0, sec(w - 0.04, h - 0.03)),
        (0.54, sec(w - 0.06, h - 0.04)),
        (hl - 0.18, sec(1.1, 0.42)),
        (hl, sec(0.9, 0.3))
    ], axis="Y", smooth=3)

    # Two raised armour bands wrapping across the shell
    bands = []
    for y, bw, bh in ((-hl + 0.66, 1.2, 0.55), (0.54, w - 0.06, h - 0.04)):
        o = K.outline_superellipse(bw + 0.03, bh + 0.03, n=2.6, segments=32,
                                   cy=-hh + (bh + 0.03) / 2, n_bottom=6)
        band = K.loft(name, [(y - 0.03, o), (y + 0.03, o)], axis="Y", smooth=1)
        bands.append(band)
    band1, band2 = bands

    # Centre spine on top
    spine = K.box(name, (0.14, 1.08, 0.05), bevel=0.01)
    K.move(spine, y=0.12, z=hh - 0.025)

    # Rounded hatch on top
    hatch = K.profile(name, K.outline_rounded_rect(0.4, 0.35, 0.06), 0.04, axis="Z")
    K.move(hatch, y=-0.36, z=hh - 0.06)

    return K.join(name, [shell, band1, band2, spine, hatch])
# FACTORY:END carapace


# FACTORY:BEGIN sensor_face
def build_sensor_face(bp: PartSpec) -> Object:
    """Dark sensor face under the shell's nose: a block whose front (-Y) face leans back toward the top, three horizontal grille slats on the front, and a round sensor socket ring on the left of the front face.

    Input:  bp["size"] = [0.7, 0.3, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.profile(name, points=[(-l / 2 + 0.04, -h / 2), (-l / 2 + 0.1, h / 2), (l / 2, h / 2), (l / 2, -h / 2)], depth=w, axis="X")   (points are (y, z))
      - K.bevel_edges(block, 0.015, segments=2)
      - front face y at height z: yf(z) = -l / 2 + 0.04 + 0.06 * (z + h / 2) / h
      - slats: for z in (-0.13, -0.08, -0.03): s = K.box(name, (0.3, 0.04, 0.025)); K.move(s, x=-0.1, y=yf(z) - 0.01, z=z)
      - socket = K.tube(name, radius_outer=0.07, radius_inner=0.05, depth=0.06, segments=16, axis="Y"); K.move(socket, x=0.16, y=-l / 2 + 0.03, z=0.02)   (front at -l/2)
      - return K.join(name, [block, slats..., socket])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main block with front face leaning back toward the top
    block = K.profile(name + "_block", points=[(-l / 2 + 0.04, -h / 2), (-l / 2 + 0.1, h / 2), (l / 2, h / 2), (l / 2, -h / 2)], depth=w, axis="X")
    K.bevel_edges(block, 0.015, segments=2)

    # Helper: front face y position at height z
    def yf(z: float) -> float:
        return -l / 2 + 0.04 + 0.06 * (z + h / 2) / h

    # Three horizontal grille slats on the front face
    slats = []
    for z_pos in (-0.13, -0.08, -0.03):
        s = K.box(name + "_slat", (0.3, 0.04, 0.025))
        K.move(s, x=-0.1, y=yf(z_pos) - 0.01, z=z_pos)
        slats.append(s)

    # Round sensor socket ring on the left of the front face
    socket = K.tube(name + "_socket", radius_outer=0.07, radius_inner=0.05, depth=0.06, segments=16, axis="Y")
    K.move(socket, x=0.16, y=-l / 2 + 0.03, z=0.02)

    # Join all parts into a single object
    return K.join(name, [block] + slats + [socket])
# FACTORY:END sensor_face


# FACTORY:BEGIN sensor_eye
def build_sensor_eye(bp: PartSpec) -> Object:
    """Red optical lens sitting in the sensor socket: short cylinder along Y with a flattened dome on its front (-Y).

    Input:  bp["size"] = [0.1, 0.06, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = w / 2
      - barrel = K.cylinder(name, radius=r, depth=l * 0.6, segments=16, axis="Y"); K.move(barrel, y=l * 0.2)   (back at +l/2)
      - dome = K.sphere(name, radius=r * 0.8, segments=16, rings=8); K.scale(dome, y=0.5); K.move(dome, y=-l / 2 + r * 0.4)   (front at -l/2)
      - return K.join(name, [barrel, dome])
    """
    w, l, h = bp["size"]
    r = w / 2
    name = bp["id"]

    # Barrel: cylindrical body along Y, positioned at the back (+Y side)
    barrel = K.cylinder(f"{name}_barrel", radius=r, depth=l * 0.6, segments=16, axis="Y")
    K.move(barrel, y=l * 0.2)

    # Dome: flattened sphere on the front (-Y side)
    dome = K.sphere(f"{name}_dome", radius=r * 0.8, segments=16, rings=8)
    K.scale(dome, y=0.5)
    K.move(dome, y=-l / 2 + r * 0.4)

    # Join into single object and assign red sensor material
    result = K.join(name, [barrel, dome])
    K.assign(result, K.material("sensor_red", color=(0.8, 0.05, 0.05), metallic=0.3, roughness=0.2))
    return result
# FACTORY:END sensor_eye


# FACTORY:BEGIN rear_deck
def build_rear_deck(bp: PartSpec) -> Object:
    """Power-pack housing at the back of the body: bevelled box, a row of seven vertical cooling fins on its back (+Y) face, two short exhaust pipes on top.

    Input:  bp["size"] = [0.8, 0.35, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.04, h - 0.1), bevel=0.02); K.move(body, y=-0.02, z=-0.05)   (bottom at -h/2)
      - fins = K.box(name, (0.02, 0.04, h - 0.25)); K.array(fins, 7, (0.07, 0, 0)); K.move(fins, x=-0.21, y=l / 2 - 0.02, z=-0.05)   (back at +l/2)
      - exhausts: for x in (-0.2, 0.2): p = K.cylinder(name, radius=0.04, depth=0.12, segments=12, axis="Z"); K.move(p, x=x, y=0.05, z=h / 2 - 0.06)   (top at +h/2)
      - return K.join(name, [body, fins, pipes...])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body — bevelled box, bottom at -h/2
    body = K.box(name, (w, l - 0.04, h - 0.1), bevel=0.02)
    K.move(body, y=-0.02, z=-0.05)

    # Seven vertical cooling fins on the back (+Y) face
    fin_box = K.box(name, (0.02, 0.04, h - 0.25))
    fins = K.array(fin_box, 7, (0.07, 0, 0))
    K.move(fins, x=-0.21, y=l / 2 - 0.02, z=-0.05)

    # Two exhaust pipes on top
    pipes = []
    for x in (-0.2, 0.2):
        p = K.cylinder(name, radius=0.04, depth=0.12, segments=12, axis="Z")
        K.move(p, x=x, y=0.05, z=h / 2 - 0.06)
        pipes.append(p)

    return K.join(name, [body, fins] + pipes)
# FACTORY:END rear_deck


# FACTORY:BEGIN front_blade_left
def build_front_blade_left(bp: PartSpec) -> Object:
    """Long forward ram blade under the nose, a flat plate seen from the side with a curved outline: sharp point at the front (-Y), a swept curving top edge with a step, a thicker mounting block at the rear (+Y) end with three bolts on each side.

    Input:  bp["size"] = [0.1, 1.7, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl, hh = l / 2, h / 2
      - pts = K.outline_smooth([(-hl, -hh + 0.1, True), (-hl + 0.6, hh - 0.15), (-0.1, hh - 0.15), (0.05, hh), (hl, hh, True), (hl, -hh, True), (-0.2, -hh)], subdivisions=4)   ((y, z) points; True keeps the tip and rear corners sharp)
      - plate = K.profile(name, pts, w * 0.5, axis="X")
      - mount = K.box(name, (w - 0.02, 0.4, 0.3), bevel=0.01); K.move(mount, y=hl - 0.2, z=hh - 0.15)
      - bolts: for sx in (1, -1), for y in (hl - 0.32, hl - 0.2, hl - 0.08): b = K.cylinder(name, radius=0.02, depth=0.03, segments=8, axis="X"); K.move(b, x=sx * (w / 2 - 0.015), y=y, z=hh - 0.15)
      - return K.join(name, [plate, mount, bolts...])
    """
    name = "front_blade_left"
    w, l, h = bp["size"]
    hl, hh = l / 2, h / 2

    # Side profile (y, z) - curved ram blade shape
    pts = K.outline_smooth([
        (-hl, -hh + 0.1, True),
        (-hl + 0.6, hh - 0.15),
        (-0.1, hh - 0.15),
        (0.05, hh),
        (hl, hh, True),
        (hl, -hh, True),
        (-0.2, -hh)
    ], subdivisions=4)

    # Plate extruded along X axis
    plate = K.profile(name, pts, w * 0.5, axis="X")

    # Mounting block at rear (+Y) end
    mount = K.box(name, (w - 0.02, 0.4, 0.3), bevel=0.01)
    K.move(mount, y=hl - 0.2, z=hh - 0.15)

    # Bolts on each side of the mount
    bolts = []
    for sx in (1, -1):
        for y in (hl - 0.32, hl - 0.2, hl - 0.08):
            b = K.cylinder(name, radius=0.02, depth=0.03, segments=8, axis="X")
            K.move(b, x=sx * (w / 2 - 0.015), y=y, z=hh - 0.15)
            bolts.append(b)

    return K.join(name, [plate, mount] + bolts)
# FACTORY:END front_blade_left


# FACTORY:BEGIN turret_ring
def build_turret_ring(bp: PartSpec) -> Object:
    """Turret race on top of the shell: wide flat drum, a narrower raised collar on top, eight bolts around the top of the drum.

    Input:  bp["size"] = [0.7, 0.7, 0.24] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.cylinder(name, radius=w / 2, depth=h * 0.55, segments=24, axis="Z"); K.move(base, z=-h / 2 + h * 0.275)   (bottom at -h/2)
      - collar = K.cylinder(name, radius=w / 2 - 0.08, depth=h * 0.5, segments=24, axis="Z"); K.move(collar, z=h / 2 - h * 0.25)   (top at +h/2)
      - bolt = K.cylinder(name, radius=0.018, depth=0.03, segments=8, axis="Z"); bolts = K.ring_array(bolt, 8, radius=w / 2 - 0.04, axis="Z"); K.move(bolts, z=-h / 2 + h * 0.55 + 0.01)
      - return K.join(name, [base, collar, bolts])
    """
    w, l, h = bp["size"]
    name = "turret_ring"

    # Wide flat base drum — spans full x/y envelope
    base = K.cylinder(f"{name}_base", radius=w / 2, depth=h * 0.55, segments=24, axis="Z")
    K.move(base, z=-h / 2 + h * 0.275)

    # Narrower raised collar on top
    collar = K.cylinder(f"{name}_collar", radius=w / 2 - 0.08, depth=h * 0.5, segments=24, axis="Z")
    K.move(collar, z=h / 2 - h * 0.25)

    # Eight bolt heads around the top of the drum
    bolt = K.cylinder(f"{name}_bolt", radius=0.018, depth=0.03, segments=8, axis="Z")
    bolts = K.ring_array(bolt, 8, radius=w / 2 - 0.04, axis="Z")
    K.move(bolts, z=-h / 2 + h * 0.55 + 0.01)

    return K.join(name, [base, collar, bolts])
# FACTORY:END turret_ring


# FACTORY:BEGIN receiver
def build_receiver(bp: PartSpec) -> Object:
    """Cannon receiver / breech housing: long bevelled box, a stepped-down narrower nose at the front (-Y) where the barrel enters, trunnion bosses through both sides, a raised breech cover with a hinge bar on top, a recoil buffer block under the rear.

    Input:  bp["size"] = [0.5, 1.2, 0.54] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.08, l - 0.25, h - 0.12), bevel=0.02); K.move(body, y=0.125, z=-0.02)
      - nose = K.box(name, (w - 0.16, 0.25, h - 0.24), bevel=0.015); K.move(nose, y=-l / 2 + 0.125)   (front at -l/2)
      - trunnion = K.cylinder(name, radius=0.09, depth=w, segments=16, axis="X"); K.move(trunnion, y=-0.2)   (full width; the gun pivot)
      - cover = K.box(name, (w - 0.16, 0.6, 0.08), bevel=0.01); K.move(cover, y=0.2, z=h / 2 - 0.04)   (top at +h/2)
      - hinge = K.cylinder(name, radius=0.025, depth=w - 0.14, segments=10, axis="X"); K.move(hinge, y=0.52, z=h / 2 - 0.05)
      - buffer = K.box(name, (w - 0.2, 0.4, 0.08)); K.move(buffer, y=l / 2 - 0.3, z=-h / 2 + 0.04)   (bottom at -h/2)
      - return K.join(name, [body, nose, trunnion, cover, hinge, buffer])
    """
    w, l, h = bp["size"]
    name = "receiver"

    # Main body: long bevelled box, shifted to leave room for nose and buffer
    body = K.box(f"{name}_body", (w - 0.08, l - 0.25, h - 0.12), bevel=0.02)
    K.move(body, y=0.125, z=-0.02)

    # Nose: stepped-down narrower box at front (-Y) where barrel enters
    nose = K.box(f"{name}_nose", (w - 0.16, 0.25, h - 0.24), bevel=0.015)
    K.move(nose, y=-l / 2 + 0.125)

    # Trunnion boss: cylinder through both sides for gun pivot
    trunnion = K.cylinder(f"{name}_trunnion", radius=0.09, depth=w, segments=16, axis="X")
    K.move(trunnion, y=-0.2)

    # Breech cover: raised box on top of body
    cover = K.box(f"{name}_cover", (w - 0.16, 0.6, 0.08), bevel=0.01)
    K.move(cover, y=0.2, z=h / 2 - 0.04)

    # Hinge bar: thin cylinder on top of cover
    hinge = K.cylinder(f"{name}_hinge", radius=0.025, depth=w - 0.14, segments=10, axis="X")
    K.move(hinge, y=0.52, z=h / 2 - 0.05)

    # Recoil buffer block under the rear
    buffer = K.box(f"{name}_buffer", (w - 0.2, 0.4, 0.08))
    K.move(buffer, y=l / 2 - 0.3, z=-h / 2 + 0.04)

    return K.join(name, [body, nose, trunnion, cover, hinge, buffer])
# FACTORY:END receiver


# FACTORY:BEGIN ammo_box
def build_ammo_box(bp: PartSpec) -> Object:
    """Box magazine on the right side of the receiver: tall bevelled box, four horizontal stiffening ribs on its outer (-X) face, a feed chute on its inner (+X) face, a carry handle on top, a latch block on the front (-Y).

    Input:  bp["size"] = [0.3, 0.8, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.08, l - 0.04, h - 0.04), bevel=0.015); K.move(body, z=-0.02)   (bottom at -h/2)
      - ribs: for z in (-0.2, -0.07, 0.06, 0.19): r = K.box(name, (0.04, l - 0.12, 0.03)); K.move(r, x=-w / 2 + 0.02, z=z)   (outer face at -w/2)
      - chute = K.box(name, (0.04, 0.3, 0.2)); K.move(chute, x=w / 2 - 0.02, y=-0.1, z=0.1)   (inner face at +w/2)
      - handle: posts for y in (-0.135, 0.135): K.box(name, (0.04, 0.03, 0.04)) moved to (0, y, h / 2 - 0.04); bar = K.box(name, (0.04, 0.3, 0.03)); K.move(bar, z=h / 2 - 0.015)   (top at +h/2)
      - latch = K.box(name, (0.1, 0.04, 0.12)); K.move(latch, y=-l / 2 + 0.02, z=0.1)   (front at -l/2)
      - return K.join(name, [body, ribs..., chute, posts..., bar, latch])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body: tall bevelled box
    body = K.box(name + "_body", (w - 0.08, l - 0.04, h - 0.04), bevel=0.015)
    K.move(body, z=-0.02)

    # Four horizontal stiffening ribs on outer (-X) face
    ribs = []
    for z_pos in (-0.2, -0.07, 0.06, 0.19):
        r = K.box(name + "_rib", (0.04, l - 0.12, 0.03))
        K.move(r, x=-w / 2 + 0.02, z=z_pos)
        ribs.append(r)

    # Feed chute on inner (+X) face
    chute = K.box(name + "_chute", (0.04, 0.3, 0.2))
    K.move(chute, x=w / 2 - 0.02, y=-0.1, z=0.1)

    # Carry handle on top
    posts = []
    for y_pos in (-0.135, 0.135):
        p = K.box(name + "_post", (0.04, 0.03, 0.04))
        K.move(p, x=0.0, y=y_pos, z=h / 2 - 0.04)
        posts.append(p)
    bar = K.box(name + "_bar", (0.04, 0.3, 0.03))
    K.move(bar, x=0.0, z=h / 2 - 0.015)

    # Latch block on front (-Y)
    latch = K.box(name + "_latch", (0.1, 0.04, 0.12))
    K.move(latch, y=-l / 2 + 0.02, z=0.1)

    # Join everything into one object
    return K.join(name, [body] + ribs + [chute] + posts + [bar, latch])
# FACTORY:END ammo_box


# FACTORY:BEGIN gun_barrel
def build_gun_barrel(bp: PartSpec) -> Object:
    """Long cannon barrel along Y, muzzle toward -Y: thick breech sleeve at the rear (+Y), a short taper, a long thinner tube, a mid-barrel collar, a muzzle brake with two flanges at the front.

    Input:  bp["size"] = [0.2, 2.8, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl = l / 2
      - sleeve = K.cylinder(name, radius=0.085, depth=0.8, segments=20, axis="Y"); K.move(sleeve, y=hl - 0.4)   (rear at +l/2)
      - taper = K.cone(name, radius_bottom=0.065, radius_top=0.085, depth=0.12, segments=20, axis="Y"); K.move(taper, y=hl - 0.86)   (thin end toward -Y)
      - tube = K.cylinder(name, radius=0.065, depth=l - 1.0, segments=20, axis="Y"); K.move(tube, y=-0.3)   (runs from -l/2 + 0.2 to l/2 - 0.8)
      - collar = K.cylinder(name, radius=0.08, depth=0.08, segments=20, axis="Y"); K.move(collar, y=-0.4)
      - brake = K.cylinder(name, radius=0.09, depth=0.3, segments=20, axis="Y"); K.move(brake, y=-hl + 0.15)   (front at -l/2)
      - flanges: for y in (-hl + 0.015, -hl + 0.2): f = K.cylinder(name, radius=w / 2, depth=0.03, segments=20, axis="Y"); K.move(f, y=y)
      - return K.join(name, [sleeve, taper, tube, collar, brake, flanges...])   (overlapping closed shells, no booleans)
    """
    w, l, h = bp["size"]
    name = bp["id"]
    hl = l / 2

    # Breech sleeve at rear (+Y end)
    sleeve = K.cylinder(name + "_sleeve", radius=0.085, depth=0.8, segments=20, axis="Y")
    K.move(sleeve, y=hl - 0.4)

    # Taper from sleeve radius down to tube radius
    taper = K.cone(name + "_taper", radius_bottom=0.065, radius_top=0.085, depth=0.12, segments=20, axis="Y")
    K.move(taper, y=hl - 0.86)

    # Main tube body
    tube = K.cylinder(name + "_tube", radius=0.065, depth=l - 1.0, segments=20, axis="Y")
    K.move(tube, y=-0.3)

    # Mid-barrel collar
    collar = K.cylinder(name + "_collar", radius=0.08, depth=0.08, segments=20, axis="Y")
    K.move(collar, y=-0.4)

    # Muzzle brake at front (-Y end)
    brake = K.cylinder(name + "_brake", radius=0.09, depth=0.3, segments=20, axis="Y")
    K.move(brake, y=-hl + 0.15)

    # Two flanges on the muzzle brake
    flanges = []
    for y_pos in (-hl + 0.015, -hl + 0.2):
        f = K.cylinder(name + "_flange", radius=w / 2, depth=0.03, segments=20, axis="Y")
        K.move(f, y=y_pos)
        flanges.append(f)

    return K.join(name, [sleeve, taper, tube, collar, brake] + flanges)
# FACTORY:END gun_barrel


# FACTORY:BEGIN coax_gun
def build_coax_gun(bp: PartSpec) -> Object:
    """Coaxial machine gun on the left of the cannon: square receiver block at the rear (+Y), a cooling jacket, a thin barrel forward, a small flash hider at the muzzle (-Y).

    Input:  bp["size"] = [0.1, 1.5, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, 0.35, h), bevel=0.008); K.move(block, y=l / 2 - 0.175)   (rear at +l/2)
      - jacket = K.cylinder(name, radius=0.035, depth=0.5, segments=12, axis="Y"); K.move(jacket, y=l / 2 - 0.6)
      - barrel = K.cylinder(name, radius=0.018, depth=l - 0.4, segments=10, axis="Y"); K.move(barrel, y=-0.2)   (from -l/2 to l/2 - 0.4)
      - hider = K.cylinder(name, radius=0.025, depth=0.08, segments=10, axis="Y"); K.move(hider, y=-l / 2 + 0.04)   (front at -l/2)
      - return K.join(name, [block, jacket, barrel, hider])
    """
    w, l, h = bp["size"]
    name = bp.get("name", "coax_gun")

    # Receiver block at rear (+Y end)
    block = K.box(name, (w, 0.35, h), bevel=0.008)
    K.move(block, y=l / 2 - 0.175)

    # Cooling jacket (mid-section cylinder)
    jacket = K.cylinder(name, radius=0.035, depth=0.5, segments=12, axis="Y")
    K.move(jacket, y=l / 2 - 0.6)

    # Thin barrel extending forward
    barrel = K.cylinder(name, radius=0.018, depth=l - 0.4, segments=10, axis="Y")
    K.move(barrel, y=-0.2)

    # Flash hider at muzzle (-Y end)
    hider = K.cylinder(name, radius=0.025, depth=0.08, segments=10, axis="Y")
    K.move(hider, y=-l / 2 + 0.04)

    return K.join(name, [block, jacket, barrel, hider])
# FACTORY:END coax_gun


# FACTORY:BEGIN gun_sight
def build_gun_sight(bp: PartSpec) -> Object:
    """Gunner's sight head on top of the receiver: armoured box with a chamfered top front (-Y) edge, a visor hood over the front, thin protective wings on both sides.

    Input:  bp["size"] = [0.14, 0.3, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - head = K.profile(name, points=[(-l / 2, -h / 2), (-l / 2, h / 2 - 0.06), (-l / 2 + 0.08, h / 2 - 0.02), (l / 2, h / 2 - 0.02), (l / 2, -h / 2)], depth=w - 0.02, axis="X")   (points are (y, z))
      - K.bevel_edges(head, 0.008, segments=1)
      - hood = K.box(name, (w - 0.02, 0.12, 0.02)); K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)   (top at +h/2)
      - wings: for sx in (1, -1): wg = K.box(name, (0.01, l * 0.5, h * 0.6)); K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)
      - return K.join(name, [head, hood, wings...])
    """
    w, l, h = bp["size"]

    # Main head profile — side silhouette extruded along X
    head = K.profile(
        "gun_sight_head",
        points=[
            (-l / 2, -h / 2),
            (-l / 2, h / 2 - 0.06),
            (-l / 2 + 0.08, h / 2 - 0.02),
            (l / 2, h / 2 - 0.02),
            (l / 2, -h / 2),
        ],
        depth=w - 0.02,
        axis="X",
    )
    K.bevel_edges(head, 0.008, segments=1)

    # Visor hood at the front-top edge
    hood = K.box("gun_sight_hood", (w - 0.02, 0.12, 0.02))
    K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)

    # Thin protective wings on both sides
    wings: list[Object] = []
    for sx in (1, -1):
        wg = K.box(f"gun_sight_wing_{sx}", (0.01, l * 0.5, h * 0.6))
        K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)
        wings.append(wg)

    return K.join("gun_sight", [head, hood] + wings)
# FACTORY:END gun_sight


# FACTORY:BEGIN hip_joint_front_left
def build_hip_joint_front_left(bp: PartSpec) -> Object:
    """Hip joint of the front (-Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt ring on the +X cap.

    Input:  bp["size"] = [0.36, 0.34, 0.34] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - turntable = K.cylinder(name, radius=l / 2, depth=0.1, segments=20, axis="Z"); K.move(turntable, z=-h / 2 + 0.05)   (bottom at -h/2)
      - drum = K.cylinder(name, radius=0.13, depth=w - 0.04, segments=20, axis="X"); K.move(drum, z=0.04)   (top at +h/2)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=0.09, depth=0.02, segments=16, axis="X"); K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01, z=0.04)
      - return K.join(name, [turntable, drum, caps..., bolts])
    """
    w, l, h = bp["size"]

    # Yaw turntable base (flat cylinder on Z)
    turntable = K.cylinder("hip_tt", radius=l / 2, depth=0.1, segments=20, axis="Z")
    K.move(turntable, z=-h / 2 + 0.05)

    # Hinge drum (cylinder along X)
    drum = K.cylinder("hip_drum", radius=0.13, depth=w - 0.04, segments=20, axis="X")
    K.move(drum, z=0.04)

    # End caps on both sides of the drum
    caps = []
    for i, sx in enumerate((1, -1)):
        c = K.cylinder(f"hip_cap_{i}", radius=0.09, depth=0.02, segments=16, axis="X")
        K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
        caps.append(c)

    # Bolt ring on the +X cap face
    bolt = K.cylinder("hip_bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2 - 0.01, z=0.04)

    return K.join("hip_joint_front_left", [turntable, drum] + caps + [bolts])
# FACTORY:END hip_joint_front_left


# FACTORY:BEGIN upper_leg_front_left
def build_upper_leg_front_left(bp: PartSpec) -> Object:
    """Upper leg (femur) of the front (-Y) leg, built upright along Z; the blueprint tilts it so +Z rises outward to the knee. One smooth bone-like armoured form: rounded-square sections, swelling just above the hip end and tapering to the knee (+Z); a raised ridge follows the +Y face (the top once placed); a hydraulic cylinder and rod run along the -Y face.

    Input:  bp["size"] = [0.22, 0.26, 1.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2
      - stations (z, width, depth): st = [(-hh, 0.7 * w, 0.7 * l), (-hh + 0.2, w, l - 0.04), (-0.2, 0.95 * w, l - 0.04), (hh - 0.3, 0.75 * w, 0.8 * l), (hh, 0.6 * w, 0.65 * l)]
      - body = K.loft(name, [(z, K.outline_superellipse(sw, sd, n=3, segments=20)) for z, sw, sd in st], axis="Z", smooth=3)   (outline points are (x, y))
      - ridge = K.loft(name, [(z, K.outline_ellipse(0.04, 0.04, 8, cy=sd / 2 - 0.005)) for z, sw, sd in st], axis="Z", smooth=3)   (follows the +Y surface)
      - yr = -0.65 * l / 2 - 0.01; cyl = K.cylinder(name, radius=0.03, depth=0.4, segments=12, axis="Z"); K.move(cyl, y=yr, z=-hh + 0.4); rod = K.cylinder(name, radius=0.016, depth=h - 0.7, segments=10, axis="Z"); K.move(rod, y=yr, z=0.15)
      - return K.join(name, [body, ridge, cyl, rod])   (no booleans, no bevels)
    """
    w, l, h = bp["size"]
    hh = h / 2
    name = bp["id"]

    # Stations: (z, width_x, depth_y) — rounded-square cross-sections
    st = [
        (-hh, 0.7 * w, 0.7 * l),
        (-hh + 0.2, w, l - 0.04),
        (-0.2, 0.95 * w, l - 0.04),
        (hh - 0.3, 0.75 * w, 0.8 * l),
        (hh, 0.6 * w, 0.65 * l),
    ]

    # Main body: loft through superellipse sections
    body_sections = [(z, K.outline_superellipse(sw, sd, n=3, segments=20))
                     for z, sw, sd in st]
    body = K.loft(name, body_sections, axis="Z", smooth=3)

    # Raised ridge on the +Y face
    ridge_sections = [(z, K.outline_ellipse(0.04, 0.04, 8, cy=sd / 2 - 0.005))
                      for z, sw, sd in st]
    ridge = K.loft(name, ridge_sections, axis="Z", smooth=3)

    # Hydraulic cylinder and rod on the -Y face
    yr = -0.65 * l / 2 - 0.01
    cyl = K.cylinder(name, radius=0.03, depth=0.4, segments=12, axis="Z")
    K.move(cyl, y=yr, z=-hh + 0.4)
    rod = K.cylinder(name, radius=0.016, depth=h - 0.7, segments=10, axis="Z")
    K.move(rod, y=yr, z=0.15)

    return K.join(name, [body, ridge, cyl, rod])
# FACTORY:END upper_leg_front_left


# FACTORY:BEGIN knee_joint_front_left
def build_knee_joint_front_left(bp: PartSpec) -> Object:
    """Knee hinge of the front (-Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.

    Input:  bp["size"] = [0.36, 0.28, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.06, segments=20, axis="X")   (y extent = l)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=r - 0.03, depth=0.03, segments=20, axis="X"); K.move(c, x=sx * (w / 2 - 0.015))   (x extent = w)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01)
      - knuckle = K.box(name, (w - 0.1, l * 0.7, 0.05), bevel=0.01); K.move(knuckle, z=h / 2 - 0.025)   (top at +h/2; the drum alone is only l tall)
      - skid = K.box(name, (w - 0.16, l * 0.5, 0.03)); K.move(skid, z=-h / 2 + 0.015)   (bottom at -h/2)
      - return K.join(name, [drum, caps..., bolts, knuckle, skid])
    """
    w, l, h = bp["size"]
    r = l / 2.0

    # Main drum body - cylinder along X
    drum = K.cylinder("drum", radius=r, depth=w - 0.06, segments=14, axis="X")

    # Raised end caps on both ends
    caps = []
    for sx in (1, -1):
        c = K.cylinder("cap", radius=r - 0.03, depth=0.03, segments=14, axis="X")
        K.move(c, x=sx * (w / 2.0 - 0.015))
        caps.append(c)

    # Bolt ring on the +X cap
    bolt = K.cylinder("bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2.0 - 0.01)

    # Knuckle plate across the top
    knuckle = K.box("knuckle", (w - 0.1, l * 0.7, 0.05), bevel=0.01)
    K.move(knuckle, z=h / 2.0 - 0.025)

    # Skid plate on the bottom
    skid = K.box("skid", (w - 0.16, l * 0.5, 0.03))
    K.move(skid, z=-h / 2.0 + 0.015)

    # Join everything into one object
    return K.join("knee_joint_front_left", [drum] + caps + [bolts, knuckle, skid])
# FACTORY:END knee_joint_front_left


# FACTORY:BEGIN lower_leg_front_left
def build_lower_leg_front_left(bp: PartSpec) -> Object:
    """Lower leg (tibia) of the front (-Y) leg, built upright along Z; the blueprint tilts it so +Z rises inward to the knee and -Z reaches down to the foot. One long smooth blade-like armoured form: thin at the ankle (-Z), swelling to its widest 0.6 m below the knee end, narrowing again at the knee; a raised ridge follows the +Y face (the outer top once placed), a rod along the -Y side, an ankle collar.

    Input:  bp["size"] = [0.2, 0.24, 2.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2
      - stations (z, width, depth): st = [(-hh, 0.35 * w, 0.4 * l), (-hh + 0.4, 0.5 * w, 0.6 * l), (-0.1, 0.8 * w, 0.85 * l), (hh - 0.6, w, l), (hh - 0.2, 0.85 * w, 0.85 * l), (hh, 0.6 * w, 0.6 * l)]
      - body = K.loft(name, [(z, K.outline_superellipse(sw, sd, n=3, segments=20)) for z, sw, sd in st], axis="Z", smooth=3)   (outline points are (x, y))
      - ridge = K.loft(name, [(z, K.outline_ellipse(0.035, 0.035, 8, cy=sd / 2 - 0.015)) for z, sw, sd in st[1:]], axis="Z", smooth=3)   (follows the +Y surface, stays inside +l/2)
      - rod = K.cylinder(name, radius=0.018, depth=h - 0.8, segments=10, axis="Z"); K.move(rod, y=-0.3 * l, z=0.1)
      - collar = K.cylinder(name, radius=0.05, depth=0.1, segments=16, axis="Z"); K.move(collar, z=-hh + 0.05)   (bottom at -h/2)
      - return K.join(name, [body, ridge, rod, collar])   (no booleans, no bevels)
    """
    w, l, h = bp["size"]
    hh = h / 2
    name = "lower_leg_front_left"

    # Stations: (z, width, depth)
    st = [
        (-hh, 0.35 * w, 0.4 * l),
        (-hh + 0.4, 0.5 * w, 0.6 * l),
        (-0.1, 0.8 * w, 0.85 * l),
        (hh - 0.6, w, l),
        (hh - 0.2, 0.85 * w, 0.85 * l),
        (hh, 0.6 * w, 0.6 * l),
    ]

    # Body: lofted superellipse cross-sections along Z
    body_sections = [
        (z, K.outline_superellipse(sw, sd, n=3, segments=20))
        for z, sw, sd in st
    ]
    body = K.loft(name, body_sections, axis="Z", smooth=3)

    # Ridge: lofted small ellipse following the +Y surface
    ridge_sections = [
        (z, K.outline_ellipse(0.035, 0.035, 8, cy=sd / 2 - 0.015))
        for z, sw, sd in st[1:]
    ]
    ridge = K.loft(name, ridge_sections, axis="Z", smooth=3)

    # Rod: cylinder along the -Y side
    rod = K.cylinder(name, radius=0.018, depth=h - 0.8, segments=10, axis="Z")
    K.move(rod, y=-0.3 * l, z=0.1)

    # Collar: ankle ring at the bottom
    collar = K.cylinder(name, radius=0.05, depth=0.1, segments=16, axis="Z")
    K.move(collar, z=-hh + 0.05)

    return K.join(name, [body, ridge, rod, collar])
# FACTORY:END lower_leg_front_left


# FACTORY:BEGIN foot_front_left
def build_foot_front_left(bp: PartSpec) -> Object:
    """Foot of the front (-Y) leg: a turned, domed ground pad (round in plan, rounded rim, low dome on top), an ankle hinge drum along X held by two cheek plates, a curved hooked claw at the front (-Y, which points outward once placed) and two small spurs at the back.

    Input:  bp["size"] = [0.38, 0.46, 0.38] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 850 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2; r = w / 2
      - pad = K.revolve(name, [(0, -hh), (r - 0.02, -hh), (r, -hh + 0.03), (r, -hh + 0.07), (r - 0.05, -hh + 0.12), (0.08, -hh + 0.15), (0, -hh + 0.15)], segments=24, axis="Z")   ((radius, z) profile; bottom on -h/2 = ground)
      - ankle = K.cylinder(name, radius=0.09, depth=0.3, segments=16, axis="X"); K.move(ankle, z=hh - 0.09)   (top at +h/2)
      - cheeks: for sx in (1, -1): c = K.box(name, (0.04, 0.2, 0.24), bevel=0.008); K.move(c, x=sx * (r - 0.02), z=hh - 0.17)
      - claw = K.profile(name, K.outline_smooth([(-l / 2, -hh, True), (-l / 2 + 0.06, -hh + 0.18), (-0.08, -hh + 0.2, True), (-0.08, -hh + 0.06, True)], 4), 0.08, axis="X")   ((y, z) points: hooked tip on the ground at -l/2)
      - spurs: for sx in (1, -1): s = K.box(name, (0.05, 0.1, 0.06), bevel=0.01); K.move(s, x=sx * 0.1, y=l / 2 - 0.05, z=-hh + 0.05)   (back at +l/2)
      - return K.join(name, [pad, ankle, cheeks..., claw, spurs...])
    """
    w, l, h = bp["size"]
    hh = h / 2
    r = w / 2
    name = bp["id"]

    # Ground pad - domed, turned shape (revolved around Z)
    pad = K.revolve(name + "_pad", [
        (0, -hh),
        (r - 0.02, -hh),
        (r, -hh + 0.03),
        (r, -hh + 0.07),
        (r - 0.05, -hh + 0.12),
        (0.08, -hh + 0.15),
        (0, -hh + 0.15),
    ], segments=24, axis="Z")

    # Ankle hinge drum - cylinder along X, positioned so top reaches +h/2
    ankle = K.cylinder(name + "_ankle", radius=0.09, depth=0.3, segments=16, axis="X")
    K.move(ankle, z=hh - 0.09)

    # Cheek plates - two boxes flanking the ankle
    cheeks = []
    for sx in (1, -1):
        c = K.box(name + "_cheek", (0.04, 0.2, 0.24), bevel=0.008)
        K.move(c, x=sx * (r - 0.02), z=hh - 0.17)
        cheeks.append(c)

    # Hooked claw at front (-Y)
    claw_profile = K.outline_smooth([
        (-l / 2, -hh, True),
        (-l / 2 + 0.06, -hh + 0.18),
        (-0.08, -hh + 0.2, True),
        (-0.08, -hh + 0.06, True),
    ], 4)
    claw = K.profile(name + "_claw", claw_profile, 0.08, axis="X")

    # Spurs at back (+Y)
    spurs = []
    for sx in (1, -1):
        s = K.box(name + "_spur", (0.05, 0.1, 0.06), bevel=0.01)
        K.move(s, x=sx * 0.1, y=l / 2 - 0.05, z=-hh + 0.05)
        spurs.append(s)

    # Join all parts into one object
    all_parts = [pad, ankle] + cheeks + [claw] + spurs
    return K.join(name, all_parts)
# FACTORY:END foot_front_left


# FACTORY:BEGIN hip_joint_rear_left
def build_hip_joint_rear_left(bp: PartSpec) -> Object:
    """Hip joint of the rear (+Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt ring on the +X cap.

    Input:  bp["size"] = [0.36, 0.34, 0.34] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - turntable = K.cylinder(name, radius=l / 2, depth=0.1, segments=20, axis="Z"); K.move(turntable, z=-h / 2 + 0.05)   (bottom at -h/2)
      - drum = K.cylinder(name, radius=0.13, depth=w - 0.04, segments=20, axis="X"); K.move(drum, z=0.04)   (top at +h/2)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=0.09, depth=0.02, segments=16, axis="X"); K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01, z=0.04)
      - return K.join(name, [turntable, drum, caps..., bolts])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Yaw turntable base (flat cylinder on Z)
    turntable = K.cylinder("hip_tt", radius=l / 2, depth=0.1, segments=20, axis="Z")
    K.move(turntable, z=-h / 2 + 0.05)

    # Hinge drum (cylinder along X)
    drum = K.cylinder("hip_drum", radius=0.13, depth=w - 0.04, segments=20, axis="X")
    K.move(drum, z=0.04)

    # End caps on both sides of the drum
    caps = []
    for i, sx in enumerate((1, -1)):
        c = K.cylinder(f"hip_cap_{i}", radius=0.09, depth=0.02, segments=16, axis="X")
        K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
        caps.append(c)

    # Bolt ring on the +X cap face
    bolt = K.cylinder("hip_bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2 - 0.01, z=0.04)

    return K.join("hip_joint_rear_left", [turntable, drum] + caps + [bolts])
# FACTORY:END hip_joint_rear_left


# FACTORY:BEGIN upper_leg_rear_left
def build_upper_leg_rear_left(bp: PartSpec) -> Object:
    """Upper leg (femur) of the rear (+Y) leg, built upright along Z; the blueprint tilts it so +Z rises outward to the knee. One smooth bone-like armoured form: rounded-square sections, swelling just above the hip end and tapering to the knee (+Z); a raised ridge follows the +Y face (the top once placed); a hydraulic cylinder and rod run along the -Y face.

    Input:  bp["size"] = [0.22, 0.26, 1.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2
      - stations (z, width, depth): st = [(-hh, 0.7 * w, 0.7 * l), (-hh + 0.2, w, l - 0.04), (-0.2, 0.95 * w, l - 0.04), (hh - 0.3, 0.75 * w, 0.8 * l), (hh, 0.6 * w, 0.65 * l)]
      - body = K.loft(name, [(z, K.outline_superellipse(sw, sd, n=3, segments=20)) for z, sw, sd in st], axis="Z", smooth=3)   (outline points are (x, y))
      - ridge = K.loft(name, [(z, K.outline_ellipse(0.04, 0.04, 8, cy=sd / 2 - 0.005)) for z, sw, sd in st], axis="Z", smooth=3)   (follows the +Y surface)
      - yr = -0.65 * l / 2 - 0.01; cyl = K.cylinder(name, radius=0.03, depth=0.4, segments=12, axis="Z"); K.move(cyl, y=yr, z=-hh + 0.4); rod = K.cylinder(name, radius=0.016, depth=h - 0.7, segments=10, axis="Z"); K.move(rod, y=yr, z=0.15)
      - return K.join(name, [body, ridge, cyl, rod])   (no booleans, no bevels)
    """
    w, l, h = bp["size"]
    hh = h / 2
    name = bp["id"]

    # Stations: (z, width_x, depth_y) — rounded-square cross-sections
    st = [
        (-hh, 0.7 * w, 0.7 * l),
        (-hh + 0.2, w, l - 0.04),
        (-0.2, 0.95 * w, l - 0.04),
        (hh - 0.3, 0.75 * w, 0.8 * l),
        (hh, 0.6 * w, 0.65 * l),
    ]

    # Main body: loft through superellipse sections
    body_sections = [(z, K.outline_superellipse(sw, sd, n=3, segments=20))
                     for z, sw, sd in st]
    body = K.loft(name, body_sections, axis="Z", smooth=3)

    # Raised ridge on the +Y face
    ridge_sections = [(z, K.outline_ellipse(0.04, 0.04, 8, cy=sd / 2 - 0.005))
                      for z, sw, sd in st]
    ridge = K.loft(name, ridge_sections, axis="Z", smooth=3)

    # Hydraulic cylinder and rod on the -Y face
    yr = -0.65 * l / 2 - 0.01
    cyl = K.cylinder(name, radius=0.03, depth=0.4, segments=12, axis="Z")
    K.move(cyl, y=yr, z=-hh + 0.4)
    rod = K.cylinder(name, radius=0.016, depth=h - 0.7, segments=10, axis="Z")
    K.move(rod, y=yr, z=0.15)

    return K.join(name, [body, ridge, cyl, rod])
# FACTORY:END upper_leg_rear_left


# FACTORY:BEGIN knee_joint_rear_left
def build_knee_joint_rear_left(bp: PartSpec) -> Object:
    """Knee hinge of the rear (+Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.

    Input:  bp["size"] = [0.36, 0.28, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.06, segments=20, axis="X")   (y extent = l)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=r - 0.03, depth=0.03, segments=20, axis="X"); K.move(c, x=sx * (w / 2 - 0.015))   (x extent = w)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01)
      - knuckle = K.box(name, (w - 0.1, l * 0.7, 0.05), bevel=0.01); K.move(knuckle, z=h / 2 - 0.025)   (top at +h/2; the drum alone is only l tall)
      - skid = K.box(name, (w - 0.16, l * 0.5, 0.03)); K.move(skid, z=-h / 2 + 0.015)   (bottom at -h/2)
      - return K.join(name, [drum, caps..., bolts, knuckle, skid])
    """
    w, l, h = bp["size"]
    r = l / 2.0
    name = bp["id"]

    # Main drum body - cylinder along X
    drum = K.cylinder("drum", radius=r, depth=w - 0.06, segments=14, axis="X")

    # Raised end caps on both ends
    caps = []
    for sx in (1, -1):
        c = K.cylinder("cap", radius=r - 0.03, depth=0.03, segments=14, axis="X")
        K.move(c, x=sx * (w / 2.0 - 0.015))
        caps.append(c)

    # Bolt ring on the +X cap face
    bolt = K.cylinder("bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2.0 - 0.01)

    # Knuckle plate across the top
    knuckle = K.box("knuckle", (w - 0.1, l * 0.7, 0.05), bevel=0.01)
    K.move(knuckle, z=h / 2.0 - 0.025)

    # Skid plate on the bottom
    skid = K.box("skid", (w - 0.16, l * 0.5, 0.03))
    K.move(skid, z=-h / 2.0 + 0.015)

    # Join everything into one object
    return K.join("knee_joint_rear_left", [drum] + caps + [bolts, knuckle, skid])
# FACTORY:END knee_joint_rear_left


# FACTORY:BEGIN lower_leg_rear_left
def build_lower_leg_rear_left(bp: PartSpec) -> Object:
    """Lower leg (tibia) of the rear (+Y) leg, built upright along Z; the blueprint tilts it so +Z rises inward to the knee and -Z reaches down to the foot. One long smooth blade-like armoured form: thin at the ankle (-Z), swelling to its widest 0.6 m below the knee end, narrowing again at the knee; a raised ridge follows the +Y face (the outer top once placed), a rod along the -Y side, an ankle collar.

    Input:  bp["size"] = [0.2, 0.24, 2.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2
      - stations (z, width, depth): st = [(-hh, 0.35 * w, 0.4 * l), (-hh + 0.4, 0.5 * w, 0.6 * l), (-0.1, 0.8 * w, 0.85 * l), (hh - 0.6, w, l), (hh - 0.2, 0.85 * w, 0.85 * l), (hh, 0.6 * w, 0.6 * l)]
      - body = K.loft(name, [(z, K.outline_superellipse(sw, sd, n=3, segments=20)) for z, sw, sd in st], axis="Z", smooth=3)   (outline points are (x, y))
      - ridge = K.loft(name, [(z, K.outline_ellipse(0.035, 0.035, 8, cy=sd / 2 - 0.015)) for z, sw, sd in st[1:]], axis="Z", smooth=3)   (follows the +Y surface, stays inside +l/2)
      - rod = K.cylinder(name, radius=0.018, depth=h - 0.8, segments=10, axis="Z"); K.move(rod, y=-0.3 * l, z=0.1)
      - collar = K.cylinder(name, radius=0.05, depth=0.1, segments=16, axis="Z"); K.move(collar, z=-hh + 0.05)   (bottom at -h/2)
      - return K.join(name, [body, ridge, rod, collar])   (no booleans, no bevels)
    """
    w, l, h = bp["size"]
    hh = h / 2
    name = bp["id"]

    # Stations: (z, width, depth)
    st = [
        (-hh, 0.35 * w, 0.4 * l),
        (-hh + 0.4, 0.5 * w, 0.6 * l),
        (-0.1, 0.8 * w, 0.85 * l),
        (hh - 0.6, w, l),
        (hh - 0.2, 0.85 * w, 0.85 * l),
        (hh, 0.6 * w, 0.6 * l),
    ]

    # Body: lofted superellipse cross-sections along Z
    body_sections = [
        (z, K.outline_superellipse(sw, sd, n=3, segments=20))
        for z, sw, sd in st
    ]
    body = K.loft(name, body_sections, axis="Z", smooth=3)

    # Ridge: lofted small ellipse following the +Y surface
    ridge_sections = [
        (z, K.outline_ellipse(0.035, 0.035, 8, cy=sd / 2 - 0.015))
        for z, sw, sd in st[1:]
    ]
    ridge = K.loft(name, ridge_sections, axis="Z", smooth=3)

    # Rod: cylinder along the -Y side
    rod = K.cylinder(name, radius=0.018, depth=h - 0.8, segments=10, axis="Z")
    K.move(rod, y=-0.3 * l, z=0.1)

    # Collar: ankle ring at the bottom
    collar = K.cylinder(name, radius=0.05, depth=0.1, segments=16, axis="Z")
    K.move(collar, z=-hh + 0.05)

    return K.join(name, [body, ridge, rod, collar])
# FACTORY:END lower_leg_rear_left


# FACTORY:BEGIN foot_rear_left
def build_foot_rear_left(bp: PartSpec) -> Object:
    """Foot of the rear (+Y) leg: a turned, domed ground pad (round in plan, rounded rim, low dome on top), an ankle hinge drum along X held by two cheek plates, a curved hooked claw at the front (-Y, which points outward once placed) and two small spurs at the back.

    Input:  bp["size"] = [0.38, 0.46, 0.38] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 850 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2; r = w / 2
      - pad = K.revolve(name, [(0, -hh), (r - 0.02, -hh), (r, -hh + 0.03), (r, -hh + 0.07), (r - 0.05, -hh + 0.12), (0.08, -hh + 0.15), (0, -hh + 0.15)], segments=24, axis="Z")   ((radius, z) profile; bottom on -h/2 = ground)
      - ankle = K.cylinder(name, radius=0.09, depth=0.3, segments=16, axis="X"); K.move(ankle, z=hh - 0.09)   (top at +h/2)
      - cheeks: for sx in (1, -1): c = K.box(name, (0.04, 0.2, 0.24), bevel=0.008); K.move(c, x=sx * (r - 0.02), z=hh - 0.17)
      - claw = K.profile(name, K.outline_smooth([(-l / 2, -hh, True), (-l / 2 + 0.06, -hh + 0.18), (-0.08, -hh + 0.2, True), (-0.08, -hh + 0.06, True)], 4), 0.08, axis="X")   ((y, z) points: hooked tip on the ground at -l/2)
      - spurs: for sx in (1, -1): s = K.box(name, (0.05, 0.1, 0.06), bevel=0.01); K.move(s, x=sx * 0.1, y=l / 2 - 0.05, z=-hh + 0.05)   (back at +l/2)
      - return K.join(name, [pad, ankle, cheeks..., claw, spurs...])
    """
    w, l, h = bp["size"]
    hh = h / 2
    r = w / 2
    name = bp["id"]

    # Ground pad - domed, turned shape (revolved around Z)
    pad = K.revolve(name + "_pad", [
        (0, -hh),
        (r - 0.02, -hh),
        (r, -hh + 0.03),
        (r, -hh + 0.07),
        (r - 0.05, -hh + 0.12),
        (0.08, -hh + 0.15),
        (0, -hh + 0.15),
    ], segments=24, axis="Z")

    # Ankle hinge drum - cylinder along X, positioned so top reaches +h/2
    ankle = K.cylinder(name + "_ankle", radius=0.09, depth=0.3, segments=16, axis="X")
    K.move(ankle, z=hh - 0.09)

    # Cheek plates - two boxes flanking the ankle
    cheeks = []
    for sx in (1, -1):
        c = K.box(name + "_cheek", (0.04, 0.2, 0.24), bevel=0.008)
        K.move(c, x=sx * (r - 0.02), z=hh - 0.17)
        cheeks.append(c)

    # Hooked claw at front (-Y)
    claw_profile = K.outline_smooth([
        (-l / 2, -hh, True),
        (-l / 2 + 0.06, -hh + 0.18),
        (-0.08, -hh + 0.2, True),
        (-0.08, -hh + 0.06, True),
    ], 4)
    claw = K.profile(name + "_claw", claw_profile, 0.08, axis="X")

    # Spurs at back (+Y)
    spurs = []
    for sx in (1, -1):
        s = K.box(name + "_spur", (0.05, 0.1, 0.06), bevel=0.01)
        K.move(s, x=sx * 0.1, y=l / 2 - 0.05, z=-hh + 0.05)
        spurs.append(s)

    # Join all parts into one object
    all_parts = [pad, ankle] + cheeks + [claw] + spurs
    return K.join(name, all_parts)
# FACTORY:END foot_rear_left
