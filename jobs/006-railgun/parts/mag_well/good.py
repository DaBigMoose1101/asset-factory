def build_mag_well(bp: PartSpec) -> Object:
    """Flared magazine well collar: rectangular ring around the magazine, wider at the bottom, with a small release button on the left (+X) side.

    Input:  bp["size"] = [0.045, 0.1, 0.025] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - collar = K.box(name, (w - 0.004, l, h)); K.rotate(collar, x_deg=180); K.taper(collar, axis="Z", factor=0.85); K.rotate(collar, x_deg=180)   (wider at the bottom)
      - opening: cut = K.box(name, (0.037, 0.092, h * 1.5)); K.boolean(collar, cut)
      - release button on the +X side: K.box(name, (0.004, 0.015, 0.01)) moved to (w / 2 - 0.002, 0.03, 0.0); UNION   (reaches x = +w/2)
    """
    w, l, h = bp["size"]

    # --- Main collar body ---
    collar = K.box("mag_well_collar", (w - 0.004, l, h))
    K.rotate(collar, x_deg=180)
    K.taper(collar, axis="Z", factor=0.85)
    K.rotate(collar, x_deg=180)

    # --- Hollow out the magazine opening ---
    cut = K.box("mag_well_cut", (0.037, 0.092, h * 1.5))
    K.boolean(collar, cut, op="DIFFERENCE")

    # --- Release button on the +X side ---
    button = K.box("mag_well_button", (0.004, 0.015, 0.01))
    K.move(button, x=w / 2 - 0.002, y=0.03, z=0.0)
    K.boolean(collar, button, op="UNION")

    return K.join("mag_well", [collar])
