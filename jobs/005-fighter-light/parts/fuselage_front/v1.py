def build_fuselage_front(bp: PartSpec) -> Object:
    """Chiselled nose section: the intersection of a side profile (nose point low, top rising to the cockpit, chin sloping down) and a plan profile (pointed nose widening to the full width), with panel grooves.

    Input:  bp["size"] = [1.8, 5.5, 1.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - side outline (y, z): (-hy, -0.25), (-hy + 2.2, hz), (hy, hz), (hy, -hz), (-hy + 2.5, -hz)
        -> side = K.profile(name, points, depth=w * 1.2, axis="X")   (nose point low, chin slope underneath)
      - plan outline (x, y): (0, -hy), (0.6 * hx, -hy + 2.0), (hx, -hy + 3.5), (hx, hy), (-hx, hy), (-hx, -hy + 3.5), (-0.6 * hx, -hy + 2.0)
        -> plan = K.profile(name, points, depth=h * 1.2, axis="Z")
      - K.boolean(side, plan, op="INTERSECT")   (chiselled faceted nose)
      - panel grooves (0.03 m wide, 0.01 m deep) around the body at y in (0.6, 2.2):
        top strip K.box(name, (w * 1.3, 0.03, 0.02)) at (0, y, hz); side strips K.box(name, (0.02, 0.03, h * 1.3)) at (+/- hx, y, 0); DIFFERENCE each
      - K.bevel_edges(side, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Side profile: points in (y, z), extruded along X with depth = w * 1.2
    side_points = [
        (-hy, -0.25),
        (-hy + 2.2, hz),
        (hy, hz),
        (hy, -hz),
        (-hy + 2.5, -hz)
    ]
    side = K.profile("fuselage_front_side", side_points, depth=w * 1.2, axis="X")

    # Plan profile: points in (x, y), extruded along Z with depth = h * 1.2
    plan_points = [
        (0, -hy),
        (0.6 * hx, -hy + 2.0),
        (hx, -hy + 3.5),
        (hx, hy),
        (-hx, hy),
        (-hx, -hy + 3.5),
        (-0.6 * hx, -hy + 2.0)
    ]
    plan = K.profile("fuselage_front_plan", plan_points, depth=h * 1.2, axis="Z")

    # Boolean intersection to get the chiselled faceted nose
    body = K.boolean(side, plan, op="INTERSECT")

    # Panel grooves at y = 0.6 and y = 2.2
    for y in (0.6, 2.2):
        # Top strip groove
        top_groove = K.box("fuselage_front_groove_top", (w * 1.3, 0.03, 0.02))
        K.move(top_groove, 0.0, y, hz)
        body = K.boolean(body, top_groove, op="DIFFERENCE")

        # Left side strip groove
        left_groove = K.box("fuselage_front_groove_left", (0.02, 0.03, h * 1.3))
        K.move(left_groove, hx, y, 0.0)
        body = K.boolean(body, left_groove, op="DIFFERENCE")

        # Right side strip groove
        right_groove = K.box("fuselage_front_groove_right", (0.02, 0.03, h * 1.3))
        K.move(right_groove, -hx, y, 0.0)
        body = K.boolean(body, right_groove, op="DIFFERENCE")

    # Bevel the edges
    K.bevel_edges(body, 0.02, segments=1)

    return body
