def build_missile_pylon_left(bp: PartSpec) -> Object:
    """Underwing pylon with one missile along Y: thin pylon blade on top, round missile body with a pointed nose toward -Y and four cross fins at the rear.

    Input:  bp["size"] = [0.3, 2.2, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zm = -h / 2 + 0.15 (missile axis)
      - body = K.cylinder(name, radius=0.12, depth=l - 0.3, segments=12, axis="Y"); K.move(body, y=0.15, z=zm)
      - nose = K.cone(name, radius_bottom=0.12, radius_top=0.0, depth=0.3, segments=12, axis="Y"); K.rotate(nose, z_deg=180) (tip toward -Y);
        K.move(nose, y=-l / 2 + 0.15, z=zm); UNION
      - fins: a = K.box(name, (w, 0.3, 0.02)); b = K.box(name, (0.02, 0.3, 0.3)); move both to (0, l / 2 - 0.15, zm); UNION both
      - pylon blade from just inside the missile top up to +h/2: hb = h / 2 - (zm + 0.1); K.box(name, (0.08, 1.4, hb)) moved to z = h / 2 - hb / 2; UNION
    """
    w, l, h = bp["size"]
    zm = -h / 2 + 0.15  # missile axis Z position

    # --- Missile body (cylinder along Y) ---
    body = K.cylinder("missile_body", radius=0.12, depth=l - 0.3, segments=12, axis="Y")
    K.move(body, y=0.15, z=zm)

    # --- Missile nose (cone, tip toward -Y) ---
    nose = K.cone("missile_nose", radius_bottom=0.12, radius_top=0.0, depth=0.3, segments=12, axis="Y")
    K.rotate(nose, z_deg=180)  # flip so tip faces -Y
    K.move(nose, y=-l / 2 + 0.15, z=zm)
    body = K.boolean(body, nose, op='UNION')

    # --- Cross fins at rear ---
    fin_a = K.box("fin_flat", (w, 0.3, 0.02))   # wide horizontal plate
    fin_b = K.box("fin_thin", (0.02, 0.3, 0.3)) # tall vertical plate
    K.move(fin_a, y=l / 2 - 0.15, z=zm)
    K.move(fin_b, y=l / 2 - 0.15, z=zm)
    body = K.boolean(body, fin_a, op='UNION')
    body = K.boolean(body, fin_b, op='UNION')

    # --- Pylon blade (thin structural spine) ---
    hb = h / 2 - (zm + 0.1)  # blade height
    blade = K.box("pylon_blade", (0.08, 1.4, hb))
    K.move(blade, z=h / 2 - hb / 2)
    body = K.boolean(body, blade, op='UNION')

    return body
