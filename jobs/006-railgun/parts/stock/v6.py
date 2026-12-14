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
    half_w = w / 2 - 0.001

    # Build frame from boxes to avoid profile degenerate faces
    # Top bar
    top = K.box("stock_top", (w - 0.002, 0.14, 0.025), bevel=0.003, bevel_segments=1)
    K.move(top, y=-0.07, z=hz - 0.0125)

    # Right side
    right = K.box("stock_right", (w - 0.002, 0.08, 0.09), bevel=0.003, bevel_segments=1)
    K.move(right, y=0.10, z=-0.02)

    # Bottom bar
    bottom = K.box("stock_bottom", (w - 0.002, 0.14, 0.025), bevel=0.003, bevel_segments=1)
    K.move(bottom, y=-0.07, z=-hz + 0.0125)

    # Left side (vertical section)
    left = K.box("stock_left", (w - 0.002, 0.06, 0.07), bevel=0.003, bevel_segments=1)
    K.move(left, y=-0.11, z=-0.035)

    # Join all parts
    frame = K.join("stock_frame", [top, right, bottom, left])

    # Window cut-out
    cut = K.box("stock_window_cut", (w - 0.002, 0.14, 0.05), bevel=0.008, bevel_segments=1)
    K.move(cut, y=0.01, z=-0.01)
    K.boolean(frame, cut)

    # Cheek riser on top
    riser = K.box("stock_cheek_riser", (w - 0.002, 0.12, 0.025), bevel=0.006, bevel_segments=1)
    K.move(riser, y=-0.02, z=hz - 0.0125)
    K.boolean(frame, riser, op="UNION")

    # Bevel edges
    K.bevel_edges(frame, 0.003, segments=1)

    return frame
