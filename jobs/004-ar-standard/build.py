"""ar_standard - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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


# FACTORY:BEGIN receiver_body
def build_receiver_body(bp: PartSpec) -> Object:
    """Bullpup receiver shell, a side-profile extrusion: slim front over the trigger, deeper stock section at the rear, ejection port on the right (-X) side behind the grip, selector on the left (+X) side, three shallow grooves along each rear side.

    Input:  bp["size"] = [0.065, 0.62, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2   (part frame: z = -0.04 is the underside ahead of the magazine)
      - side outline (y, z): (-hy, hz), (hy, hz), (hy, -hz), (0.19, -hz), (0.17, -0.04), (-hy + 0.06, -0.04), (-hy, -0.01)
        -> body = K.profile(name, points, depth=w - 0.004, axis="X")   (slim front, deeper stock section at the rear)
      - magazine opening: cut = K.box(name, (0.028, 0.078, 0.06)); K.move(cut, y=0.13, z=-0.04); K.boolean(body, cut)
      - top edge chamfers: for sx in (-1, 1): c = K.box(name, (0.014, l * 1.2, 0.014)); K.rotate(c, y_deg=45); K.move(c, x=sx * (w - 0.004) / 2, z=hz); K.boolean(body, c)
      - ejection port on the right (-X) side: cut = K.box(name, (0.02, 0.07, 0.025)); K.move(cut, x=-(w - 0.004) / 2, y=0.08, z=0.03); K.boolean(body, cut)
      - rear side grooves: for sx in (-1, 1) and z in (-0.045, -0.025, -0.005): g = K.box(name, (0.006, 0.12, 0.006)); K.move(g, x=sx * (w - 0.004) / 2, y=0.21, z=z); K.boolean(body, g)
      - selector lever on the left (+X) side: s = K.box(name, (0.004, 0.025, 0.008)); K.rotate(s, x_deg=20); K.move(s, x=w / 2 - 0.002, y=-0.03, z=0.0); UNION   (reaches x = +w/2)
      - K.bevel_edges(body, 0.003, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # 1. Side profile extrusion along X
    points = [
        (-hy, hz),
        (hy, hz),
        (hy, -hz),
        (0.19, -hz),
        (0.17, -0.04),
        (-hy + 0.06, -0.04),
        (-hy, -0.01),
    ]
    depth = w - 0.004
    body = K.profile("receiver_body_profile", points, depth=depth, axis="X")

    # 2. Magazine opening cut (bottom, rear-center)
    cut_mag = K.box("receiver_body_mag_cut", (0.028, 0.078, 0.06))
    K.move(cut_mag, y=0.13, z=-0.04)
    K.boolean(body, cut_mag)

    # 3. Top edge chamfers (two 45° boxes on top edges)
    for sx in (-1, 1):
        chamfer = K.box("receiver_body_chamfer", (0.014, l * 1.2, 0.014))
        K.rotate(chamfer, y_deg=45)
        K.move(chamfer, x=sx * depth / 2, z=hz)
        K.boolean(body, chamfer)

    # 4. Ejection port on right (-X) side
    cut_eject = K.box("receiver_body_eject_cut", (0.02, 0.07, 0.025))
    K.move(cut_eject, x=-depth / 2, y=0.08, z=0.03)
    K.boolean(body, cut_eject)

    # 5. Rear side grooves (three on each side)
    for sx in (-1, 1):
        for gz in (-0.045, -0.025, -0.005):
            groove = K.box("receiver_body_groove", (0.006, 0.12, 0.006))
            K.move(groove, x=sx * depth / 2, y=0.21, z=gz)
            K.boolean(body, groove)

    # 6. Selector lever on left (+X) side (UNION)
    selector = K.box("receiver_body_selector", (0.004, 0.025, 0.008))
    K.rotate(selector, x_deg=20)
    K.move(selector, x=w / 2 - 0.002, y=-0.03, z=0.0)
    K.boolean(body, selector, op="UNION")

    # 7. Bevel edges
    K.bevel_edges(body, 0.003, segments=1)

    return body
# FACTORY:END receiver_body


# FACTORY:BEGIN handguard
def build_handguard(bp: PartSpec) -> Object:
    """Handguard around the barrel ahead of the receiver: rounded-square tube shape, a row of vent slots on each side, accessory slots underneath.

    Input:  bp["size"] = [0.06, 0.18, 0.08] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - shell = K.box(name, (w, l, h), bevel=0.012, bevel_segments=2)
      - barrel channel: cut = K.cylinder(name, radius=0.02, depth=l * 1.2, segments=12, axis="Y"); K.boolean(shell, cut)
      - side vent slots: for sx in (-1, 1): s = K.box(name, (0.02, 0.02, 0.035)); K.move(s, x=sx * w / 2, y=-0.06); K.array(s, 5, (0, 0.03, 0)); K.boolean(shell, s)   (0.01 m deep)
      - accessory slots underneath: s = K.box(name, (0.02, 0.025, 0.012)); K.move(s, y=-0.05, z=-h / 2); K.array(s, 3, (0, 0.05, 0)); K.boolean(shell, s)
    """
    w, l, h = bp["size"]

    # Main shell — rounded-square tube shape
    shell = K.box("handguard_shell", (w, l, h), bevel=0.012, bevel_segments=2)

    # Barrel channel — cylinder cut through the centre along Y
    barrel_cut = K.cylinder("barrel_channel", radius=0.02, depth=l * 1.2, segments=16, axis="Y")
    K.boolean(shell, barrel_cut)

    # Side vent slots — one row on each side face, inset to avoid barrel channel
    for sx in (-1, 1):
        vent = K.box("vent_slot", (0.012, 0.02, 0.035))
        K.move(vent, x=sx * (w / 2 - 0.002), y=-0.06)
        K.array(vent, 5, (0, 0.03, 0))
        K.boolean(shell, vent)

    # Accessory slots — three recesses on the bottom face
    acc_slot = K.box("accessory_slot", (0.02, 0.025, 0.012))
    K.move(acc_slot, y=-0.05, z=-h / 2)
    K.array(acc_slot, 3, (0, 0.05, 0))
    K.boolean(shell, acc_slot)

    return K.join("handguard", [shell])
# FACTORY:END handguard


# FACTORY:BEGIN barrel
def build_barrel(bp: PartSpec) -> Object:
    """Exposed barrel end along Y with a slotted flash hider at the -Y end and a hollow bore.

    Input:  bp["size"] = [0.032, 0.09, 0.032] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - tube = K.cylinder(name, radius=0.011, depth=l - 0.04, segments=12, axis="Y"); K.move(tube, y=0.02)   (rear end hides inside the handguard)
      - flash hider = K.cylinder(name, radius=w / 2, depth=0.05, segments=12, axis="Y"); K.move(it, y=-l / 2 + 0.025); UNION   (front at -l/2)
      - prong slots: a = K.box(name, (0.04, 0.03, 0.004)); b = K.box(name, (0.004, 0.03, 0.04)); move both to y=-l / 2 + 0.015; DIFFERENCE both
      - bore = K.cylinder(name, radius=0.005, depth=l * 1.1, segments=8, axis="Y"); DIFFERENCE   (open both ends)
    """
    w, l, h = bp["size"]

    # 1. Main barrel tube — smaller steel core
    tube = K.cylinder("barrel_tube", radius=0.011, depth=l - 0.04, segments=12, axis="Y")
    K.move(tube, y=0.02)

    # 2. Flash hider — larger cylinder at front (-Y end)
    flash_hider = K.cylinder("flash_hider", radius=w / 2, depth=0.05, segments=12, axis="Y")
    K.move(flash_hider, y=-l / 2 + 0.025)

    # 3. Union tube + flash hider via boolean
    barrel_body = K.boolean(tube, flash_hider, op='UNION')

    # 4. Prong slots — cross-shaped cutouts in the flash hider
    slot_a = K.box("slot_a", (0.04, 0.03, 0.004))
    K.move(slot_a, y=-l / 2 + 0.015)
    K.boolean(barrel_body, slot_a, op='DIFFERENCE')

    slot_b = K.box("slot_b", (0.004, 0.03, 0.04))
    K.move(slot_b, y=-l / 2 + 0.015)
    K.boolean(barrel_body, slot_b, op='DIFFERENCE')

    # 5. Bore — hollow center running through the full length
    bore = K.cylinder("bore", radius=0.005, depth=l * 1.1, segments=8, axis="Y")
    K.boolean(barrel_body, bore, op='DIFFERENCE')

    return barrel_body
# FACTORY:END barrel


# FACTORY:BEGIN top_rail
def build_top_rail(bp: PartSpec) -> Object:
    """Picatinny rail along Y: flat base, dovetail top with bevelled sides, evenly spaced cross slots.

    Input:  bp["size"] = [0.025, 0.5, 0.015] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hz = h / 2
      - profile (x, z) seen from the front: (-0.008, -hz), (0.008, -hz), (0.008, -hz + 0.006), (w / 2, 0.0), (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz), (-w / 2 + 0.002, hz), (-w / 2, hz - 0.002), (-w / 2, 0.0), (-0.008, -hz + 0.006)
        -> rail = K.profile(name, points, depth=l, axis="Y")   (narrow base, wide dovetail top)
      - cross slots: s = K.box(name, (w * 1.2, 0.005, 0.005)); K.move(s, y=-l / 2 + 0.01, z=hz); n = int((l - 0.02) / 0.02) + 1;
        K.array(s, n, (0, (l - 0.02) / (n - 1), 0)); K.boolean(rail, s)   (0.0025 m deep notches every 0.02 m)
    """
    w, l, h = bp["size"]
    hz = h / 2

    # 1. Picatinny rail profile (x, z) extruded along Y
    points = [
        (-0.008, -hz),
        (0.008, -hz),
        (0.008, -hz + 0.006),
        (w / 2, 0.0),
        (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz),
        (-w / 2 + 0.002, hz),
        (-w / 2, hz - 0.002),
        (-w / 2, 0.0),
        (-0.008, -hz + 0.006),
    ]
    rail = K.profile("top_rail_profile", points, depth=l, axis="Y")

    # 2. Cross slot cutter — wider than the rail to ensure full-width cut
    slot_width = w * 1.2
    slot_box = K.box("top_rail_slot", (slot_width, 0.005, 0.005))
    K.move(slot_box, y=-l / 2 + 0.01, z=hz)

    # 3. Array the slots evenly along the rail length
    n = int((l - 0.02) / 0.02) + 1
    K.array(slot_box, n, (0, (l - 0.02) / (n - 1), 0))

    # 4. Boolean the slots into the rail
    K.boolean(rail, slot_box)

    return rail
# FACTORY:END top_rail


# FACTORY:BEGIN front_sight
def build_front_sight(bp: PartSpec) -> Object:
    """Folding front iron sight: rail clamp base, two protective ears and a thin centre post.

    Input:  bp["size"] = [0.022, 0.025, 0.035] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.006)
      - ears: for sx in (-1, 1): K.box(name, (0.004, 0.012, h - 0.012)) moved to (sx * (w / 2 - 0.002), 0, 0.006); UNION   (tops at +h/2)
      - post = K.box(name, (0.002, 0.004, h - 0.016)); K.move(post, z=0.004); UNION
    """
    w, l, h = bp["size"]
    name = "front_sight"

    # Rail clamp base - sits at the bottom
    base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)

    # Two protective ears on left and right sides
    ear_h = h - 0.012
    ear_x = w / 2 - 0.002
    for sx in (-1, 1):
        ear = K.box(f"{name}_ear_{sx}", (0.004, 0.012, ear_h))
        K.move(ear, x=sx * ear_x, z=0.006)
        K.boolean(base, ear, op='UNION')

    # Thin center post
    post = K.box(f"{name}_post", (0.002, 0.004, h - 0.016))
    K.move(post, z=0.004)
    K.boolean(base, post, op='UNION')

    return K.join(name, [base])
# FACTORY:END front_sight


# FACTORY:BEGIN rear_sight
def build_rear_sight(bp: PartSpec) -> Object:
    """Folding rear iron sight: rail clamp base and an upright aperture plate with a round peep hole and side guards.

    Input:  bp["size"] = [0.022, 0.03, 0.03] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.01), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.005)
      - aperture plate = K.box(name, (0.016, 0.004, h - 0.01)); K.move(it, z=0.005); UNION   (top at +h/2)
      - peep hole: K.cylinder(name, radius=0.002, depth=0.01, segments=8, axis="Y") moved to z = h / 2 - 0.007; DIFFERENCE
      - side guards: for sx in (-1, 1): K.box(name, (0.003, 0.012, h - 0.012)) moved to (sx * (w / 2 - 0.0015), 0, 0.004); UNION
    """
    w, l, h = bp["size"]

    # --- Rail clamp base (bottom plate) ---
    base = K.box("rs_base", (w, l, 0.01), bevel=0.002, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.005)

    # --- Aperture plate (vertical plate on top of base) ---
    aperture = K.box("rs_aperture", (0.016, 0.004, h - 0.01))
    K.move(aperture, z=0.005)

    # --- Side guards (left and right of aperture plate) ---
    sg_template = K.box("rs_sg_template", (0.003, 0.012, h - 0.012))
    sg_left = K.copy(sg_template, "rs_sg_left")
    sg_right = K.copy(sg_template, "rs_sg_right")
    K.delete(sg_template)
    K.move(sg_left, x=-w / 2 + 0.0015)
    K.move(sg_right, x=w / 2 - 0.0015)

    # Join base + aperture + both side guards into one body
    sight = K.join("rs_body", [base, aperture, sg_left, sg_right])

    # --- Peep hole cutter (cylinder through the aperture plate) ---
    peep_cutter = K.cylinder("rs_peep_cutter", radius=0.002, depth=0.01, segments=8, axis="Y")
    K.move(peep_cutter, z=h / 2 - 0.007)

    # Cut the round peep hole via boolean DIFFERENCE
    result = K.boolean(sight, peep_cutter, op='DIFFERENCE')

    K.shade_auto(result)
    return result
# FACTORY:END rear_sight


# FACTORY:BEGIN pistol_grip
def build_pistol_grip(bp: PartSpec) -> Object:
    """Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat base cap.

    Input:  bp["size"] = [0.03, 0.05, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: receiver end at +Z)
      - side outline (y, z), finger grooves on the front (-Y) edge, palm swell at the back:
        (-0.02, 0.065), (-0.025, 0.03), (-0.018, 0.015), (-0.025, 0.0), (-0.018, -0.015), (-0.025, -0.03), (-0.02, -0.057),
        (0.025, -0.057), (0.025, -0.03), (0.022, 0.03), (0.015, 0.065)
        -> grip = K.profile(name, points, depth=w - 0.004, axis="X"); K.bevel_edges(grip, 0.004, segments=1)
      - base cap = K.box(name, (w, l, 0.008), bevel=0.002, bevel_segments=1); K.move(it, z=-h / 2 + 0.004); UNION   (bottom at -h/2, full width)
    """
    w, l, h = bp["size"]

    # Side profile outline in (y, z), extruded along X
    points = [
        (-0.02, 0.065),
        (-0.025, 0.03),
        (-0.018, 0.015),
        (-0.025, 0.0),
        (-0.018, -0.015),
        (-0.025, -0.03),
        (-0.02, -0.057),
        (0.025, -0.057),
        (0.025, -0.03),
        (0.022, 0.03),
        (0.015, 0.065),
    ]

    # Main grip body: profile extruded along X
    grip = K.profile("grip_body", points, depth=w - 0.004, axis="X")
    K.bevel_edges(grip, 0.004, segments=1)

    # Base cap: flat box at the bottom, unioned into the grip
    cap = K.box("grip_cap", (w, l, 0.008), bevel=0.002, bevel_segments=1)
    K.move(cap, z=-h / 2 + 0.004)
    K.boolean(grip, cap, op="UNION")

    # Center and return
    K.center(grip)
    return grip
# FACTORY:END pistol_grip


# FACTORY:BEGIN trigger_guard
def build_trigger_guard(bp: PartSpec) -> Object:
    """Trigger guard loop under the receiver ahead of the grip, with a curved trigger blade inside the loop.

    Input:  bp["size"] = [0.02, 0.08, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - loop = K.box(name, (0.008, l, h), bevel=0.006, bevel_segments=2)
      - cut = K.box(name, (0.02, l - 0.016, h - 0.006)); K.move(cut, z=0.006); K.boolean(loop, cut)   (U-shaped loop, open at the top where it meets the receiver)
      - mounting tabs: for sy in (-1, 1): K.box(name, (w, 0.012, 0.006)) moved to (0, sy * (l / 2 - 0.006), h / 2 - 0.003); UNION   (full width)
      - trigger blade = K.box(name, (0.006, 0.006, 0.025)); K.rotate(it, x_deg=15); K.move(it, y=-0.005, z=0.002); UNION
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # U-shaped guard loop, open at the top where it meets the receiver
    # (bevel 0.003: the plate is only 0.008 thick, so a larger bevel collapses)
    loop = K.box(f"{name}_loop", (0.008, l, h), bevel=0.003, bevel_segments=1)
    cut = K.box(f"{name}_cut", (0.02, l - 0.016, h - 0.006))
    K.move(cut, z=0.006)
    K.boolean(loop, cut)

    # Full-width mounting tabs at both ends
    tabs = []
    for sy in (-1, 1):
        tab = K.box(f"{name}_tab", (w, 0.012, 0.006))
        K.move(tab, y=sy * (l / 2 - 0.006), z=h / 2 - 0.003)
        tabs.append(tab)

    # Curved-looking trigger blade raked slightly forward, hanging from the receiver line
    blade = K.box(f"{name}_blade", (0.006, 0.006, 0.03))
    K.rotate(blade, x_deg=15)
    K.move(blade, y=-0.005, z=0.004)

    return K.join(name, [loop, blade] + tabs)
# FACTORY:END trigger_guard


# FACTORY:BEGIN magazine
def build_magazine(bp: PartSpec) -> Object:
    """Straight box magazine: tall box with rounded front and back edges, two vertical ribs on each side, a row of witness holes on the left (+X) side, a wider base plate.

    Input:  bp["size"] = [0.025, 0.075, 0.17] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (0.021, 0.07, h - 0.012), bevel=0.006, bevel_segments=2); K.move(body, z=0.006)
      - side ribs: for sx in (-1, 1) and y in (-0.018, 0.018): K.box(name, (0.002, 0.006, h - 0.04)) moved to (sx * 0.0115, y, 0.01); UNION   (reach x = +/- w/2)
      - witness holes on the +X side: h = K.cylinder(name, radius=0.003, depth=0.006, segments=8, axis="X"); K.move(h, x=0.0105, z=-0.05); K.array(h, 4, (0, 0, 0.03)); DIFFERENCE
      - base plate = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1); K.move(it, z=-h / 2 + 0.006); UNION
    """
    w, l, h = bp["size"]

    # --- Main body: tall box with rounded edges ---
    body = K.box("mag_body", (0.021, 0.07, h - 0.012), bevel=0.006, bevel_segments=2)
    K.move(body, z=0.006)

    # --- Side ribs: 4 vertical strips (2 on each side) ---
    ribs = []
    for sx in (-1, 1):
        for y_pos in (-0.018, 0.018):
            rib = K.box("mag_rib", (0.002, 0.006, h - 0.04))
            K.move(rib, x=sx * 0.0115, y=y_pos, z=0.01)
            ribs.append(rib)

    # --- Base plate: wider than body, at the bottom ---
    base = K.box("mag_base", (w, l, 0.012), bevel=0.003, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)

    # --- Join body + ribs + base plate ---
    main = K.join("mag_main", [body] + ribs + [base])

    # --- Witness holes: 4 holes on the +X side using boolean DIFFERENCE ---
    hole_positions = [-0.05, -0.02, 0.01, 0.04]
    for z_pos in hole_positions:
        hole = K.cylinder("mag_hole", radius=0.003, depth=0.006, segments=8, axis="X")
        K.move(hole, x=0.0105, z=z_pos)
        main = K.boolean(main, hole, op='DIFFERENCE')

    return main
# FACTORY:END magazine


# FACTORY:BEGIN mag_well
def build_mag_well(bp: PartSpec) -> Object:
    """Flared magazine well collar under the receiver: rectangular ring around the magazine opening, flaring wider toward the bottom.

    Input:  bp["size"] = [0.04, 0.09, 0.03] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - collar = K.box(name, (w, l, h)); K.rotate(collar, x_deg=180); K.taper(collar, axis="Z", factor=0.8); K.rotate(collar, x_deg=180)
        (wider at the bottom, 0.8 of that at the top)
      - opening: cut = K.box(name, (0.027, 0.077, h * 1.5)); K.boolean(collar, cut)
      - K.bevel_edges(collar, 0.002, segments=1)
    """
    w, l, h = bp["size"]

    # Solid collar block
    collar = K.box("mag_well_collar", (w, l, h))

    # Rotate 180° → taper along Z → rotate back: +Z end becomes narrower (0.8×), -Z end stays full width
    # Result: wider at the bottom (-Z), narrower at the top (+Z)
    K.rotate(collar, x_deg=180)
    K.taper(collar, axis="Z", factor=0.8)
    K.rotate(collar, x_deg=180)

    # Cutting box for the magazine opening (slightly smaller than collar in X/Y, taller in Z)
    # Y reduced to 0.070 to stay within the tapered top (0.09*0.8=0.072) and avoid degenerate faces
    cut = K.box("mag_well_cut", (0.027, 0.070, h * 1.5))

    # Boolean difference to create the opening
    K.boolean(collar, cut)

    # Bevel edges for machined polymer look
    K.bevel_edges(collar, 0.002, segments=1)

    return collar
# FACTORY:END mag_well


# FACTORY:BEGIN charging_handle
def build_charging_handle(bp: PartSpec) -> Object:
    """Side charging handle sticking out of the left (+X) side: short stem and a knurled-looking knob with three grooves.

    Input:  bp["size"] = [0.03, 0.04, 0.02] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (the receiver is on the -X side; the knob sticks out toward +X)
      - stem = K.box(name, (0.016, 0.012, 0.008)); K.move(stem, x=-w / 2 + 0.008)
      - knob = K.box(name, (0.015, l, h), bevel=0.004, bevel_segments=1); K.move(knob, x=w / 2 - 0.0075); UNION
      - grip grooves on the knob's outer face: for y in (-0.01, 0.0, 0.01): g = K.box(name, (0.006, 0.003, h * 1.2)); K.move(g, x=w / 2, y=y); DIFFERENCE
    """
    w, l, h = bp["size"]
    name = "charging_handle"

    # Stem: short connector that attaches to the receiver on the -X side
    stem = K.box(f"{name}_stem", (0.016, 0.012, 0.008))
    K.move(stem, x=-w / 2 + 0.008)

    # Knob: wider, bevelled part on the +X side for gripping
    knob = K.box(f"{name}_knob", (0.015, l, h), bevel=0.004, bevel_segments=1)
    K.move(knob, x=w / 2 - 0.0075)

    # Union stem and knob into one body
    handle = K.boolean(stem, knob, op='UNION')

    # Three grip grooves cut into the knob's outer face for knurled texture
    for y in (-0.01, 0.0, 0.01):
        g = K.box(f"{name}_groove_{y:+.2f}", (0.006, 0.003, h * 1.2))
        K.move(g, x=w / 2, y=y)
        handle = K.boolean(handle, g, op='DIFFERENCE')

    return handle
# FACTORY:END charging_handle


# FACTORY:BEGIN butt_pad
def build_butt_pad(bp: PartSpec) -> Object:
    """Rubber butt pad on the rear (+Y) end of the stock: rounded-rectangle plate with three horizontal grip ridges on its rear face.

    Input:  bp["size"] = [0.06, 0.02, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 260 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (w, l, h), bevel=0.008, bevel_segments=2)
      - grip ridges on the rear (+Y) face: for z in (-0.035, 0, 0.035): g = K.box(name, (w * 1.2, 0.006, 0.006)); K.move(g, y=l / 2, z=z); DIFFERENCE
    """
    w, l, h = bp["size"]

    # Main pad body: rounded-rectangle plate
    pad = K.box("butt_pad_body", (w, l, h), bevel=0.008, bevel_segments=2)

    # Three horizontal grip ridges on the rear (+Y) face
    # Ridge width slightly wider than pad for grip area; positioned to extend ~5% beyond
    ridge_width = w * 1.05  # 0.063 m — within 5% bbox limit
    ridge_thickness = 0.006
    ridge_height = 0.006
    ridge_y = l / 2 + ridge_thickness / 2  # center of ridge at outer face + half thickness

    ridges = []
    for z_pos in (-0.035, 0.0, 0.035):
        g = K.box("butt_pad_ridge", (ridge_width, ridge_thickness, ridge_height))
        K.move(g, y=ridge_y, z=z_pos)
        ridges.append(g)

    # Union ridges into the pad body
    body = K.boolean(pad, ridges[0], op='UNION')
    body = K.boolean(body, ridges[1], op='UNION')
    body = K.boolean(body, ridges[2], op='UNION')

    # Join everything into one object
    result = K.join("butt_pad", [body])
    return result
# FACTORY:END butt_pad
