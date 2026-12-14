def build_foot_left(bp: PartSpec) -> Object:
    """Three-toed foot: central pad, three wedge toes splayed forward (-Y), a rear heel spur toward +Y.

    Input:  bp["size"] = [0.34, 0.6, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (0.2, 0.25, h * 0.8), bevel=0.015, bevel_segments=1); K.move(pad, z=-h * 0.1)
      - toe outline (x, y): (-0.045, 0.0), (0.045, 0.0), (0.02, -0.28), (-0.02, -0.28) -> K.profile(name, points, depth=h * 0.7, axis="Z")
        three toes: for a in (-35, 0, 35): copy, K.rotate(toe, z_deg=a), K.move(toe, y=-0.05, z=-h * 0.15); UNION   (splayed forward)
      - heel spur outline (x, y): (-0.04, 0.0), (0.04, 0.0), (0.0, 0.15) -> K.profile(name, points, depth=h * 0.6, axis="Z"); K.move(it, y=0.125, z=-h * 0.2); UNION
      - ankle boss = K.box(name, (0.12, 0.12, h * 0.25)); K.move(it, z=h / 2 - h * 0.125); UNION   (top at +h/2)
      - check K.dims: tune the outer toe angle (30-40 deg) so the width matches w
    """
    w, l, h = bp["size"]

    # Central pad - main body of the foot
    pad = K.box("foot_left_pad", (0.22, 0.28, h * 0.75), bevel=0.015, bevel_segments=1)
    K.move(pad, z=-h * 0.08)

    # Toe profile - trapezoidal shape with flat tip to avoid degenerate faces
    # Points in (x, y) plane, extruded along Z
    toe_points = [(-0.055, 0.0), (0.055, 0.0), (0.045, -0.25), (-0.045, -0.25)]
    toe_base = K.profile("foot_left_toe_base", toe_points, depth=h * 0.7, axis="Z")

    # Three toes splayed at different angles
    toes = []
    for angle in (-30, 0, 30):
        toe = K.copy(toe_base, f"foot_left_toe_{angle}")
        K.rotate(toe, z_deg=angle)
        K.move(toe, y=-0.05, z=-h * 0.12)
        toes.append(toe)

    K.delete(toe_base)

    # Heel spur - trapezoidal profile to avoid degenerate tip
    heel_points = [(-0.045, 0.0), (0.045, 0.0), (0.035, 0.14), (-0.035, 0.14)]
    heel_spur = K.profile("foot_left_heel_spur", heel_points, depth=h * 0.6, axis="Z")
    K.move(heel_spur, y=0.125, z=-h * 0.18)

    # Ankle boss on top
    ankle_boss = K.box("foot_left_ankle_boss", (0.12, 0.12, h * 0.25))
    K.move(ankle_boss, z=h / 2 - h * 0.125)

    # Boolean union everything into pad
    for toe_obj in toes:
        K.boolean(pad, toe_obj, op='UNION')
    K.boolean(pad, heel_spur, op='UNION')
    K.boolean(pad, ankle_boss, op='UNION')

    # Check width and adjust toe angles if needed
    dims = K.dims(pad)
    if dims[0] < w * 0.95 or dims[0] > w * 1.05:
        # Rebuild with adjusted toe angles
        K.delete(pad)
        for toe_obj in toes:
            K.delete(toe_obj)
        K.delete(heel_spur)
        K.delete(ankle_boss)

        pad = K.box("foot_left_pad", (0.22, 0.28, h * 0.75), bevel=0.015, bevel_segments=1)
        K.move(pad, z=-h * 0.08)

        toe_base = K.profile("foot_left_toe_base", toe_points, depth=h * 0.7, axis="Z")
        toes = []
        for angle in (-40, 0, 40):
            toe = K.copy(toe_base, f"foot_left_toe_{angle}")
            K.rotate(toe, z_deg=angle)
            K.move(toe, y=-0.05, z=-h * 0.12)
            toes.append(toe)
        K.delete(toe_base)

        heel_spur = K.profile("foot_left_heel_spur", heel_points, depth=h * 0.6, axis="Z")
        K.move(heel_spur, y=0.125, z=-h * 0.18)

        ankle_boss = K.box("foot_left_ankle_boss", (0.12, 0.12, h * 0.25))
        K.move(ankle_boss, z=h / 2 - h * 0.125)

        for toe_obj in toes:
            K.boolean(pad, toe_obj, op='UNION')
        K.boolean(pad, heel_spur, op='UNION')
        K.boolean(pad, ankle_boss, op='UNION')

    return pad
