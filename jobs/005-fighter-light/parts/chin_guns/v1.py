def build_chin_guns(bp: PartSpec) -> Object:
    """Twin guns along Y, muzzles toward -Y: receiver block at the rear, two barrels side by side, muzzle sleeves.

    Input:  bp["size"] = [0.4, 1.2, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - receiver = K.box(name, (w, 0.35, h), bevel=0.02, bevel_segments=1); K.move(receiver, y=l / 2 - 0.175)
      - barrels: for x in (-0.12, 0.12): K.cylinder(name, radius=0.04, depth=l - 0.1, segments=10, axis="Y") moved to (x, -0.05, 0); UNION
      - muzzle sleeves: for x in (-0.12, 0.12): K.cylinder(name, radius=0.055, depth=0.15, segments=10, axis="Y") moved to (x, -l / 2 + 0.075, 0); UNION
    """
    w, l, h = bp["size"]

    # --- Receiver block at the rear (toward +Y) ---
    receiver = K.box("chin_guns_receiver", (w, 0.35, h), bevel=0.02, bevel_segments=1)
    K.move(receiver, y=l / 2 - 0.175)

    result = receiver

    # --- Two barrels side by side, extending forward from the receiver ---
    for i, x in enumerate((-0.12, 0.12)):
        barrel = K.cylinder(f"chin_guns_barrel_{i}", radius=0.04, depth=l - 0.1, segments=10, axis="Y")
        K.move(barrel, x=x, y=-0.05, z=0)
        result = K.boolean(result, barrel, op='UNION')

    # --- Muzzle sleeves at the front (toward -Y), slightly wider than barrels ---
    for i, x in enumerate((-0.12, 0.12)):
        sleeve = K.cylinder(f"chin_guns_sleeve_{i}", radius=0.055, depth=0.15, segments=10, axis="Y")
        K.move(sleeve, x=x, y=-l / 2 + 0.075, z=0)
        result = K.boolean(result, sleeve, op='UNION')

    return result
