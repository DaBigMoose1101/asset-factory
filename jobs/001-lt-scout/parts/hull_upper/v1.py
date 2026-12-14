def build_hull_upper(bp: PartSpec) -> Object:
    """Low upper hull deck overhanging the tracks, long shallow glacis, chamfered sides, raised engine grille.

    Input:  bp["size"] = [2.8, 5.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2; zt = hz - 0.06 (deck top; the grille adds the last 0.06)
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.1), (-hy + 1.4, zt), (hy, zt), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (glacis: front 1.4 m slopes down to 0.1 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(size=(0.212, l * 1.2, 0.212)), K.rotate(y_deg=45),
        K.move(x=sx * w / 2, z=zt), K.boolean(body, cutter)   (removes a 0.15 m chamfer along each top side edge)
      - engine grille: K.box(size=(1.4, 1.2, 0.08)) moved to (0, hy - 0.8, zt + 0.02) so its top is at hz;
        K.boolean(body, grille, op="UNION")
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    zt = hz - 0.06  # deck top; the grille adds the last 0.06 to reach hz

    # Side profile with glacis - extruded along X
    points = [
        (-hy, -hz),
        (-hy, -hz + 0.1),
        (-hy + 1.4, zt),
        (hy, zt),
        (hy, -hz),
    ]
    body = K.profile("hull_upper_profile", points, depth=w, axis="X")

    # Side chamfers: 45° rotated boxes cut into top side edges
    for sx in (-1, 1):
        cutter = K.box("chamfer_cutter", size=(0.212, l * 1.2, 0.212))
        K.rotate(cutter, y_deg=45)
        K.move(cutter, x=sx * w / 2, z=zt)
        body = K.boolean(body, cutter, op="DIFFERENCE")

    # Engine grille block at the rear top, unioned into body
    grille = K.box("engine_grille", size=(1.4, 1.2, 0.08))
    K.move(grille, x=0, y=hy - 0.8, z=zt + 0.02)
    body = K.boolean(body, grille, op="UNION")

    return K.join("hull_upper", [body])
