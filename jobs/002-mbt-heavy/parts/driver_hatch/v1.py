def build_driver_hatch(bp: PartSpec) -> Object:
    """Driver hatch lying on the glacis: base plate, round hatch lid and three wedge periscopes along the front edge.

    Input:  bp["size"] = [0.7, 0.6, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.04), bevel=0.01, bevel_segments=1); K.move(plate, z=-h / 2 + 0.02)
      - lid = K.cylinder(name, radius=0.22, depth=0.04, segments=16, axis="Z"); K.move(lid, y=0.06, z=-h / 2 + 0.05); UNION
      - periscopes: wedge outline (y, z): (-0.04, -0.03), (0.04, -0.03), (0.04, 0.03), (0.0, 0.03)
        -> K.profile(name, points, depth=0.14, axis="X")   (front face slopes back)
        for x in (-0.2, 0.0, 0.2): copy moved to (x, -l / 2 + 0.05, h / 2 - 0.03); UNION   (top at +h/2)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Base plate - flat rectangular plate at the bottom
    plate = K.box(f"{name}_plate", (w, l, 0.04), bevel=0.01, bevel_segments=1)
    K.move(plate, z=-h / 2 + 0.02)

    # Hatch lid - round cylinder on the plate
    lid = K.cylinder(f"{name}_lid", radius=0.22, depth=0.04, segments=16, axis="Z")
    K.move(lid, y=0.06, z=-h / 2 + 0.05)
    K.boolean(plate, lid, op='UNION')

    # Three wedge periscopes along the front edge
    points = [(-0.04, -0.03), (0.04, -0.03), (0.04, 0.03), (0.0, 0.03)]
    periscope = K.profile(f"{name}_periscope", points, depth=0.14, axis="X")

    for x_pos in (-0.2, 0.0, 0.2):
        p_copy = K.copy(periscope, f"{name}_periscope_{x_pos}")
        K.move(p_copy, x=x_pos, y=-l / 2 + 0.05, z=h / 2 - 0.03)
        K.boolean(plate, p_copy, op='UNION')

    K.delete(periscope)

    return K.join(name, [plate])
