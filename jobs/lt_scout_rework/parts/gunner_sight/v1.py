def build_gunner_sight(bp: PartSpec) -> Object:
    """Gunner sight housing: box with a sloped top-front edge and a recessed window on its front (-Y) face.

    Input:  bp["size"] = [0.25, 0.3, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (hy, -hz), (hy, hz), (-hy + 0.1, hz), (-hy, hz - 0.07)
        -> K.profile(name, points, depth=w, axis="X")   (sloped top-front edge)
      - window: cut = K.box(name, (w - 0.06, 0.06, 0.07)); K.move(cut, y=-hy, z=0.0); K.boolean(body, cut)   (0.03 m deep)
      - K.bevel_edges(body, 0.008, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Main body: extrude a 5-point side profile along X to get sloped top-front edge
    points = [
        (-hy, -hz),
        (hy, -hz),
        (hy, hz),
        (-hy + 0.1, hz),
        (-hy, hz - 0.07)
    ]
    body = K.profile("gunner_sight_body", points, depth=w, axis="X")

    # Recessed window cut on the front (-Y) face
    cut = K.box("gunner_sight_window_cut", (w - 0.06, 0.06, 0.07))
    K.move(cut, y=-hy, z=0.0)
    K.boolean(body, cut)

    # Soften edges
    K.bevel_edges(body, 0.008, segments=1)

    return body
