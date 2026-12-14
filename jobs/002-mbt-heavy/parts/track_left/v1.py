def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.65, 7.4, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 2000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.08 (belt thickness); c = l / 2 - r
      - def stadium(rad: float) -> list[tuple[float, float]]: 12 segments per end; front arc (-c - rad*sin(a), rad*cos(a))
        for a in 0..pi, rear arc (c + rad*sin(a), -rad*cos(a)) for a in 0..pi   (13 points each, (y, z), no duplicates)
      - belt = K.profile(name, stadium(R), depth=w, axis="X")
      - hole = K.profile(name, stadium(R - t), depth=w * 1.5, axis="X"); K.boolean(belt, hole)   (open loop: wheels show through)
      - grousers: n = int(2 * c / 0.2) + 1
        bottom: g = K.box(name, (w, 0.07, 0.04)); K.move(g, y=-c, z=-R - 0.01); K.array(g, n, (0, 2 * c / (n - 1), 0)); UNION into belt
        top:    same with z=+R + 0.01; UNION   (grousers stick out 0.03 m, so the bbox reaches +/- h/2)
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03
    t = 0.08
    c = l / 2 - r

    def stadium(rad):
        points = []
        # Front arc (left semicircle): 13 points
        for i in range(13):
            a = math.pi * i / 12
            y = -c - rad * math.sin(a)
            z = rad * math.cos(a)
            points.append((y, z))
        # Bottom straight: endpoint (c, -rad)
        points.append((c, -rad))
        # Rear arc (right semicircle): 12 points (skip first to avoid duplicate)
        for i in range(1, 13):
            a = math.pi * i / 12
            y = c + rad * math.sin(a)
            z = -rad * math.cos(a)
            points.append((y, z))
        # Top straight: endpoint (-c, rad) connects back to start
        points.append((-c, rad))
        return points

    name = bp.get("id", "track_left")

    # Belt: stadium profile extruded along X
    belt = K.profile(name + "_belt", stadium(R), depth=w, axis="X")

    # Inner hole: smaller stadium profile, extruded slightly wider to ensure clean boolean
    hole = K.profile(name + "_hole", stadium(R - t), depth=w * 1.5, axis="X")
    K.boolean(belt, hole, op="DIFFERENCE")

    # Grouser bars
    n = int(2 * c / 0.2) + 1
    spacing = 2 * c / (n - 1)

    # Bottom grousers
    g_bottom = K.box(name + "_grouser_bottom", (w, 0.07, 0.04))
    K.move(g_bottom, y=-c, z=-R - 0.01)
    K.array(g_bottom, n, (0, spacing, 0))
    K.boolean(belt, g_bottom, op="UNION")

    # Top grousers
    g_top = K.box(name + "_grouser_top", (w, 0.07, 0.04))
    K.move(g_top, y=-c, z=R + 0.01)
    K.array(g_top, n, (0, spacing, 0))
    K.boolean(belt, g_top, op="UNION")

    return K.join(name, [belt])
