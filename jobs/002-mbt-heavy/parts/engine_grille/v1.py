def build_engine_grille(bp: PartSpec) -> Object:
    """Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.

    Input:  bp["size"] = [1.1, 0.7, 0.05] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.02)); K.move(plate, z=-h / 2 + 0.01)
      - rim: two bars (w, 0.04, h) at y = +/-(l/2 - 0.02) and two bars (0.04, l, h) at x = +/-(w/2 - 0.02); UNION each into plate
      - slats: s = K.box(name, (w - 0.08, 0.07, 0.012)); K.rotate(s, x_deg=30); K.move(s, y=-l / 2 + 0.08, z=0.0);
        K.array(s, 8, (0, (l - 0.16) / 7, 0)); UNION into plate   (slats stay inside the rim height)
    """
    w, l, h = bp["size"]
    name = bp.get("name", "engine_grille")

    # --- Base plate ---
    # Thin plate at bottom of envelope: z from -h/2 to -h/2+0.02 = -0.015 to -0.015+0.02 = 0.005
    plate = K.box(name, (w, l, 0.02))
    K.move(plate, z=-h / 2 + 0.01)  # z = -0.025 + 0.01 = -0.015

    # --- Rim bars (UNION into plate) ---
    # Two bars along X at y = +/- (l/2 - 0.02) = +/- 0.33
    rim_y_offset = l / 2 - 0.02
    for y_pos in [rim_y_offset, -rim_y_offset]:
        bar = K.box(f"{name}_rim_y", (w, 0.04, h))
        K.move(bar, y=y_pos)
        K.boolean(plate, bar, op='UNION')

    # Two bars along Y at x = +/- (w/2 - 0.02) = +/- 0.53
    rim_x_offset = w / 2 - 0.02
    for x_pos in [rim_x_offset, -rim_x_offset]:
        bar = K.box(f"{name}_rim_x", (0.04, l, h))
        K.move(bar, x=x_pos)
        K.boolean(plate, bar, op='UNION')

    # --- Louvre slats (UNION into plate) ---
    # Single slat: tilted 30° around X axis
    slat = K.box(f"{name}_slat", (w - 0.08, 0.07, 0.012))
    K.rotate(slat, x_deg=30)
    K.move(slat, y=-l / 2 + 0.08, z=0.0)
    # Array 8 slats along Y
    K.array(slat, 8, (0.0, (l - 0.16) / 7, 0.0))
    K.boolean(plate, slat, op='UNION')

    return plate
