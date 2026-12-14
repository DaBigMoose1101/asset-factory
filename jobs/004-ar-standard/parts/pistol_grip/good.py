def build_pistol_grip(bp: PartSpec) -> Object:
    """Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat base cap.

    Input:  bp["size"] = [0.03, 0.05, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: receiver end at +Z)
      - side outline (y, z), finger grooves on the front (-Y) edge, palm swell at the back:
        (-0.02, 0.065), (-0.025, 0.03), (-0.018, 0.015), (-0.025, 0.0), (-0.018, -0.015), (-0.025, -0.03), (-0.02, -0.057),
        (0.025, -0.057), (0.025, -0.03), (0.022, 0.03), (0.015, 0.065)
        -> grip = K.profile(name, points, depth=w - 0.004, axis="X"); K.bevel_edges(grip, 0.004, segments=1)
      - base cap = K.box(name, (w, l, 0.008), bevel=0.002, bevel_segments=1); K.move(it, z=-h / 2 + 0.004); UNION   (bottom at -h/2, full width)
    """
    w, l, h = bp["size"]

    # Side profile outline in (y, z), extruded along X
    points = [
        (-0.02, 0.065),
        (-0.025, 0.03),
        (-0.018, 0.015),
        (-0.025, 0.0),
        (-0.018, -0.015),
        (-0.025, -0.03),
        (-0.02, -0.057),
        (0.025, -0.057),
        (0.025, -0.03),
        (0.022, 0.03),
        (0.015, 0.065),
    ]

    # Main grip body: profile extruded along X
    grip = K.profile("grip_body", points, depth=w - 0.004, axis="X")
    K.bevel_edges(grip, 0.004, segments=1)

    # Base cap: flat box at the bottom, unioned into the grip
    cap = K.box("grip_cap", (w, l, 0.008), bevel=0.002, bevel_segments=1)
    K.move(cap, z=-h / 2 + 0.004)
    K.boolean(grip, cap, op="UNION")

    # Center and return
    K.center(grip)
    return grip
