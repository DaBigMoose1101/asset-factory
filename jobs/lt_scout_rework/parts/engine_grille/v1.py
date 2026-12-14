def build_engine_grille(bp: PartSpec) -> Object:
    """Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.

    Input:  bp["size"] = [1.4, 1.3, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.02)); K.move(plate, z=-h / 2 + 0.01)
      - rim: four bars of height h, 0.04 wide, along the four edges (two of (w, 0.04, h) at y = +/-(l/2 - 0.02),
        two of (0.04, l, h) at x = +/-(w/2 - 0.02)); UNION each into plate
      - slats: s = K.box(name, (w - 0.08, 0.09, 0.015)); K.rotate(s, x_deg=30); K.move(s, y=-l/2 + 0.1, z=0.0);
        K.array(s, 10, (0, (l - 0.2) / 9, 0)); UNION into plate   (slats stay inside the rim height)
    """
    w, l, h = bp["size"]
    name = "engine_grille"

    # --- base plate ---
    plate = K.box(name, (w, l, 0.02))
    K.move(plate, z=-h / 2 + 0.01)

    # --- raised rim: four bars, 0.04 m wide, height h ---
    # two bars along the long Y edges
    for y_pos in [-(l / 2 - 0.02), (l / 2 - 0.02)]:
        bar = K.box(name + "_rim_y", (w, 0.04, h))
        K.move(bar, y=y_pos)
        plate = K.boolean(plate, bar, op="UNION")

    # two bars along the short X edges
    for x_pos in [-(w / 2 - 0.02), (w / 2 - 0.02)]:
        bar = K.box(name + "_rim_x", (0.04, l, h))
        K.move(bar, x=x_pos)
        plate = K.boolean(plate, bar, op="UNION")

    # --- tilted louvre slats ---
    slats = []
    spacing = (l - 0.2) / 9
    for i in range(10):
        s = K.box(name + "_slat", (w - 0.08, 0.09, 0.015))
        K.rotate(s, x_deg=30)
        K.move(s, y=-l / 2 + 0.1 + i * spacing, z=0.0)
        slats.append(s)
    slats_obj = K.join(name + "_slats", slats)
    plate = K.boolean(plate, slats_obj, op="UNION")

    K.shade_auto(plate)
    return plate
