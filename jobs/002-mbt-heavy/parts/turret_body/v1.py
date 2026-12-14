def build_turret_body(bp: PartSpec) -> Object:
    """Main turret block: wide flat plan with chamfered front corners, sides leaning in, front face sloped back.

    Input:  bp["size"] = [3, 3, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - plan outline (x, y): (-hx + 0.4, -hy), (hx - 0.4, -hy), (hx, -hy + 0.4), (hx, hy), (-hx, hy), (-hx, -hy + 0.4)
        -> K.profile(name, points, depth=h, axis="Z")   (front corners chamfered 0.4 m)
      - K.taper(ob, axis="Z", factor=0.85)   (sides lean in; the base keeps the full size)
      - front face slope: cutter K.box(name, (w * 1.2, 0.42, 0.42)); K.rotate(cutter, x_deg=45); K.move(cutter, y=-hy, z=hz); K.boolean(ob, cutter)
        (removes about 0.3 m from the top front edge)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # 1. Plan outline with chamfered front corners, extruded along Z
    points = [
        (-hx + 0.4, -hy),
        (hx - 0.4, -hy),
        (hx, -hy + 0.4),
        (hx, hy),
        (-hx, hy),
        (-hx, -hy + 0.4),
    ]
    ob = K.profile("turret_body_profile", points, depth=h, axis="Z")

    # 2. Taper: sides lean in toward top (factor=0.85)
    K.taper(ob, axis="Z", factor=0.85)

    # 3. Front face slope via boolean cutter
    # The cutter is a box that, when rotated 45° and positioned, slices the front top edge
    cutter = K.box("turret_slope_cutter", (w * 1.2, 0.42, 0.42))
    K.rotate(cutter, x_deg=45)
    K.move(cutter, y=-hy, z=hz)
    K.boolean(ob, cutter, op="DIFFERENCE", solver="EXACT")

    # 4. Bevel edges for softer look
    K.bevel_edges(ob, 0.02, segments=1)

    return ob
