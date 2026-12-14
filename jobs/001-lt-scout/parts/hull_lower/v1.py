def build_hull_lower(bp: PartSpec) -> Object:
    """Lower hull tub between the tracks: one side-profile extrusion across the full width.

    Input:  bp["size"] = [2, 5.6, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.2, -hz), (-hy + 0.6, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
      - K.assign(ob, K.material("armor_olive")) is done by the runner; skip it
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z) — front to rear to bottom rear to bottom front
    points = [
        (-hy, hz),       # top front
        (hy, hz),        # top rear
        (hy - 0.2, -hz), # bottom rear (0.2m in front of top rear)
        (-hy + 0.6, -hz),# bottom front (0.6m behind top front)
    ]

    ob = K.profile("hull_lower_profile", points, depth=w, axis="X")
    K.bevel_edges(ob, 0.02, segments=1)
    return ob
