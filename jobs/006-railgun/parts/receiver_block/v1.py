def build_receiver_block(bp: PartSpec) -> Object:
    """Blocky rectangular receiver: box with chamfered long edges, two panel seam grooves around it, a grid of heat vent slots on the right (-X) side, a magazine opening underneath, a thin indicator strip recess along the left (+X) side.

    Input:  bp["size"] = [0.09, 0.5, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2   (the receiver is centred at world y 0, so local y = world y)
      - body = K.box(name, (w, l, h))
      - long edge chamfers: for sx in (-1, 1) and sz in (-1, 1): c = K.box(name, (0.016, l * 1.2, 0.016)); K.rotate(c, y_deg=45); K.move(c, x=sx * hx, z=sz * hz); K.boolean(body, c)
      - panel seams around the body at y in (-0.1, 0.12): strips K.box(name, (w * 1.2, 0.004, 0.004)) at (0, y, +/- hz) and K.box(name, (0.004, 0.004, h * 1.2)) at (+/- hx, y, 0); DIFFERENCE each
      - heat vents on the right (-X) side: v = K.box(name, (0.01, 0.03, 0.008)); K.move(v, x=-hx, y=-0.04, z=0.02); K.array(v, 4, (0, 0.04, 0));
        copy it for z = 0.045 and z = 0.07; DIFFERENCE all   (a 4 x 3 grid of slots 0.005 m deep)
      - magazine opening: cut = K.box(name, (0.037, 0.092, 0.06)); K.move(cut, y=-0.14, z=-hz); K.boolean(body, cut)
      - indicator strip recess on the left (+X) side: s = K.box(name, (0.006, 0.3, 0.008)); K.move(s, x=hx, y=-0.05, z=0.05); K.boolean(body, s)
    """
    w, l, h = bp["size"]
    hx, hy, hz = w / 2, l / 2, h / 2

    # Main body
    body = K.box("receiver_body", (w, l, h))

    # --- Chamfered long edges (4 corners along the length) ---
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = K.box(f"chamfer_{sx}{sz}", (0.016, l * 1.2, 0.016))
            K.rotate(c, y_deg=45)
            K.move(c, x=sx * hx, z=sz * hz)
            K.boolean(body, c)

    # --- Panel seam grooves at y = -0.1 and y = 0.12 ---
    for seam_y in (-0.1, 0.12):
        # Long strips along X at top and bottom z edges
        s1 = K.box(f"seam_xy_{seam_y}_pos", (w * 1.2, 0.004, 0.004))
        K.move(s1, y=seam_y, z=hz)
        K.boolean(body, s1)

        s2 = K.box(f"seam_xy_{seam_y}_neg", (w * 1.2, 0.004, 0.004))
        K.move(s2, y=seam_y, z=-hz)
        K.boolean(body, s2)

        # End strips along Z at left and right x edges
        s3 = K.box(f"seam_xz_{seam_y}_pos", (0.004, 0.004, h * 1.2))
        K.move(s3, x=hx, y=seam_y, z=0)
        K.boolean(body, s3)

        s4 = K.box(f"seam_xz_{seam_y}_neg", (0.004, 0.004, h * 1.2))
        K.move(s4, x=-hx, y=seam_y, z=0)
        K.boolean(body, s4)

    # --- Heat vent slots on the right (-X) side: 4x3 grid ---
    vent_cuts = []
    for row_z in (0.02, 0.045, 0.07):
        for col_idx in range(4):
            v = K.box(f"vent_{col_idx}_{row_z}", (0.01, 0.03, 0.008))
            K.move(v, x=-hx, y=-0.04 + col_idx * 0.04, z=row_z)
            vent_cuts.append(v)

    for v in vent_cuts:
        K.boolean(body, v)

    # --- Magazine opening underneath ---
    mag_cut = K.box("mag_cut", (0.037, 0.092, 0.06))
    K.move(mag_cut, y=-0.14, z=-hz)
    K.boolean(body, mag_cut)

    # --- Indicator strip recess on the left (+X) side ---
    indicator = K.box("indicator", (0.006, 0.3, 0.008))
    K.move(indicator, x=hx, y=-0.05, z=0.05)
    K.boolean(body, indicator)

    return body
