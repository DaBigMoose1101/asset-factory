def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.5, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.07 (belt thickness)
      - stadium(rad): 12 segments per end; front arc (-c - rad*sin(a), rad*cos(a)) for a in 0..pi,
        rear arc (c + rad*sin(a), -rad*cos(a)) for a in 0..pi   (13 points each, (y, z), no duplicates)
      - belt = K.profile(name, stadium(R), depth=w, axis="X")
      - hole = K.profile(name, stadium(R - t), depth=w * 1.5, axis="X"); K.boolean(belt, hole)
      - grousers: n = int(2 * c / 0.485) + 1 (reduced count for triangle budget)
        bottom: g = K.box(name, (w, 0.06, 0.03)); K.move(g, y=-c, z=-R - 0.015); K.array(g, n, (0, 2*c/(n-1), 0)); UNION
        top:    same with z=+R + 0.015; UNION   (grousers stick out 0.03 m, bbox reaches exactly +/- h/2)
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03       # belt outer radius
    t = 0.07           # belt thickness
    c = l / 2 - r      # half straight section length

    name = bp["id"]

    def stadium(rad: float, segments: int = 12) -> list[tuple[float, float]]:
        """Generate a closed stadium outline in (y, z) with given radius."""
        pts = []
        # Front arc: top to bottom (segments+1 points, a=0..pi)
        for i in range(segments + 1):
            a = math.pi * i / segments
            pts.append((-c - rad * math.sin(a), rad * math.cos(a)))
        # Bottom straight: front to rear (segments+1 points, including endpoints)
        for i in range(segments + 1):
            y = -c + (2 * c) * i / segments
            pts.append((y, -rad))
        # Rear arc: bottom to top (segments+1 points, a=0..pi)
        for i in range(segments + 1):
            a = math.pi * i / segments
            pts.append((c + rad * math.sin(a), -rad * math.cos(a)))
        # Top straight: rear to front (segments+1 points, including endpoints)
        for i in range(segments + 1):
            y = c - (2 * c) * i / segments
            pts.append((y, rad))
        return pts

    # --- Belt body (outer stadium profile) ---
    belt = K.profile(name + "_belt", stadium(R), depth=w, axis="X")

    # --- Through hole (inner stadium profile) ---
    hole = K.profile(name + "_hole", stadium(R - t), depth=w * 1.5, axis="X")
    K.boolean(belt, hole)

    # --- Grouser bars (reduced count for triangle budget) ---
    n = int(2 * c / 0.485) + 1
    spacing = 2 * c / (n - 1)

    # Bottom grousers
    g = K.box(name + "_grouser", (w, 0.06, 0.03))
    K.move(g, y=-c, z=-R - 0.015)
    g = K.array(g, n, (0, spacing, 0))
    belt = K.boolean(belt, g, op="UNION")

    # Top grousers
    g = K.box(name + "_grouser_top", (w, 0.06, 0.03))
    K.move(g, y=-c, z=R + 0.015)
    g = K.array(g, n, (0, spacing, 0))
    belt = K.boolean(belt, g, op="UNION")

    return belt
