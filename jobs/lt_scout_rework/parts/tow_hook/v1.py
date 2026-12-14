def build_tow_hook(bp: PartSpec) -> Object:
    """Tow eye: mounting plate on the +Y side and a pierced lug sticking out toward -Y.

    Input:  bp["size"] = [0.12, 0.14, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, 0.04, h), bevel=0.005, bevel_segments=1); K.move(plate, y=l / 2 - 0.02)   (sits against the hull on +Y)
      - lug = K.box(name, (0.05, l - 0.03, 0.12)); K.move(lug, y=-0.015)   (reaches y = -l/2)
      - hole = K.cylinder(name, radius=0.035, depth=0.1, segments=10, axis="X"); K.move(hole, y=-0.025); K.boolean(lug, hole)
      - K.boolean(plate, lug, op="UNION")
    """
    w, l, h = bp["size"]
    name = "tow_hook"

    # Mounting plate on +Y side (sits against the hull)
    plate = K.box(name, (w, 0.04, h), bevel=0.005, bevel_segments=1)
    K.move(plate, y=l / 2 - 0.02)

    # Lug sticking toward -Y
    lug = K.box(name, (0.05, l - 0.03, 0.12))
    K.move(lug, y=-0.015)

    # Hole through the lug (cylinder along X axis)
    hole = K.cylinder(name, radius=0.035, depth=0.1, segments=10, axis="X")
    K.move(hole, y=-0.025)
    K.boolean(lug, hole)

    # Union lug into plate
    K.boolean(plate, lug, op="UNION")

    return plate
