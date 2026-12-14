def build_gun_barrel(bp: PartSpec) -> Object:
    """Long thin gun barrel along Y, muzzle toward -Y: tube, thermal sleeve bands, fume extractor bulge, boxy muzzle brake, hollow bore.

    Input:  bp["size"] = [0.18, 3.8, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y"); K.move(tube, y=0.1)   (spans -hy+0.2 .. hy)
      - bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y"); K.move(bulge, y=hy - l / 3); UNION
      - thermal sleeve bands: for y in (-0.2, -0.8, -1.4): band = K.cylinder(name, radius=0.068, depth=0.04, segments=16, axis="Y"); K.move(band, y=y); UNION
      - brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1); K.move(brake, y=-hy + 0.125); UNION
      - brake ports: K.box(name, (w * 1.5, 0.05, 0.08)) at y=-hy + 0.08 and y=-hy + 0.17; DIFFERENCE each
      - bore: K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y"); DIFFERENCE (open both ends)
    """
    w, l, h = bp["size"]
    hy = l / 2

    # Main barrel tube
    tube = K.cylinder("gun_barrel_tube", radius=0.06, depth=l - 0.2, segments=16, axis="Y")
    K.move(tube, y=0.1)

    # Fume extractor bulge
    bulge = K.cylinder("gun_barrel_bulge", radius=0.08, depth=0.4, segments=16, axis="Y")
    K.move(bulge, y=hy - l / 3)
    tube = K.boolean(tube, bulge, op='UNION')

    # Thermal sleeve bands
    for y_pos in (-0.2, -0.8, -1.4):
        band = K.cylinder("gun_barrel_band", radius=0.068, depth=0.04, segments=16, axis="Y")
        K.move(band, y=y_pos)
        tube = K.boolean(tube, band, op='UNION')

    # Muzzle brake (boxy, at the -Y muzzle end)
    brake = K.box("gun_barrel_brake", (w, 0.25, h), bevel=0.01, bevel_segments=1)
    K.move(brake, y=-hy + 0.125)
    tube = K.boolean(tube, brake, op='UNION')

    # Brake ports (cutters for DIFFERENCE)
    for y_pos in (-hy + 0.08, -hy + 0.17):
        port = K.box("gun_barrel_port", (w * 1.5, 0.05, 0.08))
        K.move(port, y=y_pos)
        tube = K.boolean(tube, port, op='DIFFERENCE')

    # Hollow bore through the entire barrel (extends beyond both ends for open holes)
    bore = K.cylinder("gun_barrel_bore", radius=0.03, depth=l * 1.1, segments=12, axis="Y")
    tube = K.boolean(tube, bore, op='DIFFERENCE')

    return tube
