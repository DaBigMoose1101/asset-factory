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

    # Central pad
    pad = K.box("foot_left_pad", (0.2, 0.25, h * 0.8), bevel=0.015, bevel_segments=1)
    K.move(pad, z=-h * 0.1)

    # Three toes as cylinders rotated to splay forward
    toes = []
    for angle in (-30, 0, 30):
        toe = K.cylinder(f"foot_left_toe_{angle}", radius=0.04, depth=0.28, segments=8, axis='Y')
        K.rotate(toe, z_deg=angle)
        K.move(toe, y=-0.05, z=-h * 0.15)
        toes.append(toe)

    # Heel spur as a cone pointing backward
    heel_spur = K.cone("foot_left_heel_spur", radius_bottom=0.04, radius_top=0.02, depth=0.15, segments=8, axis='Y')
    K.move(heel_spur, y=0.125, z=-h * 0.2)

    # Ankle boss on top
    ankle_boss = K.box("foot_left_ankle_boss", (0.12, 0.12, h * 0.25))
    K.move(ankle_boss, z=h / 2 - h * 0.125)

    # Boolean union everything into pad
    for toe_obj in toes:
        K.boolean(pad, toe_obj, op='UNION')
    K.boolean(pad, heel_spur, op='UNION')
    K.boolean(pad, ankle_boss, op='UNION')

    return pad
