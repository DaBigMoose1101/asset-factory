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
    name = bp["id"]

    # Central pad
    pad = K.box(f"{name}_pad", (0.2, 0.25, h * 0.8), bevel=0.015, bevel_segments=1)
    K.move(pad, z=-h * 0.1)

    # Three wedge toes splayed forward; outer toes at +/-33 deg put their tips at x = +/-0.169
    toe_pts = [(-0.045, 0.0), (0.045, 0.0), (0.02, -0.28), (-0.02, -0.28)]
    toes = []
    for a in (-33, 0, 33):
        toe = K.profile(f"{name}_toe", toe_pts, depth=h * 0.7, axis="Z")
        K.rotate(toe, z_deg=a)
        K.move(toe, y=-0.05, z=-h * 0.15)
        toes.append(toe)

    # Rear heel spur toward +Y
    spur = K.profile(f"{name}_spur", [(-0.04, 0.0), (0.04, 0.0), (0.0, 0.15)], depth=h * 0.6, axis="Z")
    K.move(spur, y=0.125, z=-h * 0.2)

    # Ankle mounting boss on top
    boss = K.box(f"{name}_boss", (0.12, 0.12, h * 0.25))
    K.move(boss, z=h / 2 - h * 0.125)

    # Closed shells joined into one object
    return K.join(name, [pad, spur, boss] + toes)
