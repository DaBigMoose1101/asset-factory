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
