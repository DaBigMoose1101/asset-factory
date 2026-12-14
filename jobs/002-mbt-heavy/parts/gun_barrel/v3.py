def build_gun_barrel(bp: PartSpec) -> Object:
    """120 mm-class smoothbore gun along Y, muzzle toward -Y: slightly tapered tube, fume extractor, thermal sleeve bands, muzzle collar, muzzle reference sensor, hollow bore.

    Input:  bp["size"] = [0.3, 5.2, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.095, depth=l - 0.05, segments=20, axis="Y"); K.move(tube, y=0.025)   (spans -hy+0.05 .. hy)
      - K.taper(tube, axis="Y", factor=1.2)   (breech end (+Y) wider; muzzle radius 0.095)
      - muzzle collar = K.cylinder(name, radius=0.105, depth=0.08, segments=20, axis="Y"); K.move(it, y=-hy + 0.04); UNION   (front at -l/2)
      - fume extractor = K.cylinder(name, radius=w / 2, depth=0.6, segments=20, axis="Y"); K.bevel_edges(it, 0.03, segments=2);
        K.move(it, y=-hy + l * 0.55); UNION
      - thermal sleeve bands: for y in (-2.0, -1.5, -1.0, 1.0, 1.6): band radius = local tube radius + 0.012 (radius at y is
        0.095 * (1 + 0.2 * (y + hy - 0.05) / (l - 0.05))); band = K.cylinder(name, radius=..., depth=0.03, segments=20, axis="Y"); UNION
      - muzzle reference sensor = K.box(name, (0.06, 0.1, 0.05)); K.move(it, y=-hy + 0.2, z=0.12); UNION
      - bore = K.cylinder(name, radius=0.06, depth=l * 1.1, segments=16, axis="Y"); K.boolean(tube, bore)   (open both ends)
    """
    w, l, h = bp["size"]
    hy = l / 2

    # --- Main barrel tube (tapered) ---
    tube = K.cylinder("gun_barrel_tube", radius=0.095, depth=l - 0.05, segments=16, axis="Y")
    K.move(tube, y=0.025)
    K.taper(tube, axis="Y", factor=1.2)

    # --- Hollow bore on the tube FIRST (before joining other parts) ---
    bore = K.cylinder("gun_barrel_bore", radius=0.06, depth=l - 0.05, segments=16, axis="Y")
    K.boolean(tube, bore, op='DIFFERENCE')

    # --- Muzzle collar (front end, at -Y) ---
    collar = K.cylinder("gun_barrel_collar", radius=0.105, depth=0.08, segments=16, axis="Y")
    K.move(collar, y=-hy + 0.04)

    # --- Fume extractor (side ring around barrel) ---
    extractor = K.cylinder("gun_barrel_extractor", radius=w / 2, depth=0.6, segments=16, axis="Y")
    K.bevel_edges(extractor, 0.03, segments=2)
    K.move(extractor, y=-hy + l * 0.55)

    # --- Thermal sleeve bands ---
    bands = []
    band_ys = (-2.0, -1.5, -1.0, 1.0, 1.6)
    for y_pos in band_ys:
        tube_r = 0.095 * (1.0 + 0.2 * (y_pos + hy - 0.05) / (l - 0.05))
        band = K.cylinder("gun_barrel_band", radius=tube_r + 0.012, depth=0.03, segments=12, axis="Y")
        K.move(band, y=y_pos)
        bands.append(band)

    # --- Muzzle reference sensor (small box on side near muzzle) ---
    sensor = K.box("gun_barrel_sensor", (0.06, 0.1, 0.05))
    K.move(sensor, y=-hy + 0.2, z=0.12)

    # --- Join all parts into one assembly ---
    assembly = K.join("gun_barrel_assembly", [tube, collar, extractor] + bands + [sensor])

    return assembly
