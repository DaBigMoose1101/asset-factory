def build_pistol_grip(bp: PartSpec) -> Object:
    """Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat base cap.

    Input:  bp["size"] = [0.032, 0.055, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: receiver end at +Z)
      - side outline (y, z), finger grooves on the front (-Y) edge, palm swell at the back:
        (-0.022, 0.065), (-0.0275, 0.03), (-0.02, 0.015), (-0.0275, 0.0), (-0.02, -0.015), (-0.0275, -0.03), (-0.022, -0.057),
        (0.0275, -0.057), (0.0275, -0.03), (0.024, 0.03), (0.016, 0.065)
        -> grip = K.profile(name, points, depth=w - 0.004, axis="X"); K.bevel_edges(grip, 0.004, segments=1)
      - base cap = K.box(name, (w, l, 0.008), bevel=0.002, bevel_segments=1); K.move(it, z=-h / 2 + 0.004); UNION
    """
    w, l, h = bp["size"]

    # Side profile outline in (y, z) plane, extruded along X
    points = [
        (-0.022, 0.065),
        (-0.0275, 0.03),
        (-0.02, 0.015),
        (-0.0275, 0.0),
        (-0.02, -0.015),
        (-0.0275, -0.03),
        (-0.022, -0.057),
        (0.0275, -0.057),
        (0.0275, -0.03),
        (0.024, 0.03),
        (0.016, 0.065),
    ]
    grip = K.profile("pistol_grip_profile", points, depth=w - 0.004, axis="X")
    K.bevel_edges(grip, 0.004, segments=1)

    # Base cap box at the bottom
    cap = K.box("pistol_grip_cap", (w, l, 0.008), bevel=0.002, bevel_segments=1)
    K.move(cap, z=-h / 2 + 0.004)

    # Union the grip and cap
    grip = K.boolean(grip, cap, op="UNION")

    # Fit to target size to ensure bounding box matches spec
    K.fit(grip, bp["size"])

    return grip
