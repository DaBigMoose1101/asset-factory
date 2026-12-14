def build_gun_barrel(bp: PartSpec) -> Object:
    """Long cannon barrel along Y, muzzle toward -Y: thick breech sleeve at the rear (+Y), a short taper, a long thinner tube, a mid-barrel collar, a muzzle brake with two flanges at the front.

    Input:  bp["size"] = [0.2, 2.8, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl = l / 2
      - sleeve = K.cylinder(name, radius=0.085, depth=0.8, segments=20, axis="Y"); K.move(sleeve, y=hl - 0.4)   (rear at +l/2)
      - taper = K.cone(name, radius_bottom=0.065, radius_top=0.085, depth=0.12, segments=20, axis="Y"); K.move(taper, y=hl - 0.86)   (thin end toward -Y)
      - tube = K.cylinder(name, radius=0.065, depth=l - 1.0, segments=20, axis="Y"); K.move(tube, y=-0.3)   (runs from -l/2 + 0.2 to l/2 - 0.8)
      - collar = K.cylinder(name, radius=0.08, depth=0.08, segments=20, axis="Y"); K.move(collar, y=-0.4)
      - brake = K.cylinder(name, radius=0.09, depth=0.3, segments=20, axis="Y"); K.move(brake, y=-hl + 0.15)   (front at -l/2)
      - flanges: for y in (-hl + 0.015, -hl + 0.2): f = K.cylinder(name, radius=w / 2, depth=0.03, segments=20, axis="Y"); K.move(f, y=y)
      - return K.join(name, [sleeve, taper, tube, collar, brake, flanges...])   (overlapping closed shells, no booleans)
    """
    w, l, h = bp["size"]
    name = bp["id"]
    hl = l / 2

    # Breech sleeve at rear (+Y end)
    sleeve = K.cylinder(name + "_sleeve", radius=0.085, depth=0.8, segments=20, axis="Y")
    K.move(sleeve, y=hl - 0.4)

    # Taper from sleeve radius down to tube radius
    taper = K.cone(name + "_taper", radius_bottom=0.065, radius_top=0.085, depth=0.12, segments=20, axis="Y")
    K.move(taper, y=hl - 0.86)

    # Main tube body
    tube = K.cylinder(name + "_tube", radius=0.065, depth=l - 1.0, segments=20, axis="Y")
    K.move(tube, y=-0.3)

    # Mid-barrel collar
    collar = K.cylinder(name + "_collar", radius=0.08, depth=0.08, segments=20, axis="Y")
    K.move(collar, y=-0.4)

    # Muzzle brake at front (-Y end)
    brake = K.cylinder(name + "_brake", radius=0.09, depth=0.3, segments=20, axis="Y")
    K.move(brake, y=-hl + 0.15)

    # Two flanges on the muzzle brake
    flanges = []
    for y_pos in (-hl + 0.015, -hl + 0.2):
        f = K.cylinder(name + "_flange", radius=w / 2, depth=0.03, segments=20, axis="Y")
        K.move(f, y=y_pos)
        flanges.append(f)

    return K.join(name, [sleeve, taper, tube, collar, brake] + flanges)
