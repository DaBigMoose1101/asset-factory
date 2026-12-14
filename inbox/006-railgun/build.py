"""railgun - part functions. Each build_<part>(bp: PartSpec) -> Object returns one mesh.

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


# FACTORY:BEGIN receiver_block
def build_receiver_block(bp: PartSpec) -> Object:
    """Blocky rectangular receiver: box with chamfered long edges, two panel seam grooves around it, a grid of heat vent slots on the right (-X) side, a magazine opening underneath, a thin indicator strip recess along the left (+X) side.

    Input:  bp["size"] = [0.09, 0.5, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2   (the receiver is centred at world y 0, so local y = world y)
      - body = K.box(name, (w, l, h))
      - long edge chamfers: for sx in (-1, 1) and sz in (-1, 1): c = K.box(name, (0.016, l * 1.2, 0.016)); K.rotate(c, y_deg=45); K.move(c, x=sx * hx, z=sz * hz); K.boolean(body, c)
      - panel seams around the body at y in (-0.1, 0.12): strips K.box(name, (w * 1.2, 0.004, 0.004)) at (0, y, +/- hz) and K.box(name, (0.004, 0.004, h * 1.2)) at (+/- hx, y, 0); DIFFERENCE each
      - heat vents on the right (-X) side: v = K.box(name, (0.01, 0.03, 0.008)); K.move(v, x=-hx, y=-0.04, z=0.02); K.array(v, 4, (0, 0.04, 0));
        copy it for z = 0.045 and z = 0.07; DIFFERENCE all   (a 4 x 3 grid of slots 0.005 m deep)
      - magazine opening: cut = K.box(name, (0.037, 0.092, 0.06)); K.move(cut, y=-0.14, z=-hz); K.boolean(body, cut)
      - indicator strip recess on the left (+X) side: s = K.box(name, (0.006, 0.3, 0.008)); K.move(s, x=hx, y=-0.05, z=0.05); K.boolean(body, s)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Main body
    body = K.box("receiver_body", (w, l, h))

    # --- Chamfered long edges (4 corners along the length) ---
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = K.box(f"chamfer_{sx}{sz}", (0.016, l * 1.2, 0.016))
            K.rotate(c, y_deg=45)
            K.move(c, x=sx * hx, z=sz * hz)
            K.boolean(body, c)

    # --- Panel seam grooves at y = -0.1 and y = 0.12 ---
    for seam_y in (-0.1, 0.12):
        # Long strips along X at top and bottom z edges
        s1 = K.box(f"seam_xy_{seam_y}_pos", (w * 1.2, 0.004, 0.004))
        K.move(s1, y=seam_y, z=hz)
        K.boolean(body, s1)

        s2 = K.box(f"seam_xy_{seam_y}_neg", (w * 1.2, 0.004, 0.004))
        K.move(s2, y=seam_y, z=-hz)
        K.boolean(body, s2)

        # End strips along Z at left and right x edges
        s3 = K.box(f"seam_xz_{seam_y}_pos", (0.004, 0.004, h * 1.2))
        K.move(s3, x=hx, y=seam_y, z=0)
        K.boolean(body, s3)

        s4 = K.box(f"seam_xz_{seam_y}_neg", (0.004, 0.004, h * 1.2))
        K.move(s4, x=-hx, y=seam_y, z=0)
        K.boolean(body, s4)

    # --- Heat vent slots on the right (-X) side: 4x3 grid ---
    vent_cuts = []
    for row_z in (0.02, 0.045, 0.07):
        for col_idx in range(4):
            v = K.box(f"vent_{col_idx}_{row_z}", (0.01, 0.03, 0.008))
            K.move(v, x=-hx, y=-0.04 + col_idx * 0.04, z=row_z)
            vent_cuts.append(v)

    for v in vent_cuts:
        K.boolean(body, v)

    # --- Magazine opening underneath ---
    mag_cut = K.box("mag_cut", (0.037, 0.092, 0.06))
    K.move(mag_cut, y=-0.14, z=-hz)
    K.boolean(body, mag_cut)

    # --- Indicator strip recess on the left (+X) side ---
    indicator = K.box("indicator", (0.006, 0.3, 0.008))
    K.move(indicator, x=hx, y=-0.05, z=0.05)
    K.boolean(body, indicator)

    return body
# FACTORY:END receiver_block


# FACTORY:BEGIN rail_assembly
def build_rail_assembly(bp: PartSpec) -> Object:
    """Twin exposed rails along Y: a top and a bottom rail bar with a square gap between them, held by four insulator plates on each side with lightening slots.

    Input:  bp["size"] = [0.08, 0.5, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03 (square bore between the rails)
      - rails: for sz in (-1, 1): r = K.box(name, (0.04, l, (h - gap) / 2 - 0.01), bevel=0.003, bevel_segments=1); K.move(r, z=sz * (gap / 2 + ((h - gap) / 2 - 0.01) / 2)); join them
      - insulator plates on both sides: for sx in (-1, 1) and i in range(4): p = K.box(name, (0.02, 0.08, h)); K.move(p, x=sx * (w / 2 - 0.01), y=-l / 2 + 0.06 + i * (l - 0.12) / 3)
        slot: K.box(name, (0.04, 0.04, 0.03)) at the same (x, y), z=0; DIFFERENCE from the plate; UNION the plate into the rails
        (plates reach x = +/- w/2 and z = +/- h/2; they leave the bore gap open)
    """
    w, l, h = bp["size"]
    gap = 0.03

    # Rail dimensions
    rail_thickness = (h - gap) / 2 - 0.01
    rail_z = gap / 2 + rail_thickness / 2

    # Build top and bottom rails
    rails = []
    for sz in (-1, 1):
        r = K.box(f"rail_{sz:+d}", (0.04, l, rail_thickness), bevel=0.003, bevel_segments=1)
        K.move(r, z=sz * rail_z)
        rails.append(r)

    # Build insulator plates with lightening slots
    plate_x = w / 2 - 0.01
    plate_y_positions = [-l / 2 + 0.06 + i * (l - 0.12) / 3 for i in range(4)]

    all_parts = list(rails)
    for sx in (-1, 1):
        for y_pos in plate_y_positions:
            # Create insulator plate
            plate = K.box(f"plate_{sx:+d}_{y_pos:.3f}", (0.02, 0.08, h))
            K.move(plate, x=sx * plate_x, y=y_pos)

            # Create lightening slot cutter (centered on plate at z=0)
            slot = K.box(f"slot_{sx:+d}_{y_pos:.3f}", (0.04, 0.04, 0.03))
            K.move(slot, x=sx * plate_x, y=y_pos, z=0.0)

            # Cut slot from plate
            plate = K.boolean(plate, slot, op='DIFFERENCE', solver='EXACT')

            # Add plate to parts list
            all_parts.append(plate)

    # Join everything into one object
    return K.join("rail_assembly", all_parts)
# FACTORY:END rail_assembly


# FACTORY:BEGIN muzzle_block
def build_muzzle_block(bp: PartSpec) -> Object:
    """Muzzle frame on the rail ends: bevelled block with a square bore opening through it along Y and two small vent slots on its front (-Y) face.

    Input:  bp["size"] = [0.1, 0.06, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, l, h), bevel=0.008, bevel_segments=1)
      - square bore: cut = K.box(name, (0.032, l * 1.5, 0.032)); K.boolean(block, cut)
      - front vent slots: for x in (-0.032, 0.032): K.box(name, (0.012, 0.02, 0.06)) moved to (x, -l / 2, 0); DIFFERENCE   (0.01 m deep)
    """
    w, l, h = bp["size"]

    # Main bevelled block
    block = K.box("muzzle_block_body", (w, l, h), bevel=0.008, bevel_segments=1)

    # Square bore through the block along Y axis
    bore_cut = K.box("muzzle_bore_cut", (0.032, l * 1.5, 0.032))
    K.boolean(block, bore_cut)

    # Two vent slots on the front (-Y) face, ~0.01 m deep into the block
    for x_pos in (-0.032, 0.032):
        vent_cut = K.box("muzzle_vent_cut", (0.012, 0.02, 0.06))
        K.move(vent_cut, x=x_pos, y=-l / 2, z=0)
        K.boolean(block, vent_cut)

    return K.join("muzzle_block", [block])
# FACTORY:END muzzle_block


# FACTORY:BEGIN capacitor_bank
def build_capacitor_bank(bp: PartSpec) -> Object:
    """Capacitor bank under the rails: open-sided tray along Y holding a row of three capacitor cylinders along Y, end caps on the tray.

    Input:  bp["size"] = [0.08, 0.44, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - tray floor = K.box(name, (w, l, 0.01)); K.move(it, z=-h / 2 + 0.005)
      - end caps: for sy in (-1, 1): K.box(name, (w, 0.015, h)) moved to y = sy * (l / 2 - 0.0075); UNION
      - capacitors: c = K.cylinder(name, radius=0.024, depth=0.12, segments=12, axis="Y"); K.move(c, y=-0.13, z=0.005); K.array(c, 3, (0, 0.13, 0)); UNION
        (they rest on the floor between the caps; open sides show them)
      - terminal bands: b = K.cylinder(name, radius=0.027, depth=0.01, segments=12, axis="Y"); K.move(b, y=-0.13 - 0.05, z=0.005); K.array(b, 3, (0, 0.13, 0)); UNION
    """
    w, l, h = bp["size"]

    # Tray floor
    floor = K.box("cap_floor", (w, l, 0.01))
    K.move(floor, z=-h / 2 + 0.005)

    # End caps
    end_caps = []
    for sy in (-1, 1):
        cap = K.box("cap_end", (w, 0.015, h))
        K.move(cap, y=sy * (l / 2 - 0.0075))
        end_caps.append(cap)

    # Capacitors (3 along Y)
    c = K.cylinder("cap_cyl", radius=0.024, depth=0.12, segments=12, axis="Y")
    K.move(c, y=-0.13, z=0.005)
    K.array(c, 3, (0, 0.13, 0))
    capacitors = [c]

    # Terminal bands (3 along Y)
    b = K.cylinder("term_band", radius=0.027, depth=0.01, segments=12, axis="Y")
    K.move(b, y=-0.13 - 0.05, z=0.005)
    K.array(b, 3, (0, 0.13, 0))
    bands = [b]

    # Join everything
    all_objs = [floor] + end_caps + capacitors + bands
    result = K.join("capacitor_bank", all_objs)

    K.shade_auto(result)
    return result
# FACTORY:END capacitor_bank


# FACTORY:BEGIN top_rail
def build_top_rail(bp: PartSpec) -> Object:
    """Picatinny rail along Y: narrow base, wide dovetail top with bevelled sides, evenly spaced cross slots.

    Input:  bp["size"] = [0.025, 0.4, 0.015] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hz = h / 2
      - profile (x, z) seen from the front: (-0.008, -hz), (0.008, -hz), (0.008, -hz + 0.006), (w / 2, 0.0), (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz), (-w / 2 + 0.002, hz), (-w / 2, hz - 0.002), (-w / 2, 0.0), (-0.008, -hz + 0.006)
        -> rail = K.profile(name, points, depth=l, axis="Y")
      - cross slots: s = K.box(name, (w * 1.2, 0.005, 0.005)); K.move(s, y=-l / 2 + 0.01, z=hz); n = int((l - 0.02) / 0.02) + 1;
        K.array(s, n, (0, (l - 0.02) / (n - 1), 0)); K.boolean(rail, s)
    """
    w, l, h = bp["size"]
    hz = h / 2

    # Build the rail body from a cross-section profile extruded along Y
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
    rail = K.profile("top_rail_body", points, depth=l, axis="Y")

    # Create a single slot box as the boolean cutter
    slot_box = K.box("top_rail_slot", (w * 1.2, 0.005, 0.005))
    K.move(slot_box, y=-l / 2 + 0.01, z=hz)

    # Array the slot along Y to cover the rail length
    n = int((l - 0.02) / 0.02) + 1
    if n > 1:
        K.array(slot_box, n, (0, (l - 0.02) / (n - 1), 0))

    # Boolean the slots out of the rail body
    K.boolean(rail, slot_box, op='DIFFERENCE')

    return K.join("top_rail", [rail])
# FACTORY:END top_rail


# FACTORY:BEGIN scope_mount
def build_scope_mount(bp: PartSpec) -> Object:
    """Scope mount: rail clamp base along Y with two ring saddles rising from it, each a short half-ring cradle open at the top.

    Input:  bp["size"] = [0.04, 0.18, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - clamp base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.006)
      - two saddles: for y in (-0.06, 0.06): s = K.box(name, (w, 0.025, h - 0.012)); K.move(s, y=y, z=0.006)
        cradle cut: K.cylinder(name, radius=0.022, depth=0.04, segments=16, axis="Y") at (0, y, h / 2 + 0.006); DIFFERENCE from s   (a half-ring seat for the scope tube)
        UNION each saddle into the base
    """
    w, l, h = bp["size"]

    # Clamp base - flat rail mount plate
    base = K.box("scope_mount_base", (w, l, 0.012), bevel=0.002, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)

    # Two ring saddles with cradle cuts
    saddles = []
    for i, y_pos in enumerate((-0.06, 0.06)):
        # Saddle body - box above the base
        saddle = K.box(f"scope_mount_saddle_{i}", (w, 0.025, h - 0.012))
        K.move(saddle, y=y_pos, z=0.006)

        # Cradle cut - cylinder boring through saddle to form U-shaped seat
        cutter = K.cylinder(f"scope_mount_cutter_{i}", 0.014, 0.04, segments=16, axis="Y")
        K.move(cutter, x=0.0, y=y_pos, z=-0.006)
        K.boolean(saddle, cutter, op="DIFFERENCE")

        saddles.append(saddle)

    # Join base and saddles into one object
    return K.join("scope_mount", [base] + saddles)
# FACTORY:END scope_mount


# FACTORY:BEGIN scope
def build_scope(bp: PartSpec) -> Object:
    """Magnified rifle scope along Y, objective toward -Y: main tube, wider objective bell at the front with a recessed lens, eyepiece bell at the rear with a recessed lens, turret block in the middle with an elevation knob on top and side knobs on both sides.

    Input:  bp["size"] = [0.07, 0.32, 0.065] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zc = h / 2 - 0.035 (tube axis, so the elevation knob reaches the top); r = 0.022
      - tube = K.cylinder(name, radius=r, depth=l - 0.02, segments=16, axis="Y"); K.move(tube, z=zc)
      - objective bell = K.cone(name, radius_bottom=0.03, radius_top=r, depth=0.09, segments=16, axis="Y"); K.move(it, y=-l / 2 + 0.045, z=zc); UNION   (front at -l/2)
      - eyepiece bell = K.cone(name, radius_bottom=r, radius_top=0.028, depth=0.07, segments=16, axis="Y"); K.move(it, y=l / 2 - 0.035, z=zc); UNION   (rear at +l/2)
      - lens recesses: K.cylinder(name, radius=0.024, depth=0.02, segments=16, axis="Y") at (0, -l / 2, zc) and radius 0.022 at (0, l / 2, zc); DIFFERENCE both
      - turret block = K.box(name, (0.04, 0.05, 0.04), bevel=0.004, bevel_segments=1); K.move(it, y=0.0, z=zc); UNION
      - elevation knob = K.cylinder(name, radius=0.012, depth=0.015, segments=12, axis="Z"); K.move(it, z=h / 2 - 0.0075); UNION   (top at +h/2)
      - side knobs: for sx in (-1, 1): K.cylinder(name, radius=0.012, depth=0.015, segments=12, axis="X") moved to (sx * (w / 2 - 0.0075), 0.0, zc); UNION   (reach x = +/- w/2)
    """
    w, l, h = bp["size"]
    zc = h / 2 - 0.035
    r = 0.022

    # Main tube
    tube = K.cylinder("scope_tube", radius=r, depth=l - 0.02, segments=16, axis="Y")
    K.move(tube, z=zc)

    # Objective bell (front, toward -Y)
    obj_bell = K.cone("scope_obj_bell", radius_bottom=0.03, radius_top=r, depth=0.09, segments=16, axis="Y")
    K.move(obj_bell, y=-l / 2 + 0.045, z=zc)

    # Eyepiece bell (rear, toward +Y)
    eye_bell = K.cone("scope_eye_bell", radius_bottom=r, radius_top=0.028, depth=0.07, segments=16, axis="Y")
    K.move(eye_bell, y=l / 2 - 0.035, z=zc)

    # Turret block (centered on tube)
    turret = K.box("scope_turret", (0.04, 0.05, 0.04), bevel=0.004, bevel_segments=1)
    K.move(turret, y=0.0, z=zc)

    # Elevation knob (top of turret)
    elev_knob = K.cylinder("scope_elev_knob", radius=0.012, depth=0.015, segments=12, axis="Z")
    K.move(elev_knob, z=h / 2 - 0.0075)

    # Side knobs (left and right of turret)
    side_knobs = []
    for sx in (-1, 1):
        knob = K.cylinder(f"scope_side_knob_{sx}", radius=0.012, depth=0.015, segments=12, axis="X")
        K.move(knob, x=sx * (w / 2 - 0.0075), y=0.0, z=zc)
        side_knobs.append(knob)

    # UNION all main parts together
    main = K.join("scope_main", [tube, obj_bell, eye_bell, turret, elev_knob] + side_knobs)

    # Lens recesses (DIFFERENCE cutouts at both ends)
    obj_lens = K.cylinder("scope_obj_lens", radius=0.024, depth=0.02, segments=16, axis="Y")
    K.move(obj_lens, y=-l / 2, z=zc)
    main = K.boolean(main, obj_lens, op='DIFFERENCE')

    eye_lens = K.cylinder("scope_eye_lens", radius=0.022, depth=0.02, segments=16, axis="Y")
    K.move(eye_lens, y=l / 2, z=zc)
    main = K.boolean(main, eye_lens, op='DIFFERENCE')

    # Fix inside-out normals
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(main.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(main.data)
    bm.free()

    K.shade_auto(main)
    return main
# FACTORY:END scope


# FACTORY:BEGIN stock
def build_stock(bp: PartSpec) -> Object:
    """Skeleton stock: side-profile frame with a large cut-out window in the middle, a raised cheek riser on top, bevelled edges.

    Input:  bp["size"] = [0.06, 0.28, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy - 0.04, hz), (hy, hz - 0.02), (hy, -hz), (-hy + 0.08, -hz), (-hy, -hz + 0.07)
        -> frame = K.profile(name, points, depth=w - 0.012, axis="X")
      - window: cut = K.box(name, (w, 0.15, 0.06), bevel=0.01, bevel_segments=1); K.move(cut, y=0.01, z=-0.01); K.boolean(frame, cut)
      - cheek riser = K.box(name, (w, 0.12, 0.025), bevel=0.006, bevel_segments=1); K.move(it, y=-0.02, z=hz - 0.0125); K.boolean(frame, it, op="UNION")   (full width, top at +h/2)
      - K.bevel_edges(frame, 0.004, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    name = bp["id"]

    # Side-profile frame, bevelled before any cut (bevelling boolean results leaves slivers)
    pts = [(-hy, hz), (hy - 0.04, hz), (hy, hz - 0.02), (hy, -hz), (-hy + 0.08, -hz), (-hy, -hz + 0.07)]
    frame = K.profile(f"{name}_frame", pts, depth=w - 0.012, axis="X")
    K.bevel_edges(frame, 0.004, segments=1)

    # Skeleton window through the middle
    window = K.box(f"{name}_window", (w, 0.15, 0.06))
    K.move(window, y=0.01, z=-0.01)
    K.boolean(frame, window)

    # Full-width cheek riser on top (separate closed shell)
    riser = K.box(f"{name}_riser", (w, 0.12, 0.025), bevel=0.006, bevel_segments=1)
    K.move(riser, y=-0.02, z=hz - 0.0125)

    return K.join(name, [frame, riser])
# FACTORY:END stock


# FACTORY:BEGIN butt_pad
def build_butt_pad(bp: PartSpec) -> Object:
    """Rubber butt pad: rounded-rectangle plate with three horizontal grip ridges on its rear (+Y) face.

    Input:  bp["size"] = [0.065, 0.025, 0.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (w, l, h), bevel=0.008, bevel_segments=2)
      - grip ridges on the rear (+Y) face: for z in (-0.04, 0.0, 0.04): g = K.box(name, (w * 1.2, 0.006, 0.006)); K.move(g, y=l / 2, z=z); DIFFERENCE
    """
    w, l, h = bp["size"]
    pad = K.box("butt_pad_body", (w, l, h), bevel=0.008, bevel_segments=2)

    # Three horizontal grip ridges (grooves) on the rear (+Y) face
    ridge_z_positions = (-0.04, 0.0, 0.04)
    ridge_width = w * 1.2
    ridge_depth = 0.006
    ridge_height = 0.006

    for z in ridge_z_positions:
        g = K.box("butt_pad_grip", (ridge_width, ridge_depth, ridge_height))
        K.move(g, y=l / 2, z=z)
        K.boolean(pad, g, op='DIFFERENCE')

    return K.join("butt_pad", [pad])
# FACTORY:END butt_pad


# FACTORY:BEGIN pistol_grip
def build_pistol_grip(bp: PartSpec) -> Object:
    """Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat base cap.

    Input:  bp["size"] = [0.032, 0.055, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: receiver end at +Z)
      - side outline (y, z), finger grooves on the front (-Y) edge, palm swell at the back:
        (-0.022, 0.065), (-0.0275, 0.03), (-0.02, 0.015), (-0.0275, 0.0), (-0.02, -0.015), (-0.0275, -0.03), (-0.022, -0.057),
        (0.0275, -0.057), (0.0275, -0.03), (0.024, 0.03), (0.016, 0.065)
        -> grip = K.profile(name, points, depth=w - 0.004, axis="X"); K.bevel_edges(grip, 0.004, segments=1)
      - base cap = K.box(name, (w, l, 0.008), bevel=0.002, bevel_segments=1); K.move(it, z=-h / 2 + 0.004); UNION
    """
    w, l, h = bp["size"]

    # Side profile outline in (y, z) plane, extruded along X
    points = [
        (-0.022, 0.065),
        (-0.0275, 0.03),
        (-0.02, 0.015),
        (-0.0275, 0.0),
        (-0.02, -0.015),
        (-0.0275, -0.03),
        (-0.022, -0.057),
        (0.0275, -0.057),
        (0.0275, -0.03),
        (0.024, 0.03),
        (0.016, 0.065),
    ]
    grip = K.profile("pistol_grip_profile", points, depth=w - 0.004, axis="X")
    K.bevel_edges(grip, 0.004, segments=1)

    # Base cap box at the bottom
    cap = K.box("pistol_grip_cap", (w, l, 0.008), bevel=0.002, bevel_segments=1)
    K.move(cap, z=-h / 2 + 0.004)

    # Union the grip and cap
    grip = K.boolean(grip, cap, op="UNION")

    # Fit to target size to ensure bounding box matches spec
    K.fit(grip, bp["size"])

    return grip
# FACTORY:END pistol_grip


# FACTORY:BEGIN trigger_guard
def build_trigger_guard(bp: PartSpec) -> Object:
    """Squared trigger guard loop under the receiver ahead of the grip, with a straight trigger blade inside.

    Input:  bp["size"] = [0.02, 0.07, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - loop = K.box(name, (0.008, l, h))
      - cut = K.box(name, (0.02, l - 0.016, h - 0.008)); K.move(cut, z=0.008); K.boolean(loop, cut)   (squared U loop, open at the top)
      - mounting tabs: for sy in (-1, 1): K.box(name, (w, 0.012, 0.006)) moved to (0, sy * (l / 2 - 0.006), h / 2 - 0.003); UNION
      - trigger blade = K.box(name, (0.006, 0.005, 0.024)); K.move(it, y=0.005, z=0.004); UNION
    """
    w, l, h = bp["size"]

    # Main U-loop body (solid box, will be cut to form U-shape)
    loop = K.box("trigger_guard_loop", (0.008, l, h))

    # Cut out the top portion to create the U-shape
    cut = K.box("trigger_guard_cut", (0.02, l - 0.016, h - 0.008))
    K.move(cut, z=0.008)
    K.boolean(loop, cut)

    # Mounting tabs on top of the loop (two tabs at each end)
    tabs = []
    for sy in (-1, 1):
        tab = K.box("trigger_guard_tab", (w, 0.012, 0.006))
        K.move(tab, 0, sy * (l / 2 - 0.006), h / 2 - 0.003)
        tabs.append(tab)

    # Trigger blade inside the guard
    blade = K.box("trigger_guard_blade", (0.006, 0.005, 0.024))
    K.move(blade, y=0.005, z=0.004)

    # Join everything into one object
    all_objs = [loop] + tabs + [blade]
    result = K.join("trigger_guard", all_objs)

    K.shade_auto(result)
    return result
# FACTORY:END trigger_guard


# FACTORY:BEGIN magazine
def build_magazine(bp: PartSpec) -> Object:
    """Detachable slug magazine: straight blocky box with chamfered vertical edges, a long window slot on the left (+X) side, two grip ribs on the front, a wider base plate.

    Input:  bp["size"] = [0.035, 0.09, 0.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.004, l - 0.006, h - 0.012)); K.move(body, z=0.006)
      - vertical edge chamfers: for sx in (-1, 1) and sy in (-1, 1): c = K.box(name, (0.008, 0.008, h * 1.2)); K.rotate(c, z_deg=45);
        K.move(c, x=sx * (w - 0.004) / 2, y=sy * (l - 0.006) / 2); K.boolean(body, c)
      - window slot on the +X side: K.box(name, (0.006, 0.012, h * 0.6)) at (w / 2 - 0.002, 0, 0.01); DIFFERENCE
      - front grip ribs: for z in (-0.03, 0.0): K.box(name, (w - 0.01, 0.003, 0.008)) at (0, -l / 2 + 0.0015, z); UNION   (front at -l/2)
      - base plate = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1); K.move(it, z=-h / 2 + 0.006); UNION
    """
    w, l, h = bp["size"]
    name = "magazine"

    # Main body - slightly smaller than full size, shifted up
    body = K.box(name, (w - 0.004, l - 0.006, h - 0.012))
    K.move(body, z=0.006)

    # Vertical edge chamfers - 4 diagonal boxes that carve out chamfers
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = K.box(name, (0.008, 0.008, h * 1.2))
            K.rotate(c, z_deg=45)
            K.move(c, x=sx * (w - 0.004) / 2, y=sy * (l - 0.006) / 2)
            K.boolean(body, c, op='DIFFERENCE')

    # Window slot on the +X side
    win = K.box(name, (0.006, 0.012, h * 0.6))
    K.move(win, x=w / 2 - 0.002, z=0.01)
    K.boolean(body, win, op='DIFFERENCE')

    # Front grip ribs - two small boxes on the front (-Y) face
    for rz in (-0.03, 0.0):
        rib = K.box(name, (w - 0.01, 0.003, 0.008))
        K.move(rib, y=-l / 2 + 0.0015, z=rz)
        K.boolean(body, rib, op='UNION')

    # Base plate - wider plate at the bottom
    base = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)
    K.boolean(body, base, op='UNION')

    return K.join(name, [body])
# FACTORY:END magazine


# FACTORY:BEGIN mag_well
def build_mag_well(bp: PartSpec) -> Object:
    """Flared magazine well collar: rectangular ring around the magazine, wider at the bottom, with a small release button on the left (+X) side.

    Input:  bp["size"] = [0.045, 0.1, 0.025] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - collar = K.box(name, (w - 0.004, l, h)); K.rotate(collar, x_deg=180); K.taper(collar, axis="Z", factor=0.85); K.rotate(collar, x_deg=180)   (wider at the bottom)
      - opening: cut = K.box(name, (0.037, 0.092, h * 1.5)); K.boolean(collar, cut)
      - release button on the +X side: K.box(name, (0.004, 0.015, 0.01)) moved to (w / 2 - 0.002, 0.03, 0.0); UNION   (reaches x = +w/2)
    """
    w, l, h = bp["size"]

    # --- Main collar body ---
    collar = K.box("mag_well_collar", (w - 0.004, l, h))
    K.rotate(collar, x_deg=180)
    K.taper(collar, axis="Z", factor=0.85)
    K.rotate(collar, x_deg=180)

    # --- Hollow out the magazine opening ---
    cut = K.box("mag_well_cut", (0.037, 0.092, h * 1.5))
    K.boolean(collar, cut, op="DIFFERENCE")

    # --- Release button on the +X side ---
    button = K.box("mag_well_button", (0.004, 0.015, 0.01))
    K.move(button, x=w / 2 - 0.002, y=0.03, z=0.0)
    K.boolean(collar, button, op="UNION")

    return K.join("mag_well", [collar])
# FACTORY:END mag_well


# FACTORY:BEGIN power_cell
def build_power_cell(bp: PartSpec) -> Object:
    """Detachable power cell clipped to the left (+X) side of the receiver: rounded box with a raised latch at the rear end and a glowing strip groove along its outer (+X) face.

    Input:  bp["size"] = [0.03, 0.16, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (the receiver is on the -X side)
      - cell = K.box(name, (w - 0.004, l - 0.012, h), bevel=0.008, bevel_segments=2); K.move(cell, x=-0.002, y=-0.006)
      - glow strip groove on the outer (+X) face: g = K.box(name, (0.006, l * 0.7, 0.01)); K.move(g, x=(w - 0.004) / 2 - 0.002, y=-0.01); K.boolean(cell, g)
      - latch at the rear: K.box(name, (w, 0.012, 0.03), bevel=0.003, bevel_segments=1) moved to (0, l / 2 - 0.006, 0); UNION
    """
    w, l, h = bp["size"]

    # Main body: rounded box, offset toward -X (receiver side)
    cell = K.box("power_cell_body", (w - 0.004, l - 0.012, h), bevel=0.008, bevel_segments=2)
    K.move(cell, x=-0.002, y=-0.006)

    # Glow strip groove on the outer (+X) face - boolean DIFFERENCE
    groove = K.box("power_cell_groove", (0.006, l * 0.7, 0.01))
    K.move(groove, x=(w - 0.004) / 2 - 0.002, y=-0.01)
    K.boolean(cell, groove, op='DIFFERENCE')

    # Raised latch at the rear (+Y end) - boolean UNION
    latch = K.box("power_cell_latch", (w, 0.012, 0.03), bevel=0.003, bevel_segments=1)
    K.move(latch, x=0.0, y=l / 2 - 0.006, z=0.0)
    K.boolean(cell, latch, op='UNION')

    return K.join("power_cell", [cell])
# FACTORY:END power_cell
