def build_hull_upper(bp: PartSpec) -> Object:
    """Upper hull deck overhanging the tracks: long heavy shallow glacis, chamfered top side edges, two shallow panel grooves on the engine deck.

    Input:  bp["size"] = [3.7, 7.6, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.08), (-hy + 2.2, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (heavy glacis: front 2.2 m slopes down to 0.08 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - deck panel grooves: for y in (1.6, 2.7): g = K.box(name, (w * 0.6, 0.03, 0.04)); K.move(g, y=y, z=hz); K.boolean(body, g)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2
    name = bp["id"]

    # Side profile: heavy glacis, front 2.2 m slopes down to 0.08 m at the nose
    pts = [(-hy, -hz), (-hy, -hz + 0.08), (-hy + 2.2, hz), (hy, hz), (hy, -hz)]
    body = K.profile(name, pts, depth=w, axis="X")

    # 0.15 m chamfers along both top side edges
    for sx in (-1, 1):
        c = K.box(f"{name}_chamfer", (0.212, l * 1.2, 0.212))
        K.rotate(c, y_deg=45)
        K.move(c, x=sx * w / 2, z=hz)
        K.boolean(body, c)

    # Two shallow panel grooves across the engine deck
    for y in (1.6, 2.7):
        g = K.box(f"{name}_groove", (w * 0.6, 0.03, 0.04))
        K.move(g, y=y, z=hz)
        K.boolean(body, g)

    return body
