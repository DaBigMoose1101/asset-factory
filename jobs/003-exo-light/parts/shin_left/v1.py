def build_shin_left(bp: PartSpec) -> Object:
    """Shin segment built upright along Z (the blueprint tilts it back): strut with a shin guard plate on its front (-Y) face and a piston down its back (+Y) face.

    Input:  bp["size"] = [0.2, 0.24, 0.62] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: knee end at +Z, ankle end at -Z)
      - strut = K.box(name, (0.14, 0.14, h), bevel=0.012, bevel_segments=1)
      - shin guard = K.box(name, (w, 0.05, h * 0.75), bevel=0.015, bevel_segments=1); K.move(it, y=-l / 2 + 0.025, z=0.04); UNION   (front at -l/2)
      - piston down the back: rod = K.cylinder(name, radius=0.02, depth=h * 0.7, segments=8, axis="Z"); K.move(rod, y=l / 2 - 0.03);
        sleeve = K.cylinder(name, radius=0.03, depth=h * 0.35, segments=8, axis="Z"); K.move(sleeve, y=l / 2 - 0.03, z=h * 0.15); UNION both
      - two brackets tie the piston to the strut: K.box(name, (0.05, 0.06, 0.04)) at (0, l / 2 - 0.05, +/- h * 0.3); UNION
    """
    w, l, h = bp["size"]

    # Main structural strut
    strut = K.box("shin_left_strut", (0.14, 0.14, h), bevel=0.012, bevel_segments=1)

    # Shin guard plate on the front (-Y) face
    guard = K.box("shin_left_guard", (w, 0.05, h * 0.75), bevel=0.015, bevel_segments=1)
    K.move(guard, y=-l / 2 + 0.025, z=0.04)
    K.boolean(strut, guard, op='UNION')

    # Piston rod on the back (+Y) face
    rod = K.cylinder("shin_left_rod", radius=0.02, depth=h * 0.7, segments=8, axis="Z")
    K.move(rod, y=l / 2 - 0.03)
    K.boolean(strut, rod, op='UNION')

    # Piston sleeve (upper section) on the back (+Y) face
    sleeve = K.cylinder("shin_left_sleeve", radius=0.03, depth=h * 0.35, segments=8, axis="Z")
    K.move(sleeve, y=l / 2 - 0.03, z=h * 0.15)
    K.boolean(strut, sleeve, op='UNION')

    # Upper bracket tying piston to strut
    bracket_up = K.box("shin_left_bracket_up", (0.05, 0.06, 0.04))
    K.move(bracket_up, y=l / 2 - 0.05, z=h * 0.3)
    K.boolean(strut, bracket_up, op='UNION')

    # Lower bracket tying piston to strut
    bracket_dn = K.box("shin_left_bracket_dn", (0.05, 0.06, 0.04))
    K.move(bracket_dn, y=l / 2 - 0.05, z=-h * 0.3)
    K.boolean(strut, bracket_dn, op='UNION')

    return K.join("shin_left", [strut])
