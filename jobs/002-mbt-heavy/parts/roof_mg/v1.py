def build_roof_mg(bp: PartSpec) -> Object:
    """Pintle-mounted machine gun pointing -Y: post, cradle, receiver, long thin barrel with flash hider, ammo box on the left, case bag on the right, spade grips at the back.

    Input:  bp["size"] = [0.3, 1.2, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zb = -h / 2; zg = zb + 0.26 (gun line)
      - post = K.cylinder(name, radius=0.04, depth=0.16, segments=8, axis="Z"); K.move(post, z=zb + 0.08)
      - cradle = K.box(name, (0.12, 0.3, 0.08)); K.move(cradle, y=0.1, z=zb + 0.19); UNION
      - receiver = K.box(name, (0.1, 0.45, 0.12)); K.move(receiver, y=0.15, z=zg); UNION
      - barrel = K.cylinder(name, radius=0.02, depth=0.55, segments=8, axis="Y"); K.move(barrel, y=-0.3, z=zg); UNION
      - flash hider = K.cylinder(name, radius=0.03, depth=0.08, segments=8, axis="Y"); K.move(it, y=-l / 2 + 0.04, z=zg); UNION   (front at -l/2)
      - ammo box = K.box(name, (0.12, 0.2, 0.15)); K.move(it, x=w / 2 - 0.06, y=0.15, z=zg - 0.03); UNION
      - case bag = K.box(name, (0.12, 0.15, 0.12)); K.move(it, x=-w / 2 + 0.06, y=0.15, z=zg - 0.04); UNION
      - spade grips = K.box(name, (0.12, 0.2, 0.1)); K.move(it, y=l / 2 - 0.1, z=zg); UNION   (back at +l/2)
      - rear sight = K.box(name, (0.03, 0.04, 0.04)); K.move(it, y=0.3, z=h / 2 - 0.02); UNION   (top at +h/2)
    """
    w, l, h = bp["size"]
    zb = -h / 2  # -0.175

    # Post (pintle mount base)
    post = K.cylinder("roof_mg_post", radius=0.04, depth=0.16, segments=8, axis="Z")
    K.move(post, z=zb + 0.08)

    # Cradle (supports receiver on post)
    cradle = K.box("roof_mg_cradle", (0.12, 0.3, 0.08))
    K.move(cradle, y=0.1, z=zb + 0.19)

    # Receiver (main body of the gun)
    receiver = K.box("roof_mg_receiver", (0.1, 0.45, 0.12))
    K.move(receiver, y=0.15, z=zb + 0.26)

    # Barrel (long tube pointing -Y)
    barrel = K.cylinder("roof_mg_barrel", radius=0.02, depth=0.6, segments=8, axis="Y")
    K.move(barrel, y=-0.35, z=zb + 0.26)

    # Flash hider (wider tip at front of barrel, -Y end)
    flash_hider = K.cylinder("roof_mg_flash_hider", radius=0.03, depth=0.08, segments=8, axis="Y")
    K.move(flash_hider, y=-0.625, z=zb + 0.26)

    # Ammo box (left side, +X)
    ammo_box = K.box("roof_mg_ammo_box", (0.12, 0.2, 0.15))
    K.move(ammo_box, x=w / 2 - 0.06, y=0.15, z=zb + 0.26 - 0.03)

    # Case bag (right side, -X)
    case_bag = K.box("roof_mg_case_bag", (0.12, 0.15, 0.12))
    K.move(case_bag, x=-w / 2 + 0.06, y=0.15, z=zb + 0.26 - 0.04)

    # Spade grips (back at +Y end)
    spade_grips = K.box("roof_mg_spade_grips", (0.12, 0.2, 0.1))
    K.move(spade_grips, y=l / 2 - 0.05, z=zb + 0.26)

    # Rear sight (top of assembly, +Z end)
    rear_sight = K.box("roof_mg_rear_sight", (0.03, 0.04, 0.04))
    K.move(rear_sight, y=0.3, z=h / 2 - 0.02)

    # Join everything into one object
    return K.join("roof_mg", [post, cradle, receiver, barrel, flash_hider,
                               ammo_box, case_bag, spade_grips, rear_sight])
