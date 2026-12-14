def build_hand_left(bp: PartSpec) -> Object:
    """Three-finger claw pointing forward (-Y): palm block, two jointed fingers on top and an opposed thumb below, all angled slightly inward.

    Input:  bp["size"] = [0.2, 0.25, 0.22] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - cuff = K.box(name, (w, 0.04, h), bevel=0.02, bevel_segments=1); K.move(cuff, y=l / 2 - 0.02)   (rounded square wrist cuff, back at +l/2)
      - palm = K.box(name, (0.14, 0.1, 0.12), bevel=0.01, bevel_segments=1); K.move(palm, y=l / 2 - 0.09); UNION
      - two fingers on top: for x in (-0.04, 0.04): seg1 = K.box(name, (0.035, 0.08, 0.04)) at (x, 0.0, 0.05);
        seg2 = K.box(name, (0.03, 0.07, 0.035)); K.rotate(seg2, x_deg=20) (tip curls down); K.move(seg2, x=x, y=-0.07, z=0.035); UNION both
      - thumb below: t = K.box(name, (0.04, 0.12, 0.04)); K.rotate(t, x_deg=-15) (tip curls up); K.move(t, y=-0.03, z=-0.06); UNION
      - check K.dims: the fingertip must reach y = -l/2; shift the finger segments along y if short
    """
    w, l, h = bp["size"]

    # Wrist cuff - rounded square at the back (+Y side)
    cuff = K.box("hand_left_cuff", (w, 0.04, h), bevel=0.02, bevel_segments=1)
    K.move(cuff, y=l / 2 - 0.02)

    # Palm block
    palm = K.box("hand_left_palm", (0.14, 0.1, 0.12), bevel=0.01, bevel_segments=1)
    K.move(palm, y=l / 2 - 0.09)

    # Two fingers on top, each with two segments
    finger_parts = []
    for x in (-0.04, 0.04):
        seg1 = K.box("hand_left_finger_seg1", (0.035, 0.08, 0.04))
        K.move(seg1, x=x, y=0.0, z=0.05)

        seg2 = K.box("hand_left_finger_seg2", (0.03, 0.07, 0.035))
        K.rotate(seg2, x_deg=20)
        K.move(seg2, x=x, y=-0.07, z=0.035)

        finger_parts.append(seg1)
        finger_parts.append(seg2)

    # Opposed thumb below
    thumb = K.box("hand_left_thumb", (0.04, 0.12, 0.04))
    K.rotate(thumb, x_deg=-15)
    K.move(thumb, y=-0.03, z=-0.06)

    # Boolean union all parts to avoid degenerate faces from overlapping bevels
    result = cuff
    for part in [palm] + finger_parts + [thumb]:
        result = K.boolean(result, part, op='UNION', solver='EXACT')

    # Fit to target size
    K.fit(result, bp["size"])

    # Smooth shading for mechanical look
    K.shade_auto(result, angle_deg=30)

    return result
