def build_turret_cheek_left(bp: PartSpec) -> Object:
    """Arrowhead cheek armour block on the turret front: in plan the front edge sweeps back toward the outer side, with three bolt heads on top.

    Input:  bp["size"] = [0.7, 1.2, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y): (-hx, -hy), (hx, -hy + 0.7), (hx, hy), (-hx, hy)
        -> K.profile(name, points, depth=h, axis="Z")   (inner front corner forward, outer side swept back: an arrowhead with its twin)
      - K.taper(ob, axis="Z", factor=0.92); K.bevel_edges(ob, 0.02, segments=1)
      - bolt heads on top: for y in (-0.1, 0.15, 0.4): b = K.cylinder(name, radius=0.03, depth=0.03, segments=8, axis="Z");
        K.move(b, x=0.0, y=y, z=h / 2 - 0.015); UNION   (heads sink 0.015 m, tops at +h/2)
    """
    w, l, h = bp["size"]
    hx, hy = w / 2, l / 2

    # --- Arrowhead profile in plan (XY plane), extruded along Z ---
    points = [
        (-hx, -hy),       # bottom-left  (-0.35, -0.6)
        (hx, -hy + 0.7),  # front-right swept back  (0.35, 0.1)
        (hx, hy),         # top-right  (0.35, 0.6)
        (-hx, hy),        # top-left  (-0.35, 0.6)
    ]
    cheek = K.profile("turret_cheek_left", points, depth=h, axis="Z")

    # --- Taper and bevel ---
    K.taper(cheek, axis="Z", factor=0.92)
    K.bevel_edges(cheek, 0.02, segments=1)

    # --- Bolt heads on top surface ---
    bolt_positions = (-0.1, 0.15, 0.4)
    for y_pos in bolt_positions:
        bolt = K.cylinder(
            f"bolt_{y_pos}", radius=0.03, depth=0.03, segments=8, axis="Z"
        )
        K.move(bolt, x=0.0, y=y_pos, z=h / 2 - 0.015)
        K.boolean(cheek, bolt, op="UNION")

    return cheek
