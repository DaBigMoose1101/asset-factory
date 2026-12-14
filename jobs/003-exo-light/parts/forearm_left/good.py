def build_forearm_left(bp: PartSpec) -> Object:
    """Forearm built upright along Z (the blueprint tilts it forward): armoured box wider at the wrist end (-Z), a piston along its inner (-X) face.

    Input:  bp["size"] = [0.2, 0.22, 0.48] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: elbow end at +Z, wrist end at -Z)
      - body = K.box(name, (0.16, 0.18, h), bevel=0.015, bevel_segments=1); K.taper(body, axis="Z", factor=0.8)   (narrower at the elbow)
      - wrist cuff = K.box(name, (w, l, 0.06), bevel=0.01, bevel_segments=1); K.move(it, z=-h / 2 + 0.03); UNION   (fills the bbox in x and y)
      - outer plate = K.box(name, (0.02, 0.16, h * 0.55)); K.move(it, x=w / 2 - 0.01, z=-0.03); UNION
      - inner piston: rod = K.cylinder(name, radius=0.018, depth=h * 0.6, segments=8, axis="Z"); sleeve = K.cylinder(name, radius=0.025, depth=h * 0.3, segments=8, axis="Z");
        move both to x=-w / 2 + 0.025 (sleeve z=+h * 0.12); UNION both
    """
    w, l, h = bp["size"]

    # --- main body: tapered box, wider at wrist (-Z), narrower at elbow (+Z) ---
    body = K.box("forearm_left_body", (0.16, 0.18, h), bevel=0.015, bevel_segments=1)
    K.taper(body, axis="Z", factor=0.8)

    # --- wrist cuff: fills the full x/y extent at the wrist end ---
    wrist_cuff = K.box("forearm_left_wrist", (w, l, 0.06), bevel=0.01, bevel_segments=1)
    K.move(wrist_cuff, z=-h / 2 + 0.03)

    # --- outer armor plate on the +X (outer) face ---
    outer_plate = K.box("forearm_left_plate", (0.02, 0.16, h * 0.55))
    K.move(outer_plate, x=w / 2 - 0.01, z=-0.03)

    # --- inner piston assembly on the -X (inner) face ---
    rod = K.cylinder("forearm_left_rod", radius=0.018, depth=h * 0.6, segments=8, axis="Z")
    K.move(rod, x=-w / 2 + 0.025)

    sleeve = K.cylinder("forearm_left_sleeve", radius=0.025, depth=h * 0.3, segments=8, axis="Z")
    K.move(sleeve, x=-w / 2 + 0.025, z=h * 0.12)

    # --- union everything into one object ---
    return K.join("forearm_left", [body, wrist_cuff, outer_plate, rod, sleeve])
