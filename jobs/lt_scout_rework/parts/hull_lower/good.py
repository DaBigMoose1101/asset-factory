def build_hull_lower(bp: PartSpec) -> Object:
    """Lower hull tub between the tracks, a side-profile extrusion across the full width.

    Input:  bp["size"] = [2, 5.6, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.2, -hz), (-hy + 0.6, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side profile outline in (y, z), extruded along X
    points = [
        (-hy, hz),           # front-top
        (hy, hz),            # rear-top
        (hy - 0.2, -hz),     # rear-bottom (angled in)
        (-hy + 0.6, -hz),    # front-bottom (angled in more)
    ]

    ob = K.profile("hull_lower_profile", points, depth=w, axis="X")
    K.bevel_edges(ob, 0.02, segments=1)
    return K.join("hull_lower", [ob])
