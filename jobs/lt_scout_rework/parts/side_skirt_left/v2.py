def build_side_skirt_left(bp: PartSpec) -> Object:
    """Side skirt hanging over the upper track run: top mounting rail and four armour panels with small gaps.

    Input:  bp["size"] = [0.06, 4.6, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03; pl = (l - 3 * gap) / 4   (panel length)
      - rail = K.box(name, (w, l, 0.08)); K.move(rail, z=h / 2 - 0.04)
      - for i in range(4): panel K.box(name, (w, pl, h - 0.07), bevel=0.01, bevel_segments=1),
        K.move(panel, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.035); UNION into rail   (panels overlap the rail by 0.01 m)
      - front lower corner: cutter K.box(name, (w * 2, 0.4, 0.4)); K.rotate(cutter, x_deg=45);
        K.move(cutter, y=-l / 2, z=-h / 2); K.boolean(rail, cutter)
    """
    w, l, h = bp["size"]
    gap = 0.03
    pl = (l - 3 * gap) / 4  # panel length

    # Top mounting rail
    rail = K.box("side_skirt_rail", (w, l, 0.08))
    K.move(rail, z=h / 2 - 0.04)

    # Four armor panels
    panels = []
    for i in range(4):
        panel = K.box(f"side_skirt_panel_{i}", (w, pl, h - 0.07), bevel=0.01, bevel_segments=1)
        K.move(panel, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.035)
        panels.append(panel)

    # Join panels together first
    panels_joined = K.join("side_skirt_panels", panels)

    # UNION panels into rail
    rail = K.boolean(rail, panels_joined, op='UNION', solver='MANIFOLD')

    # Front lower corner chamfer via boolean
    cutter = K.box("corner_cutter", (w * 2, 0.4, 0.4))
    K.rotate(cutter, x_deg=45)
    K.move(cutter, y=-l / 2, z=-h / 2)
    rail = K.boolean(rail, cutter, op='DIFFERENCE', solver='MANIFOLD')

    return K.join("side_skirt_left", [rail])
