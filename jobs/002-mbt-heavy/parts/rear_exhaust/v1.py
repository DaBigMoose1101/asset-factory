def build_rear_exhaust(bp: PartSpec) -> Object:
    """Wide exhaust grille on the rear plate: frame with a deep recess on its rear (+Y) face filled with horizontal louvres.

    Input:  bp["size"] = [2, 0.12, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - frame = K.box(name, (w, l, h), bevel=0.01, bevel_segments=1)
      - recess in the rear (+Y) face: cut = K.box(name, (w - 0.1, 0.1, h - 0.08)); K.move(cut, y=l / 2); K.boolean(frame, cut)   (0.05 m deep)
      - louvres: s = K.box(name, (w - 0.1, 0.05, 0.015)); K.rotate(s, x_deg=-30); K.move(s, y=l / 2 - 0.035, z=-h / 2 + 0.07);
        K.array(s, 6, (0, 0, (h - 0.14) / 5)); UNION into frame   (louvres sit inside the recess, never past y = +l/2)
    """
    w, l, h = bp["size"]

    # --- Frame ---
    frame = K.box("rear_exhaust_frame", (w, l, h), bevel=0.01, bevel_segments=1)

    # --- Recess cut on the rear (+Y) face ---
    # The cut box is (w-0.1, 0.1, h-0.08) centred at origin, then shifted to y=l/2
    # so it removes a 0.05 m deep pocket from the rear face.
    cut = K.box("rear_exhaust_cut", (w - 0.1, 0.1, h - 0.08))
    K.move(cut, y=l / 2)
    K.boolean(frame, cut)

    # --- Louvres inside the recess ---
    # Each louvre is a thin plate, tilted back 30° around X.
    # They are arrayed vertically (along Z) across the recess.
    louvre_template = K.box("rear_exhaust_louvre_tpl", (w - 0.1, 0.05, 0.015))
    K.rotate(louvre_template, x_deg=-30)
    K.move(louvre_template, y=l / 2 - 0.035, z=-h / 2 + 0.07)

    # Build an array of 6 louvres manually so we can join them into one object
    spacing = (h - 0.14) / 5
    louvre_list = [louvre_template]
    for i in range(1, 6):
        dup = K.copy(louvre_template, f"rear_exhaust_louvre_{i}")
        K.move(dup, z=spacing * i)
        louvre_list.append(dup)

    louvres = K.join("rear_exhaust_louvres", louvre_list)

    # Union the louvres into the frame
    K.boolean(frame, louvres, op='UNION')

    return K.join("rear_exhaust", [frame])
