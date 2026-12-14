"""fighter_light - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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


# FACTORY:BEGIN fuselage_front
def build_fuselage_front(bp: PartSpec) -> Object:
    """Chiselled nose section: the intersection of a side profile (nose point low, top rising to the cockpit, chin sloping down) and a plan profile (pointed nose widening to the full width), with panel grooves.

    Input:  bp["size"] = [1.8, 5.5, 1.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - side outline (y, z): (-hy, -0.25), (-hy + 2.2, hz), (hy, hz), (hy, -hz), (-hy + 2.5, -hz)
        -> side = K.profile(name, points, depth=w * 1.2, axis="X")   (nose point low, chin slope underneath)
      - plan outline (x, y): (0, -hy), (0.6 * hx, -hy + 2.0), (hx, -hy + 3.5), (hx, hy), (-hx, hy), (-hx, -hy + 3.5), (-0.6 * hx, -hy + 2.0)
        -> plan = K.profile(name, points, depth=h * 1.2, axis="Z")
      - K.boolean(side, plan, op="INTERSECT")   (chiselled faceted nose)
      - panel grooves (0.03 m wide, 0.01 m deep) around the body at y in (0.6, 2.2):
        top strip K.box(name, (w * 1.3, 0.03, 0.02)) at (0, y, hz); side strips K.box(name, (0.02, 0.03, h * 1.3)) at (+/- hx, y, 0); DIFFERENCE each
      - K.bevel_edges(side, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Side profile: points in (y, z), extruded along X with depth = w * 1.2
    side_points = [
        (-hy, -0.25),
        (-hy + 2.2, hz),
        (hy, hz),
        (hy, -hz),
        (-hy + 2.5, -hz)
    ]
    side = K.profile("fuselage_front_side", side_points, depth=w * 1.2, axis="X")

    # Plan profile: points in (x, y), extruded along Z with depth = h * 1.2
    plan_points = [
        (0, -hy),
        (0.6 * hx, -hy + 2.0),
        (hx, -hy + 3.5),
        (hx, hy),
        (-hx, hy),
        (-hx, -hy + 3.5),
        (-0.6 * hx, -hy + 2.0)
    ]
    plan = K.profile("fuselage_front_plan", plan_points, depth=h * 1.2, axis="Z")

    # Boolean intersection to get the chiselled faceted nose
    body = K.boolean(side, plan, op="INTERSECT")

    # Panel grooves at y = 0.6 and y = 2.2
    for y in (0.6, 2.2):
        # Top strip groove
        top_groove = K.box("fuselage_front_groove_top", (w * 1.3, 0.03, 0.02))
        K.move(top_groove, 0.0, y, hz)
        body = K.boolean(body, top_groove, op="DIFFERENCE")

        # Left side strip groove
        left_groove = K.box("fuselage_front_groove_left", (0.02, 0.03, h * 1.3))
        K.move(left_groove, hx, y, 0.0)
        body = K.boolean(body, left_groove, op="DIFFERENCE")

        # Right side strip groove
        right_groove = K.box("fuselage_front_groove_right", (0.02, 0.03, h * 1.3))
        K.move(right_groove, -hx, y, 0.0)
        body = K.boolean(body, right_groove, op="DIFFERENCE")

    # Bevel the edges
    K.bevel_edges(body, 0.02, segments=1)

    return body
# FACTORY:END fuselage_front


# FACTORY:BEGIN fuselage_mid
def build_fuselage_mid(bp: PartSpec) -> Object:
    """Mid fuselage: hexagonal cross-section extruded along Y with chamfered corners, slightly narrower at the rear, two panel grooves around it.

    Input:  bp["size"] = [2.4, 5, 1.8] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2, h / 2
      - hexagonal front outline (x, z): (-hx + 0.3, -hz), (hx - 0.3, -hz), (hx, -hz + 0.5), (hx, hz - 0.4), (hx - 0.4, hz), (-hx + 0.4, hz), (-hx, hz - 0.4), (-hx, -hz + 0.5)
        -> body = K.profile(name, points, depth=l, axis="Y")
      - K.taper(body, axis="Y", factor=0.85)   (rear end narrower; the front keeps the full size)
      - panel grooves: for y in (-1.0, 1.0): cut four strips as for the nose (0.03 m wide, 0.02 m deep) on the top, bottom and both sides
      - K.bevel_edges(body, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hx, hz = w / 2, h / 2

    # Hexagonal front outline (x, z), extruded along Y
    hex_points = [
        (-hx + 0.3, -hz),
        (hx - 0.3, -hz),
        (hx, -hz + 0.5),
        (hx, hz - 0.4),
        (hx - 0.4, hz),
        (-hx + 0.4, hz),
        (-hx, hz - 0.4),
        (-hx, -hz + 0.5),
    ]
    body = K.profile("fuselage_mid_body", hex_points, depth=l, axis="Y")

    # Taper the rear end (+Y) to be narrower
    K.taper(body, axis="Y", factor=0.85)

    # Panel grooves at y = -1.0 and y = 1.0
    for y_pos in (-1.0, 1.0):
        # Top groove: spans full width, 0.03 wide along Y, 0.02 deep into Z
        top_groove = K.box("fuselage_mid_groove_top", (w * 1.1, 0.03, 0.02))
        K.move(top_groove, 0.0, y_pos, hz)
        body = K.boolean(body, top_groove, op="DIFFERENCE")

        # Bottom groove
        bottom_groove = K.box("fuselage_mid_groove_bottom", (w * 1.1, 0.03, 0.02))
        K.move(bottom_groove, 0.0, y_pos, -hz)
        body = K.boolean(body, bottom_groove, op="DIFFERENCE")

        # Right side groove (+X): spans full height, 0.03 wide along Y, 0.02 deep into X
        right_groove = K.box("fuselage_mid_groove_right", (0.02, 0.03, h * 1.1))
        K.move(right_groove, hx, y_pos, 0.0)
        body = K.boolean(body, right_groove, op="DIFFERENCE")

        # Left side groove (-X)
        left_groove = K.box("fuselage_mid_groove_left", (0.02, 0.03, h * 1.1))
        K.move(left_groove, -hx, y_pos, 0.0)
        body = K.boolean(body, left_groove, op="DIFFERENCE")

    # Bevel the sharp edges
    K.bevel_edges(body, 0.02, segments=1)

    return body
# FACTORY:END fuselage_mid


# FACTORY:BEGIN tail_section
def build_tail_section(bp: PartSpec) -> Object:
    """Tail section between the engines: tapers in height and width toward the rear (+Y), with a slot vent in its rear face.

    Input:  bp["size"] = [1.2, 3, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, hz), (hy, hz - 0.3), (hy, -hz + 0.2)
        -> body = K.profile(name, points, depth=w, axis="X")
      - K.taper(body, axis="Y", factor=0.7)   (narrower at the rear)
      - rear vent: cut = K.box(name, (0.35, 0.1, 0.12)); K.move(cut, y=hy, z=0.0); K.boolean(body, cut)
      - K.bevel_edges(body, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile: tall at front (-Y), shorter at rear (+Y)
    points = [(-hy, -hz), (-hy, hz), (hy, hz - 0.3), (hy, -hz + 0.2)]
    body = K.profile("tail_body", points, depth=w, axis="X")

    # Taper toward the rear (+Y)
    K.taper(body, axis="Y", factor=0.7)

    # Rear vent slot: cut a box into the rear face
    cut = K.box("vent_cut", (0.35, 0.1, 0.12))
    K.move(cut, y=hy, z=0.0)
    K.boolean(body, cut)

    # Bevel sharp edges for visual polish
    K.bevel_edges(body, 0.02, segments=1)

    return body
# FACTORY:END tail_section


# FACTORY:BEGIN canopy
def build_canopy(bp: PartSpec) -> Object:
    """Faceted canopy: intersection of a side profile (sloped windscreen, flat top, sloped rear) and a front arch profile.

    Input:  bp["size"] = [0.9, 2.2, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy + 0.9, hz), (hy - 0.6, hz), (hy, -hz) -> side = K.profile(name, points, depth=w * 1.2, axis="X")
      - front arch (x, z): (-hx, -hz), (hx, -hz), (0.8 * hx, 0.0), (0.45 * hx, hz), (-0.45 * hx, hz), (-0.8 * hx, 0.0)
        -> arch = K.profile(name, points, depth=l * 1.2, axis="Y")
      - K.boolean(side, arch, op="INTERSECT")   (faceted glass canopy)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Side profile: (y, z) points, extruded along X axis
    # Creates the characteristic canopy side view with sloped windscreen, flat top, sloped rear
    side_points = [
        (-hy, -hz),           # rear bottom
        (-hy + 0.9, hz),      # front top (windscreen peak)
        (hy - 0.6, hz),       # rear top
        (hy, -hz),            # front bottom
    ]
    side = K.profile("canopy_side", side_points, depth=w * 1.2, axis="X")

    # Front arch: (x, z) points, extruded along Y axis
    # Creates the arched cross-section of the canopy
    arch_points = [
        (-hx, -hz),           # left bottom
        (hx, -hz),            # right bottom
        (0.8 * hx, 0.0),      # right center (arch curve)
        (0.45 * hx, hz),      # right top
        (-0.45 * hx, hz),     # left top
        (-0.8 * hx, 0.0),     # left center (arch curve)
    ]
    arch = K.profile("canopy_arch", arch_points, depth=l * 1.2, axis="Y")

    # Intersect the two profiles to get the faceted canopy shape
    canopy = K.boolean(side, arch, op="INTERSECT")

    return canopy
# FACTORY:END canopy


# FACTORY:BEGIN dorsal_spine
def build_dorsal_spine(bp: PartSpec) -> Object:
    """Dorsal spine behind the canopy: low wedge-ended fairing with a half-sunk sensor dome near the front and a thin antenna blade near the rear.

    Input:  bp["size"] = [0.5, 4.5, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2; hb = h - 0.15 (fairing height; the antenna blade adds the rest)
      - side outline (y, z) with z measured from the bottom -h/2: (-hy, -h/2), (-hy + 0.8, -h/2 + hb), (hy - 0.5, -h/2 + hb), (hy, -h/2)
        -> fairing = K.profile(name, points, depth=w * 0.8, axis="X")
      - sensor dome = K.sphere(name, radius=0.12, segments=12, rings=8); K.move(it, y=-hy + 1.2, z=-h / 2 + hb); UNION   (half sunk)
      - antenna blade = K.box(name, (0.03, 0.4, 0.17)); K.move(it, y=hy - 0.8, z=h / 2 - 0.085); UNION   (top at +h/2)
      - base flange = K.box(name, (w, l * 0.7, 0.03)); K.move(it, z=-h / 2 + 0.015); UNION   (full width at the bottom)
    """
    w, l, h = bp["size"]
    hy = l / 2
    hb = h - 0.15

    # Fairing: wedge-shaped side profile extruded along X
    points = [
        (-hy, -h / 2),
        (-hy + 0.8, -h / 2 + hb),
        (hy - 0.5, -h / 2 + hb),
        (hy, -h / 2),
    ]
    fairing = K.profile("dorsal_spine_fairing", points, depth=w * 0.8, axis="X")

    # Sensor dome: half-sunk sphere near the front (negative Y)
    dome = K.sphere("dorsal_spine_dome", radius=0.12, segments=12, rings=8)
    K.move(dome, y=-hy + 1.2, z=-h / 2 + hb)
    fairing = K.boolean(fairing, dome, op='UNION')

    # Antenna blade: thin box near the rear (positive Y), top at +h/2
    antenna = K.box("dorsal_spine_antenna", (0.03, 0.4, 0.17))
    K.move(antenna, y=hy - 0.8, z=h / 2 - 0.085)
    fairing = K.boolean(fairing, antenna, op='UNION')

    # Base flange: full-width thin box at the bottom
    flange = K.box("dorsal_spine_flange", (w, l * 0.7, 0.03))
    K.move(flange, z=-h / 2 + 0.015)
    fairing = K.boolean(fairing, flange, op='UNION')

    return fairing
# FACTORY:END dorsal_spine


# FACTORY:BEGIN rcs_block
def build_rcs_block(bp: PartSpec) -> Object:
    """Reaction-control thruster block: bevelled cube with a small round nozzle recess on its outer (+X) face, its top and its front (-Y) face.

    Input:  bp["size"] = [0.25, 0.25, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 260 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, l, h), bevel=0.02, bevel_segments=1)
      - nozzle recesses: K.cylinder(name, radius=0.05, depth=0.06, segments=10, axis="X") at x=+w/2; axis="Z" at z=+h/2; axis="Y" at y=-l/2; DIFFERENCE each
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main bevelled block
    block = K.box(name, (w, l, h), bevel=0.02, bevel_segments=1)

    # Nozzle recess on +X face (outer)
    nozzle_x = K.cylinder(f"{name}_nozzle_x", 0.05, 0.06, segments=10, axis="X")
    K.move(nozzle_x, x=w / 2, y=0.0, z=0.0)
    K.boolean(block, nozzle_x, op='DIFFERENCE')

    # Nozzle recess on +Z face (top)
    nozzle_z = K.cylinder(f"{name}_nozzle_z", 0.05, 0.06, segments=10, axis="Z")
    K.move(nozzle_z, x=0.0, y=0.0, z=h / 2)
    K.boolean(block, nozzle_z, op='DIFFERENCE')

    # Nozzle recess on -Y face (front)
    nozzle_y = K.cylinder(f"{name}_nozzle_y", 0.05, 0.06, segments=10, axis="Y")
    K.move(nozzle_y, x=0.0, y=-l / 2, z=0.0)
    K.boolean(block, nozzle_y, op='DIFFERENCE')

    return block
# FACTORY:END rcs_block


# FACTORY:BEGIN engine_left
def build_engine_left(bp: PartSpec) -> Object:
    """Engine nacelle along Y: round body with a recessed intake and intake spike at the front (-Y), two raised bands, and a mounting pylon on its inner (-X) side.

    Input:  bp["size"] = [1.3, 3.7, 1.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2   (the fuselage is on the -X side)
      - body = K.cylinder(name, radius=0.6, depth=l, segments=20, axis="Y"); K.move(body, x=0.05)
      - intake recess: cut = K.cylinder(name, radius=0.45, depth=0.6, segments=20, axis="Y"); K.move(cut, x=0.05, y=-hy); K.boolean(body, cut)
      - intake spike: s = K.cone(name, radius_bottom=0.28, radius_top=0.0, depth=0.5, segments=16, axis="Y"); K.rotate(s, z_deg=180) (tip toward -Y);
        K.move(s, x=0.05, y=-hy + 0.3); UNION
      - raised bands: for y in (-hy + 0.08, 0.6): K.cylinder(name, radius=0.6 + 0.03, depth=0.08, segments=20, axis="Y") moved to (0.05, y, 0); UNION
      - pylon on the inner side: p = K.box(name, (0.3, l * 0.7, 0.3), bevel=0.02, bevel_segments=1); K.move(p, x=-w / 2 + 0.15, z=0.2); UNION
      - check K.dims: x must span w (pylon at -w/2, bands at +0.68)
    """
    w, l, h = bp["size"]
    hy = l / 2.0

    # ── Main body cylinder ──────────────────────────────────────────────
    body = K.cylinder("engine_left_body", radius=0.6, depth=l, segments=20, axis="Y")
    K.move(body, x=0.05)

    # ── Intake recess: cylinder cut into the front (-Y) face ────────────
    cut = K.cylinder("engine_left_intake_cut", radius=0.45, depth=0.6, segments=20, axis="Y")
    K.move(cut, x=0.05, y=-hy)
    K.boolean(body, cut, op='DIFFERENCE')

    # ── Intake spike: cone with tip pointing toward -Y ──────────────────
    spike = K.cone("engine_left_spike", radius_bottom=0.28, radius_top=0.0, depth=0.5, segments=16, axis="Y")
    K.rotate(spike, z_deg=180)  # tip now faces -Y
    K.move(spike, x=0.05, y=-hy + 0.3)
    K.boolean(body, spike, op='UNION')

    # ── Raised bands (two rings on the body surface) ────────────────────
    for y_pos in (-hy + 0.08, 0.6):
        band = K.cylinder(f"engine_left_band_{y_pos:.2f}", radius=0.63, depth=0.08, segments=20, axis="Y")
        K.move(band, x=0.05, y=y_pos)
        K.boolean(body, band, op='UNION')

    # ── Mounting pylon on the inner (-X) side ───────────────────────────
    pylon = K.box("engine_left_pylon", (0.3, l * 0.7, 0.3), bevel=0.02, bevel_segments=1)
    K.move(pylon, x=-w / 2.0 + 0.15, z=0.2)
    K.boolean(body, pylon, op='UNION')

    # ── Verify bounding box ─────────────────────────────────────────────
    dims = K.dims(body)
    assert abs(dims[0] - w) < w * 0.05, f"X dim {dims[0]} != {w}"
    assert abs(dims[1] - l) < l * 0.05, f"Y dim {dims[1]} != {l}"
    assert abs(dims[2] - h) < h * 0.05, f"Z dim {dims[2]} != {h}"

    return body
# FACTORY:END engine_left


# FACTORY:BEGIN engine_nozzle_left
def build_engine_nozzle_left(bp: PartSpec) -> Object:
    """Flared exhaust nozzle along Y: hollow cone widening toward the rear (+Y), eight ribs around the outside, an exhaust plate inside.

    Input:  bp["size"] = [1.1, 0.7, 1.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - shell = K.cone(name, radius_bottom=0.45, radius_top=w / 2 - 0.03, depth=l, segments=20, axis="Y")   (widens toward +Y)
      - hollow: cut = K.cone(name, radius_bottom=0.37, radius_top=w / 2 - 0.1, depth=l * 1.02, segments=20, axis="Y"); K.boolean(shell, cut)
      - ribs: r = K.box(name, (0.06, l * 0.9, 0.06)); ribs = K.ring_array(r, 8, w / 2 - 0.06, axis="Y"); UNION   (X is radial for axis "Y"; ribs reach radius w/2)
      - exhaust plate = K.cylinder(name, radius=0.4, depth=0.06, segments=16, axis="Y"); K.move(it, y=-l / 2 + 0.12); UNION
    """
    w, l, h = bp["size"]

    # Outer shell cone (widens toward +Y)
    shell = K.cone("engine_shell", radius_bottom=0.45, radius_top=w / 2 - 0.03, depth=l, segments=20, axis="Y")

    # Inner hollow cone (slightly deeper to ensure full cut-through)
    cut = K.cone("engine_cut", radius_bottom=0.37, radius_top=w / 2 - 0.1, depth=l * 1.02, segments=20, axis="Y")
    K.boolean(shell, cut, op='DIFFERENCE')

    # Ribs around the outside
    rib = K.box("rib", (0.06, l * 0.9, 0.06))
    ribs = K.ring_array(rib, 8, w / 2 - 0.055, axis="Y")
    K.boolean(shell, ribs, op='UNION')

    # Exhaust plate (baffle inside the nozzle)
    plate = K.cylinder("exhaust_plate", radius=0.4, depth=0.06, segments=16, axis="Y")
    K.move(plate, y=-l / 2 + 0.12)
    K.boolean(shell, plate, op='UNION')

    return shell
# FACTORY:END engine_nozzle_left


# FACTORY:BEGIN vertical_fin_left
def build_vertical_fin_left(bp: PartSpec) -> Object:
    """Swept tail fin built upright (the blueprint cants it outward): thin plate with a swept leading edge and a small tip light.

    Input:  bp["size"] = [0.2, 2, 1.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2   (built upright; the blueprint cants it)
      - side outline (y, z): (-hy, -hz), (hy, -hz), (hy, hz), (hy - 0.7, hz)   (swept leading edge)
        -> fin = K.profile(name, points, depth=w * 0.6, axis="X")
      - K.bevel_edges(fin, 0.02, segments=1)
      - root fairing = K.box(name, (w, l * 0.9, 0.12)); K.move(it, z=-hz + 0.06); UNION   (full width at the root)
      - tip light = K.box(name, (0.08, 0.15, 0.06)); K.move(it, y=hy - 0.2, z=hz - 0.03); UNION
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Swept fin plate: trapezoidal profile extruded along X
    points = [(-hy, -hz), (hy, -hz), (hy, hz), (hy - 0.7, hz)]
    fin = K.profile("fin", points, depth=w * 0.6, axis="X")
    K.bevel_edges(fin, 0.02, segments=1)

    # Root fairing at the base of the fin (full width at root)
    root_fairing = K.box("root_fairing", (w, l * 0.9, 0.12))
    K.move(root_fairing, z=-hz + 0.06)
    K.boolean(fin, root_fairing, op='UNION')

    # Tip light at the top corner of the fin
    tip_light = K.box("tip_light", (0.08, 0.15, 0.06))
    K.move(tip_light, y=hy - 0.2, z=hz - 0.03)
    K.boolean(fin, tip_light, op='UNION')

    return fin
# FACTORY:END vertical_fin_left


# FACTORY:BEGIN wing_left
def build_wing_left(bp: PartSpec) -> Object:
    """Forward-swept wing: plan outline with the tip chord ahead of the root chord, thickness tapering from root to tip, a control-surface groove along the trailing edge.

    Input:  bp["size"] = [4.2, 3.6, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2   (the fuselage is on the -X side, root at -X)
      - plan outline (x, y): (-hx, -1.2), (hx, -hy), (hx, -0.6), (-hx, hy)   (root chord -1.2..1.8 m, tip chord -1.8..-0.6 m: forward swept)
        -> plan = K.profile(name, points, depth=h * 1.2, axis="Z")
      - thickness wedge, front view (x, z): (-hx * 1.1, -hz), (hx * 1.1, -0.05), (hx * 1.1, 0.05), (-hx * 1.1, hz)
        -> wedge = K.profile(name, points, depth=l * 1.2, axis="Y"); K.boolean(plan, wedge, op="INTERSECT")   (0.25 m at the root, 0.1 m at the tip)
      - control-surface groove: g = K.box(name, (w * 1.2, 0.03, h * 1.2)); K.rotate(g, z_deg=-29.7); K.move(g, x=0.0, y=0.3 - 0.5); K.boolean(plan, g)
        (parallel to the trailing edge, 0.5 m ahead of it)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Plan outline (top-down shape)
    plan_points = [(-hx, -1.2), (hx, -hy), (hx, -0.6), (-hx, hy)]
    plan = K.profile("wing_left_plan", plan_points, depth=h * 1.2, axis="Z")

    # Thickness wedge (side profile)
    wedge_points = [(-hx * 1.1, -hz), (hx * 1.1, -0.05), (hx * 1.1, 0.05), (-hx * 1.1, hz)]
    wedge = K.profile("wing_left_wedge", wedge_points, depth=l * 1.2, axis="Y")

    # Intersect to get wing shape
    wing = K.boolean(plan, wedge, op="INTERSECT")

    # Control surface groove
    g = K.box("wing_left_groove", (w * 1.2, 0.03, h * 1.2))
    K.rotate(g, z_deg=-29.7)
    K.move(g, x=0.0, y=0.3 - 0.5)
    wing = K.boolean(wing, g, op="DIFFERENCE")

    # Return the result
    result = K.join("wing_left", [wing])
    return result
# FACTORY:END wing_left


# FACTORY:BEGIN wingtip_cannon_left
def build_wingtip_cannon_left(bp: PartSpec) -> Object:
    """Wingtip cannon along Y, muzzle toward -Y: rear housing, long barrel, three cooling rings and a muzzle sleeve.

    Input:  bp["size"] = [0.25, 1.6, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 480 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - barrel = K.cylinder(name, radius=0.05, depth=l, segments=12, axis="Y")
      - housing = K.box(name, (w, 0.7, h), bevel=0.03, bevel_segments=1); K.move(it, y=l / 2 - 0.35); UNION
      - cooling rings: for y in (-0.5, -0.3, -0.1): K.cylinder(name, radius=0.065, depth=0.03, segments=12, axis="Y") at y; UNION
      - muzzle sleeve = K.cylinder(name, radius=0.07, depth=0.12, segments=12, axis="Y"); K.move(it, y=-l / 2 + 0.06); UNION
      - bore: K.cylinder(name, radius=0.025, depth=0.3, segments=8, axis="Y") at y=-l / 2; DIFFERENCE
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Barrel: main cylinder along Y axis
    barrel = K.cylinder(f"{name}_barrel", radius=0.05, depth=l, segments=8, axis="Y")

    # Rear housing: bevelled box at the back end of the barrel
    housing = K.box(f"{name}_housing", (w, 0.7, h), bevel=0.03, bevel_segments=1)
    K.move(housing, y=l / 2 - 0.35)
    barrel = K.boolean(barrel, housing, op='UNION')

    # Cooling rings: three rings along the barrel at specified positions
    for y_pos in (-0.5, -0.3, -0.1):
        ring = K.cylinder(f"{name}_ring_{y_pos}", radius=0.065, depth=0.04, segments=8, axis="Y")
        K.move(ring, y=y_pos)
        barrel = K.boolean(barrel, ring, op='UNION')

    # Muzzle sleeve: wider cylinder at the front (-Y end)
    # Offset slightly to avoid sharing a face with barrel end cap
    muzzle = K.cylinder(f"{name}_muzzle", radius=0.07, depth=0.12, segments=8, axis="Y")
    K.move(muzzle, y=-l / 2 + 0.06 - 0.005)
    barrel = K.boolean(barrel, muzzle, op='UNION')

    # Bore: hollow out the center from the muzzle end inward
    bore = K.cylinder(f"{name}_bore", radius=0.025, depth=l * 0.2, segments=8, axis="Y")
    K.move(bore, y=-l / 2 + 0.01)
    barrel = K.boolean(barrel, bore, op='DIFFERENCE')

    return barrel
# FACTORY:END wingtip_cannon_left


# FACTORY:BEGIN missile_pylon_left
def build_missile_pylon_left(bp: PartSpec) -> Object:
    """Underwing pylon with one missile along Y: thin pylon blade on top, round missile body with a pointed nose toward -Y and four cross fins at the rear.

    Input:  bp["size"] = [0.3, 2.2, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zm = -h / 2 + 0.15 (missile axis)
      - body = K.cylinder(name, radius=0.12, depth=l - 0.3, segments=12, axis="Y"); K.move(body, y=0.15, z=zm)
      - nose = K.cone(name, radius_bottom=0.12, radius_top=0.0, depth=0.3, segments=12, axis="Y"); K.rotate(nose, z_deg=180) (tip toward -Y);
        K.move(nose, y=-l / 2 + 0.15, z=zm); UNION
      - fins: a = K.box(name, (w, 0.3, 0.02)); b = K.box(name, (0.02, 0.3, 0.3)); move both to (0, l / 2 - 0.15, zm); UNION both
      - pylon blade from just inside the missile top up to +h/2: hb = h / 2 - (zm + 0.1); K.box(name, (0.08, 1.4, hb)) moved to z = h / 2 - hb / 2; UNION
    """
    w, l, h = bp["size"]
    zm = -h / 2 + 0.15  # missile axis Z position

    # --- Missile body (cylinder along Y) ---
    body = K.cylinder("missile_body", radius=0.12, depth=l - 0.3, segments=12, axis="Y")
    K.move(body, y=0.15, z=zm)

    # --- Missile nose (cone, tip toward -Y) ---
    nose = K.cone("missile_nose", radius_bottom=0.12, radius_top=0.0, depth=0.3, segments=12, axis="Y")
    K.rotate(nose, z_deg=180)  # flip so tip faces -Y
    K.move(nose, y=-l / 2 + 0.15, z=zm)
    body = K.boolean(body, nose, op='UNION')

    # --- Cross fins at rear ---
    fin_a = K.box("fin_flat", (w, 0.3, 0.02))   # wide horizontal plate
    fin_b = K.box("fin_thin", (0.02, 0.3, 0.3)) # tall vertical plate
    K.move(fin_a, y=l / 2 - 0.15, z=zm)
    K.move(fin_b, y=l / 2 - 0.15, z=zm)
    body = K.boolean(body, fin_a, op='UNION')
    body = K.boolean(body, fin_b, op='UNION')

    # --- Pylon blade (thin structural spine) ---
    hb = h / 2 - (zm + 0.1)  # blade height
    blade = K.box("pylon_blade", (0.08, 1.4, hb))
    K.move(blade, z=h / 2 - hb / 2)
    body = K.boolean(body, blade, op='UNION')

    return body
# FACTORY:END missile_pylon_left


# FACTORY:BEGIN chin_turret
def build_chin_turret(bp: PartSpec) -> Object:
    """Ball chin turret: sphere cut flat on top with a mounting ring, a gun embrasure slot on its front (-Y).

    Input:  bp["size"] = [0.7, 0.7, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = w / 2
      - ball = K.sphere(name, radius=r, segments=16, rings=8); K.move(ball, z=0.1)   (spans -0.25..0.45)
      - flat top: cut = K.box(name, (w * 1.5, l * 1.5, 0.4)); K.move(cut, z=h / 2 + 0.2); K.boolean(ball, cut)   (top at +h/2)
      - mounting ring = K.cylinder(name, radius=r - 0.05, depth=0.06, segments=16, axis="Z"); K.move(it, z=h / 2 - 0.03); UNION
      - embrasure: cut = K.box(name, (0.3, 0.2, 0.1)); K.move(cut, y=-r, z=-0.05); K.boolean(ball, cut)
    """
    w, l, h = bp["size"]
    r = w / 2

    # --- Ball sphere (centered at z=0.1, spans z=-0.25..0.45) ---
    ball = K.sphere("chin_turret_ball", radius=r, segments=16, rings=8)
    K.move(ball, z=0.1)

    # --- Flat top cut: box above z=0.25 (h/2), removes top of sphere ---
    cut_top = K.box("chin_turret_cut_top", (w * 1.5, l * 1.5, 0.4))
    K.move(cut_top, z=h / 2 + 0.2)
    K.boolean(ball, cut_top)

    # --- Mounting ring: cylinder at flat top, UNION into ball ---
    mount_ring = K.cylinder("chin_turret_ring", radius=r - 0.05, depth=0.06, segments=16, axis="Z")
    K.move(mount_ring, z=h / 2 - 0.03)
    K.boolean(ball, mount_ring, op='UNION')

    # --- Embrasure slot: box cut into front (-Y) of turret ---
    embrasure_cut = K.box("chin_turret_embrasure", (0.3, 0.2, 0.1))
    K.move(embrasure_cut, y=-r, z=-0.05)
    K.boolean(ball, embrasure_cut)

    # Join all into one object and return
    return K.join("chin_turret", [ball])
# FACTORY:END chin_turret


# FACTORY:BEGIN chin_guns
def build_chin_guns(bp: PartSpec) -> Object:
    """Twin guns along Y, muzzles toward -Y: receiver block at the rear, two barrels side by side, muzzle sleeves.

    Input:  bp["size"] = [0.4, 1.2, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - receiver = K.box(name, (w, 0.35, h), bevel=0.02, bevel_segments=1); K.move(receiver, y=l / 2 - 0.175)
      - barrels: for x in (-0.12, 0.12): K.cylinder(name, radius=0.04, depth=l - 0.1, segments=10, axis="Y") moved to (x, -0.05, 0); UNION
      - muzzle sleeves: for x in (-0.12, 0.12): K.cylinder(name, radius=0.055, depth=0.15, segments=10, axis="Y") moved to (x, -l / 2 + 0.075, 0); UNION
    """
    w, l, h = bp["size"]

    # --- Receiver block at the rear (toward +Y) ---
    receiver = K.box("chin_guns_receiver", (w, 0.35, h), bevel=0.02, bevel_segments=1)
    K.move(receiver, y=l / 2 - 0.175)

    result = receiver

    # --- Two barrels side by side, extending forward from the receiver ---
    for i, x in enumerate((-0.12, 0.12)):
        barrel = K.cylinder(f"chin_guns_barrel_{i}", radius=0.04, depth=l - 0.1, segments=10, axis="Y")
        K.move(barrel, x=x, y=-0.05, z=0)
        result = K.boolean(result, barrel, op='UNION')

    # --- Muzzle sleeves at the front (toward -Y), slightly wider than barrels ---
    for i, x in enumerate((-0.12, 0.12)):
        sleeve = K.cylinder(f"chin_guns_sleeve_{i}", radius=0.055, depth=0.15, segments=10, axis="Y")
        K.move(sleeve, x=x, y=-l / 2 + 0.075, z=0)
        result = K.boolean(result, sleeve, op='UNION')

    return result
# FACTORY:END chin_guns
