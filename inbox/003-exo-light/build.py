"""exo_light - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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


# FACTORY:BEGIN pelvis_block
def build_pelvis_block(bp: PartSpec) -> Object:
    """Central hip block: bevelled box narrower at the bottom, a bolted armour plate on its front (-Y) face, round axle bosses on both side faces.

    Input:  bp["size"] = [0.7, 0.4, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2 - 0.03, h / 2   (body half width; the bosses reach the full width)
      - front outline (x, z): (-0.75*hx, -hz), (0.75*hx, -hz), (hx, -hz + 0.1), (hx, hz), (-hx, hz), (-hx, -hz + 0.1)
        -> body = K.profile(name, points, depth=l - 0.04, axis="Y"); K.move(body, y=0.02)   (narrower at the bottom)
      - front plate = K.box(name, (w * 0.55, 0.04, h * 0.75), bevel=0.01, bevel_segments=1); K.move(it, y=-l / 2 + 0.03); UNION
      - plate bolts: for (x, z) in ((-0.13, -0.07), (0.13, -0.07), (-0.13, 0.07), (0.13, 0.07)):
        K.cylinder(name, radius=0.015, depth=0.02, segments=6, axis="Y") moved to (x, -l / 2 + 0.01, z); UNION   (front at -l/2)
      - axle bosses: for sx in (-1, 1): K.cylinder(name, radius=0.1, depth=0.05, segments=12, axis="X") moved to x = sx * (w / 2 - 0.025); UNION
      - K.bevel_edges(body, 0.01, segments=1) last, only if the tri budget allows
    """
    w, l, h = bp["size"]
    hx = w / 2 - 0.03
    hz = h / 2

    # Body profile — narrower at the bottom, wider at the top
    points = [
        (-0.75 * hx, -hz),
        (0.75 * hx, -hz),
        (hx, -hz + 0.1),
        (hx, hz),
        (-hx, hz),
        (-hx, -hz + 0.1),
    ]
    body = K.profile("pelvis_block_body", points, depth=l - 0.04, axis="Y")
    K.move(body, y=0.02)

    # Front armour plate
    plate = K.box("pelvis_block_plate",
                  (w * 0.55, 0.04, h * 0.75),
                  bevel=0.01, bevel_segments=1)
    K.move(plate, y=-l / 2 + 0.03)

    # Plate bolts (hexagonal heads)
    bolts = []
    for bx, bz in [(-0.13, -0.07), (0.13, -0.07),
                   (-0.13, 0.07), (0.13, 0.07)]:
        bolt = K.cylinder("pelvis_block_bolt",
                          radius=0.015, depth=0.02,
                          segments=6, axis="Y")
        K.move(bolt, x=bx, y=-l / 2 + 0.01, z=bz)
        bolts.append(bolt)

    # Axle bosses on both side faces — use 8 segments to save tris
    bosses = []
    for sx in (-1, 1):
        boss = K.cylinder("pelvis_block_boss",
                          radius=0.1, depth=0.05,
                          segments=8, axis="X")
        K.move(boss, x=sx * (w / 2 - 0.025))
        bosses.append(boss)

    # Merge everything into one object via boolean UNIONs
    result = K.join("pelvis_block", [body])
    result = K.boolean(result, plate, op="UNION")
    for bolt in bolts:
        result = K.boolean(result, bolt, op="UNION")
    for boss in bosses:
        result = K.boolean(result, boss, op="UNION")

    return result
# FACTORY:END pelvis_block


# FACTORY:BEGIN hip_joint_left
def build_hip_joint_left(bp: PartSpec) -> Object:
    """Hip joint drum turning about X: cylinder with a raised cap and six bolts on its outer (+X) face.

    Input:  bp["size"] = [0.2, 0.3, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 350 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=0.16, segments=16, axis="X"); K.move(drum, x=-0.02)   (spans x -0.1..0.06)
      - cap = K.cylinder(name, radius=0.1, depth=0.03, segments=16, axis="X"); K.move(cap, x=0.075); UNION   (x 0.06..0.09)
      - bolts = K.ring_array(K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"), 6, 0.07, axis="X");
        K.move(bolts, x=w / 2 - 0.01); UNION   (bolt heads end at x = +w/2)
    """
    w, l, h = bp["size"]
    r = l / 2

    # Main drum body - cylinder along X axis
    drum = K.cylinder("hip_drum", radius=r, depth=0.16, segments=16, axis="X")
    K.move(drum, x=-0.02)

    # Raised cap on the +X face
    cap = K.cylinder("hip_cap", radius=0.1, depth=0.03, segments=16, axis="X")
    K.move(cap, x=0.075)

    # Union cap onto drum
    body = K.boolean(drum, cap, op='UNION')

    # Six bolts arranged in a ring on the +X face
    bolt = K.cylinder("hip_bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, 0.07, axis="X")
    K.move(bolts, x=w / 2 - 0.01)

    # Union bolts to the body
    result = K.boolean(body, bolts, op='UNION')

    return result
# FACTORY:END hip_joint_left


# FACTORY:BEGIN thigh_left
def build_thigh_left(bp: PartSpec) -> Object:
    """Thigh segment built upright along Z (the blueprint tilts it): tapered box strut wider at the hip (+Z) end, a bevelled armour plate on its front (-Y) face, a piston down its back (+Y) face.

    Input:  bp["size"] = [0.24, 0.28, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: hip end at +Z, knee end at -Z; the blueprint rotation tilts it)
      - strut = K.box(name, (0.2, 0.2, h), bevel=0.015, bevel_segments=1); K.taper(strut, axis="Z", factor=1.2)
        (knee end 0.2 x 0.2, hip end 0.24 x 0.24)
      - front plate = K.box(name, (0.2, 0.04, h * 0.7), bevel=0.01, bevel_segments=1); K.move(it, y=-l / 2 + 0.02, z=0.04); UNION   (front at -l/2)
      - piston down the back: rod = K.cylinder(name, radius=0.02, depth=h * 0.8, segments=8, axis="Z"); K.move(rod, y=l / 2 - 0.025, z=-0.02);
        sleeve = K.cylinder(name, radius=0.025, depth=h * 0.4, segments=8, axis="Z"); K.move(sleeve, y=l / 2 - 0.025, z=h * 0.15); UNION both
        (back at +l/2; the sleeve sinks into the strut)
    """
    w, l, h = bp["size"]

    # --- Main tapered strut (knee at -Z, hip at +Z) ---
    strut = K.box("thigh_left_strut", (0.2, 0.2, h), bevel=0.015, bevel_segments=1)
    K.taper(strut, axis="Z", factor=1.2)

    # --- Front armour plate on the -Y face ---
    front_plate = K.box("thigh_left_plate", (0.2, 0.04, h * 0.7), bevel=0.01, bevel_segments=1)
    K.move(front_plate, y=-l / 2 + 0.02, z=0.04)
    K.boolean(strut, front_plate, op='UNION')

    # --- Piston rod on the +Y back face ---
    rod = K.cylinder("thigh_left_rod", radius=0.02, depth=h * 0.8, segments=8, axis="Z")
    K.move(rod, y=l / 2 - 0.025, z=-0.02)
    K.boolean(strut, rod, op='UNION')

    # --- Piston sleeve on the +Y back face ---
    sleeve = K.cylinder("thigh_left_sleeve", radius=0.025, depth=h * 0.4, segments=8, axis="Z")
    K.move(sleeve, y=l / 2 - 0.025, z=h * 0.15)
    K.boolean(strut, sleeve, op='UNION')

    # --- Join into single object ---
    return K.join("thigh_left", [strut])
# FACTORY:END thigh_left


# FACTORY:BEGIN knee_joint_left
def build_knee_joint_left(bp: PartSpec) -> Object:
    """Knee joint turning about X: cylinder with a curved knee cap plate on its front (-Y) side.

    Input:  bp["size"] = [0.28, 0.26, 0.26] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=w, segments=16, axis="X")
      - knee cap = K.box(name, (w - 0.06, 0.05, 0.16), bevel=0.015, bevel_segments=1); K.move(it, y=-l / 2 + 0.025); UNION   (front at -l/2)
    """
    w, l, h = bp["size"]
    r = h / 2.0  # 0.13

    # Main drum - cylinder along X axis (core knee joint body)
    drum = K.cylinder("knee_drum", radius=r, depth=w, segments=16, axis="X")

    # Knee cap plate - curved plate on front (-Y) side
    cap_size = (w - 0.06, 0.05, 0.16)  # (0.22, 0.05, 0.16)
    knee_cap = K.box("knee_cap", cap_size, bevel=0.015, bevel_segments=1)
    K.move(knee_cap, y=-l / 2.0 + 0.025)  # front at -l/2

    # Side housings - thin mechanical brackets on top and bottom, within drum envelope
    top_housing = K.box("knee_top_housing", (w * 0.6, l * 0.25, h * 0.08))
    K.move(top_housing, z=h / 2.0 - h * 0.04)

    bot_housing = K.box("knee_bot_housing", (w * 0.6, l * 0.25, h * 0.08))
    K.move(bot_housing, z=-h / 2.0 + h * 0.04)

    # Bolts on knee cap - small cylinders for mechanical detail (4 segments each)
    bolt_radius = 0.007
    bolt_depth = 0.015
    bolt_positions = [
        (w * 0.32, -l / 2.0 + 0.025, h * 0.28),
        (w * 0.32, -l / 2.0 + 0.025, -h * 0.28),
        (-w * 0.32, -l / 2.0 + 0.025, h * 0.28),
        (-w * 0.32, -l / 2.0 + 0.025, -h * 0.28),
    ]
    bolts = []
    for bx, by, bz in bolt_positions:
        bolt = K.cylinder("knee_bolt", bolt_radius, bolt_depth, segments=4, axis="Y")
        K.move(bolt, x=bx, y=by, z=bz)
        bolts.append(bolt)

    # Exposed actuator rib - thin plate on top side of drum
    rib = K.box("knee_rib", (w * 0.4, l * 0.12, h * 0.05))
    K.move(rib, z=h / 2.0 - h * 0.025)

    # Join everything together
    all_objs = [drum, knee_cap, top_housing, bot_housing]
    all_objs.extend(bolts)
    all_objs.append(rib)

    result = K.join("knee_joint_left", all_objs)
    K.shade_auto(result, angle_deg=40)
    return result
# FACTORY:END knee_joint_left


# FACTORY:BEGIN shin_left
def build_shin_left(bp: PartSpec) -> Object:
    """Shin segment built upright along Z (the blueprint tilts it back): strut with a shin guard plate on its front (-Y) face and a piston down its back (+Y) face.

    Input:  bp["size"] = [0.2, 0.24, 0.62] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: knee end at +Z, ankle end at -Z)
      - strut = K.box(name, (0.14, 0.14, h), bevel=0.012, bevel_segments=1)
      - shin guard = K.box(name, (w, 0.05, h * 0.75), bevel=0.015, bevel_segments=1); K.move(it, y=-l / 2 + 0.025, z=0.04); UNION   (front at -l/2)
      - piston down the back: rod = K.cylinder(name, radius=0.02, depth=h * 0.7, segments=8, axis="Z"); K.move(rod, y=l / 2 - 0.03);
        sleeve = K.cylinder(name, radius=0.03, depth=h * 0.35, segments=8, axis="Z"); K.move(sleeve, y=l / 2 - 0.03, z=h * 0.15); UNION both
      - two brackets tie the piston to the strut: K.box(name, (0.05, 0.06, 0.04)) at (0, l / 2 - 0.05, +/- h * 0.3); UNION
    """
    w, l, h = bp["size"]

    # Main structural strut
    strut = K.box("shin_left_strut", (0.14, 0.14, h), bevel=0.012, bevel_segments=1)

    # Shin guard plate on the front (-Y) face
    guard = K.box("shin_left_guard", (w, 0.05, h * 0.75), bevel=0.015, bevel_segments=1)
    K.move(guard, y=-l / 2 + 0.025, z=0.04)
    K.boolean(strut, guard, op='UNION')

    # Piston rod on the back (+Y) face
    rod = K.cylinder("shin_left_rod", radius=0.02, depth=h * 0.7, segments=8, axis="Z")
    K.move(rod, y=l / 2 - 0.03)
    K.boolean(strut, rod, op='UNION')

    # Piston sleeve (upper section) on the back (+Y) face
    sleeve = K.cylinder("shin_left_sleeve", radius=0.03, depth=h * 0.35, segments=8, axis="Z")
    K.move(sleeve, y=l / 2 - 0.03, z=h * 0.15)
    K.boolean(strut, sleeve, op='UNION')

    # Upper bracket tying piston to strut
    bracket_up = K.box("shin_left_bracket_up", (0.05, 0.06, 0.04))
    K.move(bracket_up, y=l / 2 - 0.05, z=h * 0.3)
    K.boolean(strut, bracket_up, op='UNION')

    # Lower bracket tying piston to strut
    bracket_dn = K.box("shin_left_bracket_dn", (0.05, 0.06, 0.04))
    K.move(bracket_dn, y=l / 2 - 0.05, z=-h * 0.3)
    K.boolean(strut, bracket_dn, op='UNION')

    return K.join("shin_left", [strut])
# FACTORY:END shin_left


# FACTORY:BEGIN ankle_joint_left
def build_ankle_joint_left(bp: PartSpec) -> Object:
    """Ankle joint turning about X: cylinder with a bolted cap on its outer (+X) face.

    Input:  bp["size"] = [0.22, 0.2, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=0.18, segments=16, axis="X"); K.move(drum, x=-0.02)
      - cap = K.cylinder(name, radius=0.07, depth=0.04, segments=12, axis="X"); K.move(cap, x=w / 2 - 0.02); UNION   (outer face at +w/2)
      - bolts = K.ring_array(K.cylinder(name, radius=0.01, depth=0.01, segments=6, axis="X"), 4, 0.045, axis="X"); K.move(bolts, x=w / 2 - 0.005); UNION
    """
    w, l, h = bp["size"]
    r = h / 2

    # Main drum cylinder (ankle joint body)
    drum = K.cylinder("ankle_drum", radius=r, depth=0.18, segments=16, axis="X")
    K.move(drum, x=-0.02)

    # Cap cylinder on the outer (+X) face
    cap = K.cylinder("ankle_cap", radius=0.07, depth=0.04, segments=12, axis="X")
    K.move(cap, x=w / 2 - 0.02)

    # Union drum and cap
    joint = K.boolean(drum, cap, op='UNION')

    # Bolts on the cap face
    bolt = K.cylinder("ankle_bolt", radius=0.01, depth=0.01, segments=6, axis="X")
    bolts = K.ring_array(bolt, 4, 0.045, axis="X")
    K.move(bolts, x=w / 2 - 0.005)

    # Union bolts into joint
    result = K.boolean(joint, bolts, op='UNION')

    return result
# FACTORY:END ankle_joint_left


# FACTORY:BEGIN metatarsal_left
def build_metatarsal_left(bp: PartSpec) -> Object:
    """Long metatarsal strut built upright along Z (the blueprint tilts it forward): box strut with a coil-spring damper on its back (+Y) face.

    Input:  bp["size"] = [0.16, 0.18, 0.42] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: ankle end at +Z, toe end at -Z)
      - strut = K.box(name, (0.12, 0.12, h), bevel=0.01, bevel_segments=1)
      - front plate = K.box(name, (w, 0.03, h * 0.6), bevel=0.008, bevel_segments=1); K.move(it, y=-l / 2 + 0.015); UNION   (front at -l/2)
      - damper rod = K.cylinder(name, radius=0.015, depth=h * 0.7, segments=8, axis="Z"); K.move(it, y=l / 2 - 0.035); UNION
      - spring coils: for z in (-0.08, 0.0, 0.08): K.tube(name, radius_outer=0.035, radius_inner=0.025, depth=0.02, segments=8, axis="Z")
        moved to (0, l / 2 - 0.035, z); UNION   (back at +l/2)
    """
    w, l, h = bp["size"]

    # --- Main structural strut ---
    strut = K.box("metatarsal_strut", (0.12, 0.12, h), bevel=0.01, bevel_segments=1)

    # --- Front armour plate on the -Y face ---
    front_plate = K.box("metatarsal_plate",
                        (w, 0.03, h * 0.6),
                        bevel=0.008, bevel_segments=1)
    K.move(front_plate, y=-l / 2 + 0.015)
    K.boolean(strut, front_plate, op='UNION')

    # --- Damper rod on the +Y back face ---
    rod = K.cylinder("metatarsal_rod", radius=0.015, depth=h * 0.7,
                     segments=8, axis="Z")
    K.move(rod, y=l / 2 - 0.035)
    K.boolean(strut, rod, op='UNION')

    # --- Spring coils on the +Y back face ---
    spring_z_positions = (-0.08, 0.0, 0.08)
    for sz in spring_z_positions:
        coil = K.tube("metatarsal_coil",
                      radius_outer=0.035, radius_inner=0.025,
                      depth=0.02, segments=8, axis="Z")
        K.move(coil, x=0.0, y=l / 2 - 0.035, z=sz)
        K.boolean(strut, coil, op='UNION')

    return K.join("metatarsal_left", [strut])
# FACTORY:END metatarsal_left


# FACTORY:BEGIN foot_left
def build_foot_left(bp: PartSpec) -> Object:
    """Three-toed foot: central pad, three wedge toes splayed forward (-Y), a rear heel spur toward +Y.

    Input:  bp["size"] = [0.34, 0.6, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (0.2, 0.25, h * 0.8), bevel=0.015, bevel_segments=1); K.move(pad, z=-h * 0.1)
      - toe outline (x, y): (-0.045, 0.0), (0.045, 0.0), (0.02, -0.28), (-0.02, -0.28) -> K.profile(name, points, depth=h * 0.7, axis="Z")
        three toes: for a in (-35, 0, 35): copy, K.rotate(toe, z_deg=a), K.move(toe, y=-0.05, z=-h * 0.15); UNION   (splayed forward)
      - heel spur outline (x, y): (-0.04, 0.0), (0.04, 0.0), (0.0, 0.15) -> K.profile(name, points, depth=h * 0.6, axis="Z"); K.move(it, y=0.125, z=-h * 0.2); UNION
      - ankle boss = K.box(name, (0.12, 0.12, h * 0.25)); K.move(it, z=h / 2 - h * 0.125); UNION   (top at +h/2)
      - check K.dims: tune the outer toe angle (30-40 deg) so the width matches w
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Central pad
    pad = K.box(f"{name}_pad", (0.2, 0.25, h * 0.8), bevel=0.015, bevel_segments=1)
    K.move(pad, z=-h * 0.1)

    # Three wedge toes splayed forward; outer toes at +/-33 deg put their tips at x = +/-0.169
    toe_pts = [(-0.045, 0.0), (0.045, 0.0), (0.02, -0.28), (-0.02, -0.28)]
    toes = []
    for a in (-33, 0, 33):
        toe = K.profile(f"{name}_toe", toe_pts, depth=h * 0.7, axis="Z")
        K.rotate(toe, z_deg=a)
        K.move(toe, y=-0.05, z=-h * 0.15)
        toes.append(toe)

    # Rear heel spur toward +Y
    spur = K.profile(f"{name}_spur", [(-0.04, 0.0), (0.04, 0.0), (0.0, 0.15)], depth=h * 0.6, axis="Z")
    K.move(spur, y=0.125, z=-h * 0.2)

    # Ankle mounting boss on top
    boss = K.box(f"{name}_boss", (0.12, 0.12, h * 0.25))
    K.move(boss, z=h / 2 - h * 0.125)

    # Closed shells joined into one object
    return K.join(name, [pad, spur, boss] + toes)
# FACTORY:END foot_left


# FACTORY:BEGIN torso_frame
def build_torso_frame(bp: PartSpec) -> Object:
    """Spine frame behind the pilot: back plate, two vertical side rails, a shoulder yoke across the top.

    Input:  bp["size"] = [0.8, 0.45, 0.85] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - back plate = K.box(name, (w * 0.8, 0.08, h * 0.9), bevel=0.01, bevel_segments=1); K.move(it, z=-h * 0.05)
      - side rails: for sx in (-1, 1): rail = K.box(name, (0.08, l, h), bevel=0.01, bevel_segments=1); K.move(rail, x=sx * (w / 2 - 0.04))
        lightening holes: for z in (-0.25, 0.0, 0.22): K.cylinder(name, radius=0.06, depth=0.12, segments=10, axis="X") at (sx * (w / 2 - 0.04), 0, z); DIFFERENCE from the rail
        UNION each rail into the back plate
      - shoulder yoke = K.box(name, (w, 0.2, 0.12), bevel=0.02, bevel_segments=1); K.move(it, z=h / 2 - 0.06); UNION
    """
    w, l, h = bp["size"]

    # --- Back plate ---
    back_plate = K.box("torso_back_plate", (w * 0.8, 0.08, h * 0.9), bevel=0.01, bevel_segments=1)
    K.move(back_plate, z=-h * 0.05)

    # --- Side rails with lightening holes ---
    for sx in (-1, 1):
        rail_x = sx * (w / 2 - 0.04)
        side = "left" if sx == -1 else "right"

        rail = K.box(f"torso_rail_{side}", (0.08, l, h), bevel=0.01, bevel_segments=1)
        K.move(rail, x=rail_x)

        # Lightening holes through each rail
        for z_pos in (-0.25, 0.0, 0.22):
            hole = K.cylinder(
                f"torso_hole_{side}_{z_pos:.2f}",
                radius=0.06, depth=0.12, segments=10, axis="X",
            )
            K.move(hole, x=rail_x, y=0.0, z=z_pos)
            K.boolean(rail, hole, op="DIFFERENCE")

        # Union rail into back plate
        K.boolean(back_plate, rail, op="UNION")

    # --- Shoulder yoke ---
    yoke = K.box("torso_yoke", (w, 0.2, 0.12), bevel=0.02, bevel_segments=1)
    K.move(yoke, z=h / 2 - 0.06)
    K.boolean(back_plate, yoke, op="UNION")

    return K.join("torso_frame", [back_plate])
# FACTORY:END torso_frame


# FACTORY:BEGIN power_pack
def build_power_pack(bp: PartSpec) -> Object:
    """Backpack power unit: box with bevelled rear edges, two vent grilles on its rear (+Y) face, two exhaust stacks on top.

    Input:  bp["size"] = [0.75, 0.4, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h - 0.12), bevel=0.04, bevel_segments=2); K.move(body, z=-0.06)
      - vents on the rear (+Y) face: for sx in (-1, 1): cut = K.box(name, (0.25, 0.06, 0.3)); K.move(cut, x=sx * 0.18, y=l / 2, z=-0.08); K.boolean(body, cut)
        slats: s = K.box(name, (0.23, 0.03, 0.015)); K.rotate(s, x_deg=30); K.move(s, x=sx * 0.18, y=l / 2 - 0.02, z=-0.2);
        K.array(s, 6, (0, 0, 0.048)); UNION   (slats stay inside the recess)
      - exhaust stacks: for sx in (-1, 1): K.tube(name, radius_outer=0.05, radius_inner=0.035, depth=0.14, segments=10, axis="Z")
        moved to (sx * 0.2, 0.05, h / 2 - 0.07); UNION   (tops at +h/2, bases sunk into the body)
    """
    w, l, h = bp["size"]
    name = "power_pack"

    # Main body: box with bevelled rear edges, shifted down so top is at +h/2
    body = K.box(f"{name}_body", (w, l, h - 0.12), bevel=0.04, bevel_segments=2)
    K.move(body, z=-0.06)

    # Vent grilles on rear (+Y) face and their slats
    for sx in (-1, 1):
        # Recess cut (DIFFERENCE)
        cut = K.box(f"{name}_cut_{sx}", (0.25, 0.06, 0.3))
        K.move(cut, x=sx * 0.18, y=l / 2, z=-0.08)
        K.boolean(body, cut)

        # Slats inside the recess (UNION)
        s = K.box(f"{name}_slat_{sx}", (0.23, 0.03, 0.015))
        K.rotate(s, x_deg=30)
        K.move(s, x=sx * 0.18, y=l / 2 - 0.02, z=-0.2)
        s = K.array(s, 6, (0, 0, 0.048))
        K.boolean(body, s, op='UNION')

    # Exhaust stacks on top (UNION)
    for sx in (-1, 1):
        stack = K.tube(f"{name}_stack_{sx}", radius_outer=0.05, radius_inner=0.035,
                       depth=0.14, segments=10, axis="Z")
        K.move(stack, x=sx * 0.2, y=0.05, z=h / 2 - 0.07)
        K.boolean(body, stack, op='UNION')

    return K.join(name, [body])
# FACTORY:END power_pack


# FACTORY:BEGIN cockpit_cage
def build_cockpit_cage(bp: PartSpec) -> Object:
    """Open tubular roll cage around the seated pilot: floor plate with a footrest, four corner posts, two roof hoops and a top spine bar, open on all sides.

    Input:  bp["size"] = [0.95, 0.95, 1.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = 0.03 (tube radius); every tube K.cylinder(..., segments=8)
      - floor = K.box(name, (w, l, 0.04)); K.move(floor, z=-h / 2 + 0.02)
      - footrest = K.box(name, (w * 0.6, 0.12, 0.08)); K.move(it, y=-l / 2 + 0.15, z=-h / 2 + 0.08); UNION
      - four corner posts: for x in (+/-(w / 2 - r)) and y in (+/-(l / 2 - r)): K.cylinder(name, radius=r, depth=h - 0.05, axis="Z") at z=0.015; UNION
        (posts end 0.01 m below the roof so caps never sit on a tube's tangent)
      - roof frame: two bars along X K.cylinder(radius=r, depth=w - 0.02, axis="X") at y=+/-(l / 2 - r), z=h / 2 - r;
        two bars along Y K.cylinder(radius=r, depth=l - 0.02, axis="Y") at x=+/-(w / 2 - r), z=h / 2 - r; UNION all
      - top spine bar along Y at x=0, z=h / 2 - r (depth l - 0.02); UNION
      - waist rails: bars along Y at x=+/-(w / 2 - r), z=-0.1 (depth l - 0.02); UNION   (open front, back and sides otherwise)
    """
    w, l, h = bp["size"]
    r = 0.03
    seg = 8

    # Floor plate
    floor = K.box("cage_floor", (w, l, 0.04))
    K.move(floor, z=-h / 2 + 0.02)

    # Footrest
    footrest = K.box("cage_footrest", (w * 0.6, 0.12, 0.08))
    K.move(footrest, y=-l / 2 + 0.15, z=-h / 2 + 0.08)

    # Four corner posts
    half_w = w / 2 - r
    half_l = l / 2 - r
    posts = []
    for px in (+half_w, -half_w):
        for py in (+half_l, -half_l):
            post = K.cylinder(f"cage_post_{px:+.1f}_{py:+.1f}", r, h - 0.05, segments=seg, axis="Z")
            K.move(post, x=px, y=py, z=0.015)
            posts.append(post)

    # Roof frame - X bars
    roof_depth_x = w - 0.02
    roof_z = h / 2 - r
    roof_x = []
    for ry in (+half_l, -half_l):
        bar = K.cylinder(f"cage_roof_x_{ry:+.1f}", r, roof_depth_x, segments=seg, axis="X")
        K.move(bar, y=ry, z=roof_z)
        roof_x.append(bar)

    # Roof frame - Y bars
    roof_depth_y = l - 0.02
    roof_y = []
    for rx in (+half_w, -half_w):
        bar = K.cylinder(f"cage_roof_y_{rx:+.1f}", r, roof_depth_y, segments=seg, axis="Y")
        K.move(bar, x=rx, z=roof_z)
        roof_y.append(bar)

    # Top spine bar (Y axis, centered on X)
    spine = K.cylinder("cage_spine", r, roof_depth_y, segments=seg, axis="Y")
    K.move(spine, z=roof_z)

    # Waist rails (Y axis at x=±half_w, z=-0.1)
    waist_z = -0.1
    waist = []
    for rx in (+half_w, -half_w):
        bar = K.cylinder(f"cage_waist_{rx:+.1f}", r, roof_depth_y, segments=seg, axis="Y")
        K.move(bar, x=rx, z=waist_z)
        waist.append(bar)

    # Join everything
    all_objs = [floor, footrest] + posts + roof_x + roof_y + [spine] + waist
    return K.join("cockpit_cage", all_objs)
# FACTORY:END cockpit_cage


# FACTORY:BEGIN seat
def build_seat(bp: PartSpec) -> Object:
    """Pilot seat: seat pan, tall backrest against the frame, headrest, two side bolsters.

    Input:  bp["size"] = [0.5, 0.5, 0.8] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pan = K.box(name, (0.44, l, 0.1), bevel=0.02, bevel_segments=1); K.move(pan, z=-h / 2 + 0.05)   (bottom at -h/2)
      - backrest = K.box(name, (0.44, 0.08, 0.5), bevel=0.02, bevel_segments=1); K.move(it, y=l / 2 - 0.04, z=-h / 2 + 0.1 + 0.25); UNION
      - headrest = K.box(name, (0.24, 0.08, 0.14), bevel=0.02, bevel_segments=1); K.move(it, y=l / 2 - 0.04, z=h / 2 - 0.07); UNION   (top at +h/2)
      - headrest stem = K.box(name, (0.06, 0.04, 0.12)); K.move(it, y=l / 2 - 0.04, z=h / 2 - 0.17); UNION
      - side bolsters: for sx in (-1, 1): K.box(name, (0.03, l * 0.7, 0.12)) moved to (sx * (w / 2 - 0.015), -l * 0.1, -h / 2 + 0.16); UNION
    """
    w, l, h = bp["size"]
    n = "seat"

    # Seat pan - horizontal base
    pan = K.box(n, (0.44, l, 0.1), bevel=0.02, bevel_segments=1)
    K.move(pan, z=-h / 2 + 0.05)

    # Tall backrest against the frame
    backrest = K.box(n, (0.44, 0.08, 0.5), bevel=0.02, bevel_segments=1)
    K.move(backrest, y=l / 2 - 0.04, z=-h / 2 + 0.1 + 0.25)

    # Headrest at top
    headrest = K.box(n, (0.24, 0.08, 0.14), bevel=0.02, bevel_segments=1)
    K.move(headrest, y=l / 2 - 0.04, z=h / 2 - 0.07)

    # Headrest stem connecting headrest to backrest
    stem = K.box(n, (0.06, 0.04, 0.12))
    K.move(stem, y=l / 2 - 0.04, z=h / 2 - 0.17)

    # Side bolsters (left and right)
    bolsters = []
    for sx in (-1, 1):
        b = K.box(n, (0.03, l * 0.7, 0.12))
        K.move(b, sx * (w / 2 - 0.015), -l * 0.1, -h / 2 + 0.16)
        bolsters.append(b)

    # Union everything together
    result = K.join(n, [pan])
    for ob in [backrest, headrest, stem] + bolsters:
        result = K.boolean(result, ob, op='UNION')

    return result
# FACTORY:END seat


# FACTORY:BEGIN pilot
def build_pilot(bp: PartSpec) -> Object:
    """Seated pilot figure made of simple primitives: helmeted head, torso, arms reaching forward, thighs forward, shins down to the footrest.

    Input:  bp["size"] = [0.5, 0.65, 1.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zs = -h / 2 + 0.3 (seat surface); build every piece, then K.join(name, pieces) (no booleans needed)
      - pelvis = K.box(name, (0.34, 0.26, 0.16), bevel=0.03, bevel_segments=1) at (0, 0.19, zs + 0.08)
      - torso = K.box(name, (0.38, 0.22, 0.48), bevel=0.04, bevel_segments=1) at (0, 0.2, zs + 0.16 + 0.24)
      - neck = K.cylinder(name, radius=0.05, depth=0.06, segments=8, axis="Z") at (0, 0.2, zs + 0.67)
      - helmet = K.sphere(name, radius=0.12, segments=12, rings=8) at (0, 0.19, h / 2 - 0.12)   (top at +h/2)
      - visor = K.box(name, (0.16, 0.04, 0.06)) at (0, 0.08, h / 2 - 0.12)
      - upper arms: for sx in (-1, 1): K.cylinder(name, radius=0.045, depth=0.28, segments=8, axis="Z"); K.rotate(it, x_deg=-32) at (sx * 0.23, 0.125, zs + 0.5)
      - forearms: for sx in (-1, 1): K.cylinder(name, radius=0.04, depth=0.3, segments=8, axis="Y") at (sx * 0.24, -0.08, zs + 0.37)
      - hands: for sx in (-1, 1): K.box(name, (0.08, 0.1, 0.08)) at (sx * 0.24, -0.26, zs + 0.37)
      - thighs: for sx in (-1, 1): K.cylinder(name, radius=0.07, depth=0.42, segments=8, axis="Y") at (sx * 0.1, 0.0, zs + 0.07)
      - shins: for sx in (-1, 1): K.cylinder(name, radius=0.055, depth=0.24, segments=8, axis="Z") at (sx * 0.1, -0.2, -h / 2 + 0.2)
      - boots: for sx in (-1, 1): K.box(name, (0.1, 0.2, 0.08), bevel=0.02, bevel_segments=1) at (sx * 0.1, -0.225, -h / 2 + 0.04)   (soles at -h/2)
      - check K.dims against bp["size"]; nudge arm/hand/boot positions so the figure fills the bbox within 5 %
    """
    w, l, h = bp["size"]
    name = "pilot"
    zs = -h / 2 + 0.3  # seat surface Z

    pieces = []

    # --- Core body (spine) ---
    # Pelvis / seat contact area
    pelvis = K.box(f"{name}_pelvis", (0.34, 0.26, 0.16), bevel=0.03, bevel_segments=1)
    K.move(pelvis, 0, 0.19, zs + 0.08)
    pieces.append(pelvis)

    # Torso (chest/abdomen)
    torso = K.box(f"{name}_torso", (0.38, 0.22, 0.48), bevel=0.04, bevel_segments=1)
    K.move(torso, 0, 0.2, zs + 0.16 + 0.24)
    pieces.append(torso)

    # Neck
    neck = K.cylinder(f"{name}_neck", radius=0.05, depth=0.06, segments=8, axis="Z")
    K.move(neck, 0, 0.2, zs + 0.67)
    pieces.append(neck)

    # --- Head ---
    # Helmet (sphere, top at +h/2)
    helmet = K.sphere(f"{name}_helmet", radius=0.12, segments=12, rings=8)
    K.move(helmet, 0, 0.19, h / 2 - 0.12)
    pieces.append(helmet)

    # Visor (front of helmet, facing -Y)
    visor = K.box(f"{name}_visor", (0.16, 0.04, 0.06))
    K.move(visor, 0, 0.08, h / 2 - 0.12)
    pieces.append(visor)

    # --- Arms ---
    # Upper arms: cylinders along Z, tilted forward 32° about X
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        upper_arm = K.cylinder(f"{name}_upper_arm_{side}", radius=0.045, depth=0.28, segments=8, axis="Z")
        K.rotate(upper_arm, x_deg=-32)
        K.move(upper_arm, sx * 0.21, 0.125, zs + 0.5)
        pieces.append(upper_arm)

    # Forearms: cylinders along Y, reaching forward (-Y)
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        forearm = K.cylinder(f"{name}_forearm_{side}", radius=0.04, depth=0.3, segments=8, axis="Y")
        K.move(forearm, sx * 0.22, -0.08, zs + 0.37)
        pieces.append(forearm)

    # Hands: small boxes at end of forearms
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        hand = K.box(f"{name}_hand_{side}", (0.08, 0.1, 0.08))
        K.move(hand, sx * 0.22, -0.26, zs + 0.37)
        pieces.append(hand)

    # --- Legs ---
    # Thighs: cylinders along Y, extending forward from pelvis
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        thigh = K.cylinder(f"{name}_thigh_{side}", radius=0.07, depth=0.42, segments=8, axis="Y")
        K.move(thigh, sx * 0.1, 0.0, zs + 0.07)
        pieces.append(thigh)

    # Shins: cylinders along Z, extending down to footrest
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        shin = K.cylinder(f"{name}_shin_{side}", radius=0.055, depth=0.24, segments=8, axis="Z")
        K.move(shin, sx * 0.1, -0.2, -h / 2 + 0.2)
        pieces.append(shin)

    # Boots: boxes with soles at -h/2
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        boot = K.box(f"{name}_boot_{side}", (0.1, 0.2, 0.08), bevel=0.02, bevel_segments=1)
        K.move(boot, sx * 0.1, -0.225, -h / 2 + 0.04)
        pieces.append(boot)

    # Join everything into one object
    return K.join(name, pieces)
# FACTORY:END pilot


# FACTORY:BEGIN control_bar
def build_control_bar(bp: PartSpec) -> Object:
    """Control bar across the cage front at hand height: round bar between the cage sides with two upright grips.

    Input:  bp["size"] = [0.85, 0.2, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 320 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - bar = K.cylinder(name, radius=0.025, depth=w - 0.06, segments=8, axis="X"); K.move(bar, z=-0.06)
      - side brackets: for sx in (-1, 1): K.box(name, (0.04, l, 0.12)) moved to (sx * (w / 2 - 0.02), 0, -h / 2 + 0.06); UNION
      - grips: for sx in (-1, 1): K.cylinder(name, radius=0.022, depth=0.17, segments=8, axis="Z") moved to (sx * 0.24, 0, h / 2 - 0.085); UNION   (tops at +h/2)
      - grip buttons: for sx in (-1, 1): K.box(name, (0.03, 0.03, 0.02)) moved to (sx * 0.24, -0.025, h / 2 - 0.03); UNION
    """
    w, l, h = bp["size"]

    # Main horizontal round bar
    bar = K.cylinder("cb_bar", radius=0.025, depth=w - 0.06, segments=8, axis="X")
    K.move(bar, z=-0.06)

    # Side brackets (left and right)
    for sx in (-1, 1):
        bracket = K.box(f"cb_bracket_{sx}", (0.04, l, 0.12))
        K.move(bracket, sx * (w / 2 - 0.02), 0, -h / 2 + 0.06)
        K.boolean(bar, bracket, op='UNION')

    # Upright grips (Z-axis cylinders)
    for sx in (-1, 1):
        grip = K.cylinder(f"cb_grip_{sx}", radius=0.022, depth=0.17, segments=8, axis="Z")
        K.move(grip, sx * 0.24, 0, h / 2 - 0.085)
        K.boolean(bar, grip, op='UNION')

    # Grip buttons on the grips
    for sx in (-1, 1):
        btn = K.box(f"cb_button_{sx}", (0.03, 0.03, 0.02))
        K.move(btn, sx * 0.24, -0.025, h / 2 - 0.03)
        K.boolean(bar, btn, op='UNION')

    K.center(bar)
    return bar
# FACTORY:END control_bar


# FACTORY:BEGIN sensor_head
def build_sensor_head(bp: PartSpec) -> Object:
    """Sensor head on the cage roof: bevelled box with two round lens recesses on its front (-Y) face and a mounting foot.

    Input:  bp["size"] = [0.3, 0.2, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.02, h - 0.04), bevel=0.015, bevel_segments=1); K.move(body, y=0.01, z=0.02)
      - lens recesses: for x in (-0.07, 0.07): cut = K.cylinder(name, radius=0.035, depth=0.04, segments=12, axis="Y"); K.move(cut, x=x, y=-l / 2 + 0.02, z=0.02); K.boolean(body, cut)
      - bezels: for x in (-0.07, 0.07): K.tube(name, radius_outer=0.045, radius_inner=0.035, depth=0.02, segments=12, axis="Y") moved to (x, -l / 2 + 0.01, 0.02); UNION   (front at -l/2)
      - foot = K.box(name, (0.1, 0.1, 0.04)); K.move(foot, z=-h / 2 + 0.02); UNION   (bottom at -h/2)
    """
    w, l, h = bp["size"]
    name = "sensor_head"

    # Main body - box with slight bevel, slightly inset from full size
    body = K.box(name, (w, l - 0.02, h - 0.04), bevel=0.008, bevel_segments=1)
    K.move(body, y=0.01, z=0.02)

    # Lens recesses: cut two cylinders into the front (-Y) face
    for x in (-0.07, 0.07):
        cut = K.cylinder(name, radius=0.035, depth=0.04, segments=8, axis="Y")
        K.move(cut, x=x, y=-l / 2 + 0.02, z=0.02)
        K.boolean(body, cut)

    # Bezels: create ring by adding solid disc then cutting inner part
    for x in (-0.07, 0.07):
        # Add solid disc
        bezel_base = K.cylinder(name, radius=0.045, depth=0.02, segments=8, axis="Y")
        K.move(bezel_base, x=x, y=-l / 2 + 0.01, z=0.02)
        K.boolean(body, bezel_base, op='UNION')
        # Cut inner part to form ring
        inner_cut = K.cylinder(name, radius=0.034, depth=0.03, segments=8, axis="Y")
        K.move(inner_cut, x=x, y=-l / 2 + 0.01, z=0.02)
        K.boolean(body, inner_cut)

    # Mounting foot: box at the bottom
    foot = K.box(name, (0.1, 0.1, 0.04))
    K.move(foot, z=-h / 2 + 0.015)
    K.boolean(body, foot, op='UNION')

    return body
# FACTORY:END sensor_head


# FACTORY:BEGIN shoulder_left
def build_shoulder_left(bp: PartSpec) -> Object:
    """Shoulder pauldron: bevelled armour shell sloping down toward the outer (+X) side, a joint drum underneath turning about X.

    Input:  bp["size"] = [0.32, 0.42, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2, h / 2
      - shell outline (x, z), front view: (-hx, -0.02), (-hx, hz - 0.06), (-hx + 0.08, hz), (hx - 0.1, hz - 0.04), (hx, hz - 0.14), (hx, -0.04)
        -> K.profile(name, points, depth=l, axis="Y")   (slopes down toward the outer +X side)
      - K.bevel_edges(shell, 0.015, segments=1)
      - joint drum = K.cylinder(name, radius=0.1, depth=0.2, segments=16, axis="X"); K.move(it, x=-0.02, z=-hz + 0.1); UNION   (bottom at -h/2)
      - edge lip = K.box(name, (0.04, l, 0.05)) at (hx - 0.02, 0, -0.065); UNION   (a thicker rim along the outer lower edge)
    """
    w, l, h = bp["size"]
    name = "shoulder_left"
    hx = w / 2
    hz = h / 2

    # --- Armour shell: profile extruded along Y ---
    # Shell outline in (x, z) for front view, extruded along Y (depth = l)
    shell_points = [
        (-hx, -0.02),
        (-hx, hz - 0.06),
        (-hx + 0.08, hz),
        (hx - 0.1, hz - 0.04),
        (hx, hz - 0.14),
        (hx, -0.04),
    ]
    shell = K.profile(f"{name}_shell", shell_points, depth=l, axis="Y")

    # Bevel the edges for a smoother armour look
    K.bevel_edges(shell, 0.015, segments=1)

    # --- Joint drum underneath: cylinder along X axis ---
    # Positioned so its bottom aligns with -h/2
    drum = K.cylinder(f"{name}_drum", radius=0.1, depth=0.2, segments=16, axis="X")
    K.move(drum, x=-0.02, z=-hz + 0.1)
    K.boolean(shell, drum, op='UNION')

    # --- Edge lip: thicker rim along the outer lower edge ---
    lip = K.box(f"{name}_lip", (0.04, l, 0.05))
    K.move(lip, x=hx - 0.02, y=0.0, z=-0.065)
    K.boolean(shell, lip, op='UNION')

    return K.join(name, [shell])
# FACTORY:END shoulder_left


# FACTORY:BEGIN upper_arm_left
def build_upper_arm_left(bp: PartSpec) -> Object:
    """Upper arm strut hanging down: box strut with a bolted armour plate on its outer (+X) face.

    Input:  bp["size"] = [0.18, 0.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - strut = K.box(name, (0.12, 0.14, h), bevel=0.01, bevel_segments=1)
      - outer plate = K.box(name, (0.03, l, h * 0.65), bevel=0.008, bevel_segments=1); K.move(it, x=w / 2 - 0.025); UNION
      - plate bolts: for (y, z) in ((-0.06, 0.12), (0.06, 0.12), (-0.06, -0.12), (0.06, -0.12)): K.cylinder(name, radius=0.012, depth=0.015, segments=6, axis="X")
        moved to (w / 2 - 0.0075, y, z); UNION   (heads end at x = +w/2)
      - inner cable conduit = K.cylinder(name, radius=0.02, depth=h * 0.7, segments=8, axis="Z"); K.move(it, x=-w / 2 + 0.02); UNION
    """
    w, l, h = bp["size"]
    name = "upper_arm_left"

    # --- Main structural strut (box, built upright along Z) ---
    strut = K.box(f"{name}_strut", (0.12, 0.14, h), bevel=0.01, bevel_segments=1)

    # --- Outer armour plate on the +X face ---
    plate = K.box(f"{name}_plate", (0.03, l, h * 0.65), bevel=0.008, bevel_segments=1)
    K.move(plate, x=w / 2 - 0.025)
    K.boolean(strut, plate, op='UNION')

    # --- Plate bolts on the outer face ---
    bolt_positions = [(-0.06, 0.12), (0.06, 0.12), (-0.06, -0.12), (0.06, -0.12)]
    for by, bz in bolt_positions:
        bolt = K.cylinder(f"{name}_bolt", radius=0.012, depth=0.015, segments=6, axis="X")
        K.move(bolt, x=w / 2 - 0.0075, y=by, z=bz)
        K.boolean(strut, bolt, op='UNION')

    # --- Inner cable conduit on the -X face ---
    conduit = K.cylinder(f"{name}_conduit", radius=0.02, depth=h * 0.7, segments=8, axis="Z")
    K.move(conduit, x=-w / 2 + 0.02)
    K.boolean(strut, conduit, op='UNION')

    return K.join(name, [strut])
# FACTORY:END upper_arm_left


# FACTORY:BEGIN elbow_joint_left
def build_elbow_joint_left(bp: PartSpec) -> Object:
    """Elbow joint turning about X: cylinder with bolted caps on both ends.

    Input:  bp["size"] = [0.24, 0.18, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.04, segments=16, axis="X")
      - caps: for sx in (-1, 1): K.cylinder(name, radius=0.06, depth=0.02, segments=12, axis="X") moved to x = sx * (w / 2 - 0.01); UNION   (ends at +/- w/2)
    """
    w, l, h = bp["size"]
    r = h / 2.0

    # Main drum cylinder along X axis
    drum = K.cylinder("elbow_drum", radius=r, depth=w - 0.04, segments=16, axis="X")

    # Bolted caps on both ends
    cap_objs = []
    for sx in (-1, 1):
        cap = K.cylinder("elbow_cap", radius=0.06, depth=0.02, segments=12, axis="X")
        K.move(cap, x=sx * (w / 2.0 - 0.01))
        cap_objs.append(cap)

    # Union all together
    joint = K.join("elbow_joint_left", [drum] + cap_objs)

    K.shade_auto(joint)
    return joint
# FACTORY:END elbow_joint_left


# FACTORY:BEGIN forearm_left
def build_forearm_left(bp: PartSpec) -> Object:
    """Forearm built upright along Z (the blueprint tilts it forward): armoured box wider at the wrist end (-Z), a piston along its inner (-X) face.

    Input:  bp["size"] = [0.2, 0.22, 0.48] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: elbow end at +Z, wrist end at -Z)
      - body = K.box(name, (0.16, 0.18, h), bevel=0.015, bevel_segments=1); K.taper(body, axis="Z", factor=0.8)   (narrower at the elbow)
      - wrist cuff = K.box(name, (w, l, 0.06), bevel=0.01, bevel_segments=1); K.move(it, z=-h / 2 + 0.03); UNION   (fills the bbox in x and y)
      - outer plate = K.box(name, (0.02, 0.16, h * 0.55)); K.move(it, x=w / 2 - 0.01, z=-0.03); UNION
      - inner piston: rod = K.cylinder(name, radius=0.018, depth=h * 0.6, segments=8, axis="Z"); sleeve = K.cylinder(name, radius=0.025, depth=h * 0.3, segments=8, axis="Z");
        move both to x=-w / 2 + 0.025 (sleeve z=+h * 0.12); UNION both
    """
    w, l, h = bp["size"]

    # --- main body: tapered box, wider at wrist (-Z), narrower at elbow (+Z) ---
    body = K.box("forearm_left_body", (0.16, 0.18, h), bevel=0.015, bevel_segments=1)
    K.taper(body, axis="Z", factor=0.8)

    # --- wrist cuff: fills the full x/y extent at the wrist end ---
    wrist_cuff = K.box("forearm_left_wrist", (w, l, 0.06), bevel=0.01, bevel_segments=1)
    K.move(wrist_cuff, z=-h / 2 + 0.03)

    # --- outer armor plate on the +X (outer) face ---
    outer_plate = K.box("forearm_left_plate", (0.02, 0.16, h * 0.55))
    K.move(outer_plate, x=w / 2 - 0.01, z=-0.03)

    # --- inner piston assembly on the -X (inner) face ---
    rod = K.cylinder("forearm_left_rod", radius=0.018, depth=h * 0.6, segments=8, axis="Z")
    K.move(rod, x=-w / 2 + 0.025)

    sleeve = K.cylinder("forearm_left_sleeve", radius=0.025, depth=h * 0.3, segments=8, axis="Z")
    K.move(sleeve, x=-w / 2 + 0.025, z=h * 0.12)

    # --- union everything into one object ---
    return K.join("forearm_left", [body, wrist_cuff, outer_plate, rod, sleeve])
# FACTORY:END forearm_left


# FACTORY:BEGIN hand_left
def build_hand_left(bp: PartSpec) -> Object:
    """Three-finger claw pointing forward (-Y): palm block, two jointed fingers on top and an opposed thumb below, all angled slightly inward.

    Input:  bp["size"] = [0.2, 0.25, 0.22] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - cuff = K.box(name, (w, 0.04, h), bevel=0.02, bevel_segments=1); K.move(cuff, y=l / 2 - 0.02)   (rounded square wrist cuff, back at +l/2)
      - palm = K.box(name, (0.14, 0.1, 0.12), bevel=0.01, bevel_segments=1); K.move(palm, y=l / 2 - 0.09); UNION
      - two fingers on top: for x in (-0.04, 0.04): seg1 = K.box(name, (0.035, 0.08, 0.04)) at (x, 0.0, 0.05);
        seg2 = K.box(name, (0.03, 0.07, 0.035)); K.rotate(seg2, x_deg=20) (tip curls down); K.move(seg2, x=x, y=-0.07, z=0.035); UNION both
      - thumb below: t = K.box(name, (0.04, 0.12, 0.04)); K.rotate(t, x_deg=-15) (tip curls up); K.move(t, y=-0.03, z=-0.06); UNION
      - check K.dims: the fingertip must reach y = -l/2; shift the finger segments along y if short
    """
    w, l, h = bp["size"]

    # Wrist cuff - rounded square at the back (+Y side)
    cuff = K.box("hand_left_cuff", (w, 0.04, h), bevel=0.02, bevel_segments=1)
    K.move(cuff, y=l / 2 - 0.02)

    # Palm block
    palm = K.box("hand_left_palm", (0.14, 0.1, 0.12), bevel=0.01, bevel_segments=1)
    K.move(palm, y=l / 2 - 0.09)

    # Two fingers on top, each with two segments
    finger_parts = []
    for x in (-0.04, 0.04):
        seg1 = K.box("hand_left_finger_seg1", (0.035, 0.08, 0.04))
        K.move(seg1, x=x, y=0.0, z=0.05)

        seg2 = K.box("hand_left_finger_seg2", (0.03, 0.07, 0.035))
        K.rotate(seg2, x_deg=20)
        K.move(seg2, x=x, y=-0.07, z=0.035)

        finger_parts.append(seg1)
        finger_parts.append(seg2)

    # Opposed thumb below
    thumb = K.box("hand_left_thumb", (0.04, 0.12, 0.04))
    K.rotate(thumb, x_deg=-15)
    K.move(thumb, y=-0.03, z=-0.06)

    # Boolean union all parts to avoid degenerate faces from overlapping bevels
    result = cuff
    for part in [palm] + finger_parts + [thumb]:
        result = K.boolean(result, part, op='UNION', solver='EXACT')

    # Fit to target size
    K.fit(result, bp["size"])

    # Smooth shading for mechanical look
    K.shade_auto(result, angle_deg=30)

    return result
# FACTORY:END hand_left


# FACTORY:BEGIN launcher_mount
def build_launcher_mount(bp: PartSpec) -> Object:
    """Launcher swivel mount: short round turntable on a small base block.

    Input:  bp["size"] = [0.2, 0.25, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.05), bevel=0.008, bevel_segments=1); K.move(base, z=-h / 2 + 0.025)
      - turntable = K.cylinder(name, radius=0.09, depth=0.075, segments=16, axis="Z"); K.move(it, z=h / 2 - 0.0375); UNION
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Base block: rectangular plate at the bottom
    base = K.box(f"{name}_base", (w, l, 0.05), bevel=0.008, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.025)

    # Turntable: cylindrical platform on top
    turntable = K.cylinder(f"{name}_turntable", radius=0.09, depth=0.075, segments=16, axis="Z")
    K.move(turntable, z=h / 2 - 0.0375)

    # Join into single object
    return K.join(name, [base, turntable])
# FACTORY:END launcher_mount


# FACTORY:BEGIN launcher_pod
def build_launcher_pod(bp: PartSpec) -> Object:
    """Missile pod on the right shoulder: bevelled box with a 2x3 grid of round tube openings on its front (-Y) face, a side rail on its outer (-X) face and two exhaust ports on its rear (+Y) face.

    Input:  bp["size"] = [0.36, 0.7, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; cx = 0.015 (centre of the box body in x)
      - body = K.box(name, (w - 0.03, l, h), bevel=0.02, bevel_segments=1); K.move(body, x=cx)   (rail side is -X)
      - tube openings on the front (-Y) face: for x in (cx - 0.1, cx, cx + 0.1) and z in (-0.065, 0.065):
        cut = K.cylinder(name, radius=0.045, depth=0.2, segments=12, axis="Y"); K.move(cut, x=x, y=-l / 2, z=z); K.boolean(body, cut)   (0.1 m deep)
      - side rail on the outer (-X) face: K.box(name, (0.03, l * 0.8, 0.05)) moved to (-w / 2 + 0.015, 0, 0); UNION
      - rear exhaust ports: for x in (cx - 0.08, cx + 0.08): K.cylinder(name, radius=0.04, depth=0.06, segments=12, axis="Y") at (x, l / 2, 0); DIFFERENCE
    """
    w, l, h = bp["size"]
    cx = 0.015

    # Main body: bevelled box, offset in x to leave room for side rail
    body = K.box("launcher_pod_body", (w - 0.03, l, h), bevel=0.02, bevel_segments=1)
    K.move(body, x=cx)

    # Tube openings on the front (-Y) face: 3x2 grid
    tube_xs = [cx - 0.1, cx, cx + 0.1]
    tube_zs = [-0.065, 0.065]
    for tx in tube_xs:
        for tz in tube_zs:
            cut = K.cylinder("tube_cut", radius=0.045, depth=0.2, segments=12, axis="Y")
            K.move(cut, x=tx, y=-l / 2, z=tz)
            K.boolean(body, cut)

    # Side rail on the outer (-X) face: UNION
    rail = K.box("side_rail", (0.03, l * 0.8, 0.05))
    K.move(rail, x=-w / 2 + 0.015, y=0, z=0)
    K.boolean(body, rail, op='UNION')

    # Rear exhaust ports on the +Y face: DIFFERENCE
    exhaust_xs = [cx - 0.08, cx + 0.08]
    for ex in exhaust_xs:
        exhaust = K.cylinder("exhaust_cut", radius=0.04, depth=0.06, segments=12, axis="Y")
        K.move(exhaust, x=ex, y=l / 2, z=0)
        K.boolean(body, exhaust)

    # Join everything into one object and shade
    result = K.join("launcher_pod", [body])
    K.shade_auto(result)
    return result
# FACTORY:END launcher_pod
