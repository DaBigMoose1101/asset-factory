def build_gun_barrel(bp: PartSpec) -> Object:
    """Long thin gun barrel along Y, muzzle toward -Y: tube, fume extractor bulge, boxy muzzle brake, hollow bore.

    Input:  bp["size"] = [0.18, 3.8, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y"); K.move(tube, y=0.1)   (spans -hy+0.2 .. hy)
      - bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y"); K.move(bulge, y=hy - l / 3); UNION into tube
      - brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1); K.move(brake, y=-hy + 0.125); UNION into tube
      - brake ports: K.box(name, (w * 1.5, 0.05, 0.08)) at y=-hy + 0.08 and y=-hy + 0.17; DIFFERENCE from tube
      - bore: K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y"); DIFFERENCE from tube (open both ends)
    """
    w, l, h = bp["size"]
    hy = l / 2
    name = "gun_barrel"

    # Main tube (radius 0.06, slightly shorter than full length)
    tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y")
    K.move(tube, y=0.1)

    # Fume extractor bulge (one third from +Y end)
    bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y")
    K.move(bulge, y=hy - l / 3)
    tube = K.boolean(tube, bulge, op='UNION')

    # Muzzle brake (boxy, at the -Y / muzzle end)
    brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1)
    K.move(brake, y=-hy + 0.125)
    tube = K.boolean(tube, brake, op='UNION')

    # Bore (hollow center, goes through entire assembly)
    bore = K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y")
    tube = K.boolean(tube, bore, op='DIFFERENCE')

    # Lateral exhaust ports on the muzzle brake
    port1 = K.box(name, (w * 1.5, 0.05, 0.08))
    K.move(port1, y=-hy + 0.08)
    tube = K.boolean(tube, port1, op='DIFFERENCE')

    port2 = K.box(name, (w * 1.5, 0.05, 0.08))
    K.move(port2, y=-hy + 0.17)
    tube = K.boolean(tube, port2, op='DIFFERENCE')

    return tube
