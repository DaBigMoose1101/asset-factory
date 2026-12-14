def build_barrel(bp: PartSpec) -> Object:
    """Exposed barrel end along Y with a slotted flash hider at the -Y end and a hollow bore.

    Input:  bp["size"] = [0.032, 0.09, 0.032] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - tube = K.cylinder(name, radius=0.011, depth=l - 0.04, segments=12, axis="Y"); K.move(tube, y=0.02)   (rear end hides inside the handguard)
      - flash hider = K.cylinder(name, radius=w / 2, depth=0.05, segments=12, axis="Y"); K.move(it, y=-l / 2 + 0.025); UNION   (front at -l/2)
      - prong slots: a = K.box(name, (0.04, 0.03, 0.004)); b = K.box(name, (0.004, 0.03, 0.04)); move both to y=-l / 2 + 0.015; DIFFERENCE both
      - bore = K.cylinder(name, radius=0.005, depth=l * 1.1, segments=8, axis="Y"); DIFFERENCE   (open both ends)
    """
    w, l, h = bp["size"]

    # 1. Main barrel tube — smaller steel core
    tube = K.cylinder("barrel_tube", radius=0.011, depth=l - 0.04, segments=12, axis="Y")
    K.move(tube, y=0.02)

    # 2. Flash hider — larger cylinder at front (-Y end)
    flash_hider = K.cylinder("flash_hider", radius=w / 2, depth=0.05, segments=12, axis="Y")
    K.move(flash_hider, y=-l / 2 + 0.025)

    # 3. Union tube + flash hider into one body
    barrel_body = K.join("barrel_body", [tube, flash_hider])

    # 4. Prong slots — cross-shaped cutouts in the flash hider
    slot_a = K.box("slot_a", (0.04, 0.03, 0.004))
    K.move(slot_a, y=-l / 2 + 0.015)
    K.boolean(barrel_body, slot_a, op='DIFFERENCE')

    slot_b = K.box("slot_b", (0.004, 0.03, 0.04))
    K.move(slot_b, y=-l / 2 + 0.015)
    K.boolean(barrel_body, slot_b, op='DIFFERENCE')

    # 5. Bore — hollow center running through the full length
    bore = K.cylinder("bore", radius=0.005, depth=l * 1.1, segments=8, axis="Y")
    K.boolean(barrel_body, bore, op='DIFFERENCE')

    return barrel_body
