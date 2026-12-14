def build_stowage_bin(bp: PartSpec) -> Object:
    """Open-top stowage basket on the turret rear with ribs on its back face and a rolled tarp inside.

    Input:  bp["size"] = [1.2, 0.45, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - box = K.box(name, (w, l - 0.02, h)); K.move(box, y=-0.01)
      - hollow: cut = K.box(name, (w - 0.06, l - 0.08, h)); K.move(cut, y=-0.01, z=0.03); K.boolean(box, cut)   (open top, 0.03 m walls and floor)
      - ribs on the rear (+Y) face: for x in (-0.4, 0.0, 0.4): K.box(name, (0.04, 0.02, h)) moved to (x, l / 2 - 0.01, 0); UNION
      - tarp roll: roll = K.cylinder(name, radius=0.1, depth=w - 0.15, segments=12, axis="X"); K.move(roll, y=-0.01, z=h / 2 - 0.1); UNION
    """
    w, l, h = bp["size"]

    # Main outer shell
    main = K.box("stowage_bin_main", (w, l - 0.02, h))
    K.move(main, y=-0.01)

    # Hollow out the interior (leaves 0.03m walls + floor, open top)
    cut = K.box("stowage_bin_cut", (w - 0.06, l - 0.08, h))
    K.move(cut, y=-0.01, z=0.03)
    K.boolean(main, cut, op="DIFFERENCE")

    # Ribs on the rear (+Y) face
    rib_positions = (-0.4, 0.0, 0.4)
    ribs = []
    for rx in rib_positions:
        rib = K.box("stowage_bin_rib", (0.04, 0.02, h))
        K.move(rib, x=rx, y=l / 2 - 0.01, z=0.0)
        ribs.append(rib)

    # Rolled tarp inside
    roll = K.cylinder("stowage_bin_roll", radius=0.1, depth=w - 0.15, segments=12, axis="X")
    K.move(roll, y=-0.01, z=h / 2 - 0.1)

    # Union everything together
    all_objs = [main] + ribs + [roll]
    result = K.join("stowage_bin", all_objs)

    return result
