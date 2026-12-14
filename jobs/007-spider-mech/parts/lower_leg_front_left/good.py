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
