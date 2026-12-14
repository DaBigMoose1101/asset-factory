def build_hull_upper(bp: PartSpec) -> Object:
    """Low upper hull deck overhanging the tracks, long shallow glacis, chamfered top side edges.

    Input:  bp["size"] = [2.8, 5.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.1), (-hy + 1.4, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (glacis: front 1.4 m slopes down to 0.1 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile for the hull shape (extruded along X)
    points = [
        (-hy, -hz),
        (-hy, -hz + 0.1),
        (-hy + 1.4, hz),
        (hy, hz),
        (hy, -hz),
    ]
    body = K.profile("hull_upper_body", points, depth=w, axis="X")

    # Side chamfers using boolean cutters on both top-side edges
    for sx in (-1, 1):
        cutter = K.box("hull_upper_chamfer_cutter", (0.212, l * 1.2, 0.212))
        K.rotate(cutter, y_deg=45)
        K.move(cutter, x=sx * w / 2, z=hz)
        K.boolean(body, cutter)

    # Bevel the sharp edges
    K.bevel_edges(body, 0.015, segments=1)

    return body
