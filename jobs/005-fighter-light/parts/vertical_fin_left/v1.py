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
