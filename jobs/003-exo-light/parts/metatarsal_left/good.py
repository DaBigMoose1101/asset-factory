def build_metatarsal_left(bp: PartSpec) -> Object:
    """Long metatarsal strut built upright along Z (the blueprint tilts it forward): box strut with a coil-spring damper on its back (+Y) face.

    Input:  bp["size"] = [0.16, 0.18, 0.42] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: ankle end at +Z, toe end at -Z)
      - strut = K.box(name, (0.12, 0.12, h), bevel=0.01, bevel_segments=1)
      - front plate = K.box(name, (w, 0.03, h * 0.6), bevel=0.008, bevel_segments=1); K.move(it, y=-l / 2 + 0.015); UNION   (front at -l/2)
      - damper rod = K.cylinder(name, radius=0.015, depth=h * 0.7, segments=8, axis="Z"); K.move(it, y=l / 2 - 0.035); UNION
      - spring coils: for z in (-0.08, 0.0, 0.08): K.tube(name, radius_outer=0.035, radius_inner=0.025, depth=0.02, segments=8, axis="Z")
        moved to (0, l / 2 - 0.035, z); UNION   (back at +l/2)
    """
    w, l, h = bp["size"]

    # --- Main structural strut ---
    strut = K.box("metatarsal_strut", (0.12, 0.12, h), bevel=0.01, bevel_segments=1)

    # --- Front armour plate on the -Y face ---
    front_plate = K.box("metatarsal_plate",
                        (w, 0.03, h * 0.6),
                        bevel=0.008, bevel_segments=1)
    K.move(front_plate, y=-l / 2 + 0.015)
    K.boolean(strut, front_plate, op='UNION')

    # --- Damper rod on the +Y back face ---
    rod = K.cylinder("metatarsal_rod", radius=0.015, depth=h * 0.7,
                     segments=8, axis="Z")
    K.move(rod, y=l / 2 - 0.035)
    K.boolean(strut, rod, op='UNION')

    # --- Spring coils on the +Y back face ---
    spring_z_positions = (-0.08, 0.0, 0.08)
    for sz in spring_z_positions:
        coil = K.tube("metatarsal_coil",
                      radius_outer=0.035, radius_inner=0.025,
                      depth=0.02, segments=8, axis="Z")
        K.move(coil, x=0.0, y=l / 2 - 0.035, z=sz)
        K.boolean(strut, coil, op='UNION')

    return K.join("metatarsal_left", [strut])
