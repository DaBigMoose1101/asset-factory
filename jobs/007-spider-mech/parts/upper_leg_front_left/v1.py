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
