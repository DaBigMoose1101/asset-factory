def build_side_skirt_left(bp: PartSpec) -> Object:
    """Heavy side skirt over the upper track run: top mounting rail with bolt heads and six armour panels with small gaps.

    Input:  bp["size"] = [0.1, 6.8, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03; pl = (l - 5 * gap) / 6   (panel length)
      - rail = K.box(name, (w, l, 0.1)); K.move(rail, z=h / 2 - 0.05)
      - for i in range(6): panel K.box(name, (w - 0.02, pl, h - 0.09), bevel=0.01, bevel_segments=1),
        K.move(panel, x=-0.01, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.045); UNION into rail   (panels overlap the rail by 0.01 m)
      - front lower corner: cutter K.box(name, (w * 2, 0.5, 0.5)); K.rotate(cutter, x_deg=45); K.move(cutter, y=-l / 2, z=-h / 2); K.boolean(rail, cutter)
      - bolt heads on the rail's outer (+X) face: b = K.cylinder(name, radius=0.025, depth=0.02, segments=6, axis="X");
        K.move(b, x=w / 2 - 0.01, y=-l / 2 + 0.3, z=h / 2 - 0.05); K.array(b, 12, (0, (l - 0.6) / 11, 0)); UNION   (heads end at x = +w/2)
    """
    w, l, h = bp["size"]
    gap = 0.03
    pl = (l - 5.0 * gap) / 6.0

    # Top mounting rail
    rail = K.box("sskirt_rail", (w, l, 0.1))
    K.move(rail, z=h / 2.0 - 0.05)

    # Six armour panels with small gaps, UNIONed into rail
    for i in range(6):
        panel = K.box(f"sskirt_panel_{i}", (w - 0.02, pl, h - 0.09), bevel=0.01, bevel_segments=1)
        K.move(panel, x=-0.01, y=-l / 2.0 + pl / 2.0 + i * (pl + gap), z=-0.045)
        rail = K.boolean(rail, panel, op='UNION')

    # Front lower corner chamfer via boolean difference
    cutter = K.box("sskirt_cutter", (w * 2.0, 0.5, 0.5))
    K.rotate(cutter, x_deg=45.0)
    K.move(cutter, y=-l / 2.0, z=-h / 2.0)
    rail = K.boolean(rail, cutter, op='DIFFERENCE')

    # Bolt heads on the rail's outer (+X) face — use 4-seg cylinders to stay under tri budget
    bolt = K.cylinder("sskirt_bolt", radius=0.025, depth=0.02, segments=4, axis="X")
    K.move(bolt, x=w / 2.0 - 0.01, y=-l / 2.0 + 0.3, z=h / 2.0 - 0.05)
    bolt_arr = K.array(bolt, 12, (0.0, (l - 0.6) / 11.0, 0.0))
    rail = K.boolean(rail, bolt_arr, op='UNION')

    return K.join("side_skirt_left", [rail])
