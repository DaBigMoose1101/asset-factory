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

    name = bp.get("id", "track_left")

    # Build outer belt from primitives:
    # Two half-cylinders at front and rear, two boxes for top/bottom straights
    # Front arc: half-cylinder centered at y=-c
    front_cyl = K.cylinder(name + "_front", R, w, segments=24, axis='Y')
    K.move(front_cyl, y=-c)

    # Rear arc: half-cylinder centered at y=+c
    rear_cyl = K.cylinder(name + "_rear", R, w, segments=24, axis='Y')
    K.move(rear_cyl, y=c)

    # Top straight box
    top_box = K.box(name + "_top", (w, 2 * c, R - (R - 0.0)))
    # Actually, the top straight is the region between the two arcs at the top
    # The straights connect the top of the front arc to the top of the rear arc
    # Front arc top: (y=-c, z=R), rear arc top: (y=c, z=R)
    # The straight section is a box from y=-c to y=c, z from 0 to R
    # But we need to be careful about overlap with the cylinders

    # Let me use a different approach: build the full belt as a solid, then boolean out the hole
    # The belt is a stadium shape extruded along X

    # Use profile but with more care
    def stadium(rad):
        points = []
        # Front arc (left semicircle): 13 points, a=0 to a=pi
        for i in range(13):
            a = math.pi * i / 12
            y = -c - rad * math.sin(a)
            z = rad * math.cos(a)
            points.append((y, z))
        # Rear arc (right semicircle): 13 points, a=0 to a=pi
        for i in range(13):
            a = math.pi * i / 12
            y = c + rad * math.sin(a)
            z = -rad * math.cos(a)
            points.append((y, z))
        return points

    belt = K.profile(name + "_belt", stadium(R), depth=w, axis="X")

    # Inner hole: smaller stadium profile
    hole = K.profile(name + "_hole", stadium(R - t), depth=w * 1.5, axis="X")
    K.boolean(belt, hole, op="DIFFERENCE", solver="EXACT")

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
