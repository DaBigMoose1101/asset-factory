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
    # Front half-cylinder (left arc) centered at y=-c
    front_cyl = K.cylinder(name + "_front", R, w, segments=24, axis='Y')
    K.move(front_cyl, y=-c)

    # Rear half-cylinder (right arc) centered at y=+c
    rear_cyl = K.cylinder(name + "_rear", R, w, segments=24, axis='Y')
    K.move(rear_cyl, y=c)

    # Top straight box: connects the two arcs at the top
    # Extends from y=-c to y=c, z from 0 to R
    top_box = K.box(name + "_top", (w, 2 * c, R))
    K.move(top_box, z=R / 2)

    # Bottom straight box: connects the two arcs at the bottom
    # Extends from y=-c to y=c, z from -R to 0
    bot_box = K.box(name + "_bot", (w, 2 * c, R))
    K.move(bot_box, z=-R / 2)

    # Union all outer parts
    belt = K.join(name + "_belt", [front_cyl, rear_cyl, top_box, bot_box])

    # Now build the inner hole from smaller primitives (R_inner = R - t)
    R_inner = R - t

    # Front inner cylinder
    front_inner = K.cylinder(name + "_inner_front", R_inner, w * 1.1, segments=24, axis='Y')
    K.move(front_inner, y=-c)

    # Rear inner cylinder
    rear_inner = K.cylinder(name + "_inner_rear", R_inner, w * 1.1, segments=24, axis='Y')
    K.move(rear_inner, y=c)

    # Inner top box
    inner_top = K.box(name + "_inner_top", (w * 1.1, 2 * c, R_inner))
    K.move(inner_top, z=R_inner / 2)

    # Inner bottom box
    inner_bot = K.box(name + "_inner_bot", (w * 1.1, 2 * c, R_inner))
    K.move(inner_bot, z=-R_inner / 2)

    # Union all inner parts into one cutter
    hole = K.join(name + "_hole", [front_inner, rear_inner, inner_top, inner_bot])

    # Boolean difference: remove the inner hole from the belt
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
