def build_stock(bp: PartSpec) -> Object:
    """Skeleton stock: side-profile frame with a large cut-out window in the middle, a raised cheek riser on top, bevelled edges.

    Input:  bp["size"] = [0.06, 0.28, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy - 0.04, hz), (hy, hz - 0.02), (hy, -hz), (-hy + 0.08, -hz), (-hy, -hz + 0.07)
        -> frame = K.profile(name, points, depth=w - 0.012, axis="X")
      - window: cut = K.box(name, (w, 0.15, 0.06), bevel=0.01, bevel_segments=1); K.move(cut, y=0.01, z=-0.01); K.boolean(frame, cut)
      - cheek riser = K.box(name, (w, 0.12, 0.025), bevel=0.006, bevel_segments=1); K.move(it, y=-0.02, z=hz - 0.0125); K.boolean(frame, it, op="UNION")   (full width, top at +h/2)
      - K.bevel_edges(frame, 0.004, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z) coordinates, extruded along X
    points = [
        (-hy, hz),
        (hy - 0.04, hz),
        (hy, hz - 0.02),
        (hy, -hz),
        (-hy + 0.08, -hz),
        (-hy, -hz + 0.07),
    ]
    frame = K.profile("stock_frame", points, depth=w - 0.012, axis="X")

    # Window cut-out in the middle of the frame
    cut = K.box("stock_window_cut", (w - 0.002, 0.14, 0.05), bevel=0.008, bevel_segments=1)
    K.move(cut, y=0.01, z=-0.01)
    K.boolean(frame, cut)

    # Cheek riser on top (UNION with frame) - built as a separate piece and joined
    riser = K.box("stock_cheek_riser", (w - 0.002, 0.12, 0.025), bevel=0.006, bevel_segments=1)
    K.move(riser, y=-0.02, z=hz - 0.0125)
    frame = K.join("stock_assembled", [frame, riser])
    K.delete(riser)

    # Bevel edges for machined look
    K.bevel_edges(frame, 0.003, segments=1)

    return frame
