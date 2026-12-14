def build_receiver_body(bp: PartSpec) -> Object:
    """Bullpup receiver shell, a side-profile extrusion: slim front over the trigger, deeper stock section at the rear, ejection port on the right (-X) side behind the grip, selector on the left (+X) side, three shallow grooves along each rear side.

    Input:  bp["size"] = [0.065, 0.62, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2   (part frame: z = -0.04 is the underside ahead of the magazine)
      - side outline (y, z): (-hy, hz), (hy, hz), (hy, -hz), (0.19, -hz), (0.17, -0.04), (-hy + 0.06, -0.04), (-hy, -0.01)
        -> body = K.profile(name, points, depth=w - 0.004, axis="X")   (slim front, deeper stock section at the rear)
      - magazine opening: cut = K.box(name, (0.028, 0.078, 0.06)); K.move(cut, y=0.13, z=-0.04); K.boolean(body, cut)
      - top edge chamfers: for sx in (-1, 1): c = K.box(name, (0.014, l * 1.2, 0.014)); K.rotate(c, y_deg=45); K.move(c, x=sx * (w - 0.004) / 2, z=hz); K.boolean(body, c)
      - ejection port on the right (-X) side: cut = K.box(name, (0.02, 0.07, 0.025)); K.move(cut, x=-(w - 0.004) / 2, y=0.08, z=0.03); K.boolean(body, cut)
      - rear side grooves: for sx in (-1, 1) and z in (-0.045, -0.025, -0.005): g = K.box(name, (0.006, 0.12, 0.006)); K.move(g, x=sx * (w - 0.004) / 2, y=0.21, z=z); K.boolean(body, g)
      - selector lever on the left (+X) side: s = K.box(name, (0.004, 0.025, 0.008)); K.rotate(s, x_deg=20); K.move(s, x=w / 2 - 0.002, y=-0.03, z=0.0); UNION   (reaches x = +w/2)
      - K.bevel_edges(body, 0.003, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # 1. Side profile extrusion along X
    points = [
        (-hy, hz),
        (hy, hz),
        (hy, -hz),
        (0.19, -hz),
        (0.17, -0.04),
        (-hy + 0.06, -0.04),
        (-hy, -0.01),
    ]
    depth = w - 0.004
    body = K.profile("receiver_body_profile", points, depth=depth, axis="X")

    # 2. Magazine opening cut (bottom, rear-center)
    cut_mag = K.box("receiver_body_mag_cut", (0.028, 0.078, 0.06))
    K.move(cut_mag, y=0.13, z=-0.04)
    K.boolean(body, cut_mag)

    # 3. Top edge chamfers (two 45° boxes on top edges)
    for sx in (-1, 1):
        chamfer = K.box("receiver_body_chamfer", (0.014, l * 1.2, 0.014))
        K.rotate(chamfer, y_deg=45)
        K.move(chamfer, x=sx * depth / 2, z=hz)
        K.boolean(body, chamfer)

    # 4. Ejection port on right (-X) side
    cut_eject = K.box("receiver_body_eject_cut", (0.02, 0.07, 0.025))
    K.move(cut_eject, x=-depth / 2, y=0.08, z=0.03)
    K.boolean(body, cut_eject)

    # 5. Rear side grooves (three on each side)
    for sx in (-1, 1):
        for gz in (-0.045, -0.025, -0.005):
            groove = K.box("receiver_body_groove", (0.006, 0.12, 0.006))
            K.move(groove, x=sx * depth / 2, y=0.21, z=gz)
            K.boolean(body, groove)

    # 6. Selector lever on left (+X) side (UNION)
    selector = K.box("receiver_body_selector", (0.004, 0.025, 0.008))
    K.rotate(selector, x_deg=20)
    K.move(selector, x=w / 2 - 0.002, y=-0.03, z=0.0)
    K.boolean(body, selector, op="UNION")

    # 7. Bevel edges
    K.bevel_edges(body, 0.003, segments=1)

    return body
