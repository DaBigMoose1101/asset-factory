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
