def build_hull_lower(bp: PartSpec) -> Object:
    """Lower hull tub between the tracks, a side-profile extrusion across the full width.

    Input:  bp["size"] = [2.4, 7.2, 0.85] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.25, -hz), (-hy + 0.7, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (lower front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z) space, extruded along X
    points = [
        (-hy, hz),       # top-rear corner
        (hy, hz),        # top-front corner
        (hy - 0.25, -hz), # bottom-front corner (slightly inset)
        (-hy + 0.7, -hz), # bottom-rear corner (more inset, steeper front slope)
    ]

    ob = K.profile("hull_lower_body", points, depth=w, axis="X")
    K.bevel_edges(ob, 0.02, segments=1)
    return K.join("hull_lower", [ob])
