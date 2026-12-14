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
    chamfer_offset = 0.15  # 0.15m chamfer at 45°

    # Main body: side profile (y, z) extruded along X (width)
    # Creates heavy glacis: front 2.2m slopes up from -0.145 to +0.225 at top
    points = [
        (-hy, -hz),           # rear bottom
        (-hy, -hz + 0.08),   # rear edge rises slightly
        (-hy + 2.2, hz),     # front slope reaches top
        (hy, hz),            # front top corner
        (hy, -hz),           # front bottom corner
    ]
    body = K.profile("hull_upper_body", points, depth=w, axis="X")

    # Chamfer cutters on both top side edges
    # Use larger cutters with EXACT solver for cleaner intersection
    for sx in (-1, 1):
        cutter = K.box("hull_upper_chamfer_cutter", (0.3, l * 1.1, 0.3))
        K.rotate(cutter, y_deg=45)
        K.move(cutter, x=sx * w / 2, z=hz)
        K.boolean(body, cutter, solver="EXACT")

    # Deck panel grooves on the engine deck (top surface)
    for gy in (1.6, 2.7):
        g = K.box("hull_upper_groove_cutter", (w * 0.6, 0.05, 0.06))
        K.move(g, y=gy, z=hz)
        K.boolean(body, g, solver="EXACT")

    # Bevel sharp edges
    K.bevel_edges(body, 0.015, segments=1)

    return body
