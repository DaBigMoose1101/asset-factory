def build_thigh_left(bp: PartSpec) -> Object:
    """Thigh segment built upright along Z (the blueprint tilts it): tapered box strut wider at the hip (+Z) end, a bevelled armour plate on its front (-Y) face, a piston down its back (+Y) face.

    Input:  bp["size"] = [0.24, 0.28, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: hip end at +Z, knee end at -Z; the blueprint rotation tilts it)
      - strut = K.box(name, (0.2, 0.2, h), bevel=0.015, bevel_segments=1); K.taper(strut, axis="Z", factor=1.2)
        (knee end 0.2 x 0.2, hip end 0.24 x 0.24)
      - front plate = K.box(name, (0.2, 0.04, h * 0.7), bevel=0.01, bevel_segments=1); K.move(it, y=-l / 2 + 0.02, z=0.04); UNION   (front at -l/2)
      - piston down the back: rod = K.cylinder(name, radius=0.02, depth=h * 0.8, segments=8, axis="Z"); K.move(rod, y=l / 2 - 0.025, z=-0.02);
        sleeve = K.cylinder(name, radius=0.025, depth=h * 0.4, segments=8, axis="Z"); K.move(sleeve, y=l / 2 - 0.025, z=h * 0.15); UNION both
        (back at +l/2; the sleeve sinks into the strut)
    """
    w, l, h = bp["size"]

    # --- Main tapered strut (knee at -Z, hip at +Z) ---
    strut = K.box("thigh_left_strut", (0.2, 0.2, h), bevel=0.015, bevel_segments=1)
    K.taper(strut, axis="Z", factor=1.2)

    # --- Front armour plate on the -Y face ---
    front_plate = K.box("thigh_left_plate", (0.2, 0.04, h * 0.7), bevel=0.01, bevel_segments=1)
    K.move(front_plate, y=-l / 2 + 0.02, z=0.04)
    K.boolean(strut, front_plate, op='UNION')

    # --- Piston rod on the +Y back face ---
    rod = K.cylinder("thigh_left_rod", radius=0.02, depth=h * 0.8, segments=8, axis="Z")
    K.move(rod, y=l / 2 - 0.025, z=-0.02)
    K.boolean(strut, rod, op='UNION')

    # --- Piston sleeve on the +Y back face ---
    sleeve = K.cylinder("thigh_left_sleeve", radius=0.025, depth=h * 0.4, segments=8, axis="Z")
    K.move(sleeve, y=l / 2 - 0.025, z=h * 0.15)
    K.boolean(strut, sleeve, op='UNION')

    # --- Join into single object ---
    return K.join("thigh_left", [strut])
