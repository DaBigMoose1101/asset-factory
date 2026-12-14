def build_power_pack(bp: PartSpec) -> Object:
    """Backpack power unit: box with bevelled rear edges, two vent grilles on its rear (+Y) face, two exhaust stacks on top.

    Input:  bp["size"] = [0.75, 0.4, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h - 0.12), bevel=0.04, bevel_segments=2); K.move(body, z=-0.06)
      - vents on the rear (+Y) face: for sx in (-1, 1): cut = K.box(name, (0.25, 0.06, 0.3)); K.move(cut, x=sx * 0.18, y=l / 2, z=-0.08); K.boolean(body, cut)
        slats: s = K.box(name, (0.23, 0.03, 0.015)); K.rotate(s, x_deg=30); K.move(s, x=sx * 0.18, y=l / 2 - 0.02, z=-0.2);
        K.array(s, 6, (0, 0, 0.048)); UNION   (slats stay inside the recess)
      - exhaust stacks: for sx in (-1, 1): K.tube(name, radius_outer=0.05, radius_inner=0.035, depth=0.14, segments=10, axis="Z")
        moved to (sx * 0.2, 0.05, h / 2 - 0.07); UNION   (tops at +h/2, bases sunk into the body)
    """
    w, l, h = bp["size"]
    name = "power_pack"

    # Main body: box with bevelled rear edges, shifted down so top is at +h/2
    body = K.box(f"{name}_body", (w, l, h - 0.12), bevel=0.04, bevel_segments=2)
    K.move(body, z=-0.06)

    # Vent grilles on rear (+Y) face and their slats
    for sx in (-1, 1):
        # Recess cut (DIFFERENCE)
        cut = K.box(f"{name}_cut_{sx}", (0.25, 0.06, 0.3))
        K.move(cut, x=sx * 0.18, y=l / 2, z=-0.08)
        K.boolean(body, cut)

        # Slats inside the recess (UNION)
        s = K.box(f"{name}_slat_{sx}", (0.23, 0.03, 0.015))
        K.rotate(s, x_deg=30)
        K.move(s, x=sx * 0.18, y=l / 2 - 0.02, z=-0.2)
        s = K.array(s, 6, (0, 0, 0.048))
        K.boolean(body, s, op='UNION')

    # Exhaust stacks on top (UNION)
    for sx in (-1, 1):
        stack = K.tube(f"{name}_stack_{sx}", radius_outer=0.05, radius_inner=0.035,
                       depth=0.14, segments=10, axis="Z")
        K.move(stack, x=sx * 0.2, y=0.05, z=h / 2 - 0.07)
        K.boolean(body, stack, op='UNION')

    return K.join(name, [body])
