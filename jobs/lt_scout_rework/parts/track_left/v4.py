def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.5, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.07 (belt thickness)
      - stadium from cylinders + box: left cyl at (0,-c,0), right cyl at (0,c,0), middle box
      - hole: same shape with radius R-t, boolean DIFFERENCE
      - grousers: n = int(2 * c / 0.485) + 1, boxes on top/bottom runs, UNION
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03       # belt outer radius
    t = 0.07           # belt thickness
    c = l / 2 - r      # half straight section length

    name = bp["id"]

    def make_stadium(outer_rad: float, inner_rad: float = None) -> Object:
        """Build a stadium shape from two end cylinders and a middle box.
        If inner_rad is given, boolean it out as a through hole."""
        segs = 16

        # Left end cylinder (centered at y=-c in profile plane → y=-c in 3D)
        left = K.cylinder(name + "_left", outer_rad, w, segments=segs, axis='X')
        K.move(left, y=-c)

        # Right end cylinder
        right = K.cylinder(name + "_right", outer_rad, w, segments=segs, axis='X')
        K.move(right, y=c)

        # Middle box connecting the two ends
        mid = K.box(name + "_mid", (w, 2 * c, 2 * outer_rad))

        belt = K.join(name + "_stadium", [left, right, mid])

        if inner_rad is not None:
            # Build inner stadium for the through hole
            i_left = K.cylinder(name + "_hole_l", inner_rad, w * 1.5, segments=segs, axis='X')
            K.move(i_left, y=-c)

            i_right = K.cylinder(name + "_hole_r", inner_rad, w * 1.5, segments=segs, axis='X')
            K.move(i_right, y=c)

            i_mid = K.box(name + "_hole_mid", (w * 1.5, 2 * c, 2 * inner_rad))

            hole = K.join(name + "_hole_stadium", [i_left, i_right, i_mid])
            K.boolean(belt, hole, op='DIFFERENCE')

        return belt

    # --- Belt body (outer stadium profile) ---
    belt = make_stadium(R)

    # --- Through hole (inner stadium profile) ---
    # Rebuild with inner hole
    belt = make_stadium(R, R - t)

    # --- Grouser bars (reduced count for triangle budget) ---
    n = int(2 * c / 0.485) + 1
    spacing = 2 * c / (n - 1)

    # Bottom grousers
    g = K.box(name + "_grouser", (w, 0.06, 0.03))
    K.move(g, y=-c, z=-R - 0.015)
    g = K.array(g, n, (0, spacing, 0))
    belt = K.boolean(belt, g, op="UNION")

    # Top grousers
    g = K.box(name + "_grouser_top", (w, 0.06, 0.03))
    K.move(g, y=-c, z=R + 0.015)
    g = K.array(g, n, (0, spacing, 0))
    belt = K.boolean(belt, g, op="UNION")

    return belt
