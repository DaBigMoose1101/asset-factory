def build_magazine(bp: PartSpec) -> Object:
    """Straight box magazine: tall box with rounded front and back edges, two vertical ribs on each side, a row of witness holes on the left (+X) side, a wider base plate.

    Input:  bp["size"] = [0.025, 0.075, 0.17] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (0.021, 0.07, h - 0.012), bevel=0.006, bevel_segments=2); K.move(body, z=0.006)
      - side ribs: for sx in (-1, 1) and y in (-0.018, 0.018): K.box(name, (0.002, 0.006, h - 0.04)) moved to (sx * 0.0115, y, 0.01); UNION   (reach x = +/- w/2)
      - witness holes on the +X side: h = K.cylinder(name, radius=0.003, depth=0.006, segments=8, axis="X"); K.move(h, x=0.0105, z=-0.05); K.array(h, 4, (0, 0, 0.03)); DIFFERENCE
      - base plate = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1); K.move(it, z=-h / 2 + 0.006); UNION
    """
    w, l, h = bp["size"]

    # --- Main body: tall box with rounded edges ---
    body = K.box("mag_body", (0.021, 0.07, h - 0.012), bevel=0.006, bevel_segments=2)
    K.move(body, z=0.006)

    # --- Side ribs: 4 vertical strips (2 on each side) ---
    ribs = []
    for sx in (-1, 1):
        for y_pos in (-0.018, 0.018):
            rib = K.box("mag_rib", (0.002, 0.006, h - 0.04))
            K.move(rib, x=sx * 0.0115, y=y_pos, z=0.01)
            ribs.append(rib)

    # --- Base plate: wider than body, at the bottom ---
    base = K.box("mag_base", (w, l, 0.012), bevel=0.003, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)

    # --- Join body + ribs + base plate ---
    main = K.join("mag_main", [body] + ribs + [base])

    # --- Witness holes: 4 holes on the +X side using boolean DIFFERENCE ---
    hole_positions = [-0.05, -0.02, 0.01, 0.04]
    for z_pos in hole_positions:
        hole = K.cylinder("mag_hole", radius=0.003, depth=0.006, segments=8, axis="X")
        K.move(hole, x=0.0105, z=z_pos)
        main = K.boolean(main, hole, op='DIFFERENCE')

    return main
