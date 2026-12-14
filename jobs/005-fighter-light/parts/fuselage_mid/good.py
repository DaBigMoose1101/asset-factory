def build_fuselage_mid(bp: PartSpec) -> Object:
    """Mid fuselage: hexagonal cross-section extruded along Y with chamfered corners, slightly narrower at the rear, two panel grooves around it.

    Input:  bp["size"] = [2.4, 5, 1.8] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2, h / 2
      - hexagonal front outline (x, z): (-hx + 0.3, -hz), (hx - 0.3, -hz), (hx, -hz + 0.5), (hx, hz - 0.4), (hx - 0.4, hz), (-hx + 0.4, hz), (-hx, hz - 0.4), (-hx, -hz + 0.5)
        -> body = K.profile(name, points, depth=l, axis="Y")
      - K.taper(body, axis="Y", factor=0.85)   (rear end narrower; the front keeps the full size)
      - panel grooves: for y in (-1.0, 1.0): cut four strips as for the nose (0.03 m wide, 0.02 m deep) on the top, bottom and both sides
      - K.bevel_edges(body, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hx, hz = w / 2, h / 2

    # Hexagonal front outline (x, z), extruded along Y
    hex_points = [
        (-hx + 0.3, -hz),
        (hx - 0.3, -hz),
        (hx, -hz + 0.5),
        (hx, hz - 0.4),
        (hx - 0.4, hz),
        (-hx + 0.4, hz),
        (-hx, hz - 0.4),
        (-hx, -hz + 0.5),
    ]
    body = K.profile("fuselage_mid_body", hex_points, depth=l, axis="Y")

    # Taper the rear end (+Y) to be narrower
    K.taper(body, axis="Y", factor=0.85)

    # Panel grooves at y = -1.0 and y = 1.0
    for y_pos in (-1.0, 1.0):
        # Top groove: spans full width, 0.03 wide along Y, 0.02 deep into Z
        top_groove = K.box("fuselage_mid_groove_top", (w * 1.1, 0.03, 0.02))
        K.move(top_groove, 0.0, y_pos, hz)
        body = K.boolean(body, top_groove, op="DIFFERENCE")

        # Bottom groove
        bottom_groove = K.box("fuselage_mid_groove_bottom", (w * 1.1, 0.03, 0.02))
        K.move(bottom_groove, 0.0, y_pos, -hz)
        body = K.boolean(body, bottom_groove, op="DIFFERENCE")

        # Right side groove (+X): spans full height, 0.03 wide along Y, 0.02 deep into X
        right_groove = K.box("fuselage_mid_groove_right", (0.02, 0.03, h * 1.1))
        K.move(right_groove, hx, y_pos, 0.0)
        body = K.boolean(body, right_groove, op="DIFFERENCE")

        # Left side groove (-X)
        left_groove = K.box("fuselage_mid_groove_left", (0.02, 0.03, h * 1.1))
        K.move(left_groove, -hx, y_pos, 0.0)
        body = K.boolean(body, left_groove, op="DIFFERENCE")

    # Bevel the sharp edges
    K.bevel_edges(body, 0.02, segments=1)

    return body
