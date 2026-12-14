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
    segs = 16

    # --- Build outer stadium shape ---
    # Left end cylinder (centered at y=-c in profile plane)
    left = K.cylinder(name + "_left", R, w, segments=segs, axis='X')
    K.move(left, y=-c)

    # Right end cylinder
    right = K.cylinder(name + "_right", R, w, segments=segs, axis='X')
    K.move(right, y=c)

    # Middle box connecting the two ends
    mid = K.box(name + "_mid", (w, 2 * c, 2 * R))

    belt = K.join(name + "_belt", [left, right, mid])

    # --- Through hole (inner stadium profile) ---
    ir = R - t

    # Make hole same depth as belt so bounding box stays correct
    i_left = K.cylinder(name + "_hole_l", ir, w, segments=segs, axis='X')
    K.move(i_left, y=-c)

    i_right = K.cylinder(name + "_hole_r", ir, w, segments=segs, axis='X')
    K.move(i_right, y=c)

    i_mid = K.box(name + "_hole_mid", (w, 2 * c, 2 * ir))

    hole = K.join(name + "_hole", [i_left, i_right, i_mid])
    K.boolean(belt, hole, op='DIFFERENCE')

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
