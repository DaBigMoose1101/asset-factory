def build_turret_bustle(bp: PartSpec) -> Object:
    """Rear turret bustle (ammo rack): box with a chamfered rear-lower edge, sides leaning in, three blow-out panels recessed into the roof.

    Input:  bp["size"] = [2.6, 1.3, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (hy - 0.35, -hz), (hy, -hz + 0.25), (hy, hz), (-hy, hz)
        -> K.profile(name, points, depth=w, axis="X")   (rear-lower edge chamfered)
      - K.taper(ob, axis="Z", factor=0.92)
      - blow-out panels: for x in (-0.8, 0.0, 0.8): cut = K.box(name, (0.65, 0.8, 0.04)); K.move(cut, x=x, z=hz); K.boolean(ob, cut)   (0.02 m deep recesses)
      - K.bevel_edges(ob, 0.015, segments=1)
    """
    w, l, h = bp["size"]
    hy, hz = l / 2, h / 2

    # Side outline with chamfered rear-lower edge, extruded along X
    points = [
        (-hy, -hz),           # left-bottom
        (hy - 0.35, -hz),     # chamfer start on right
        (hy, -hz + 0.25),     # chamfer end on right
        (hy, hz),             # right-top
        (-hy, hz),            # left-top
    ]
    ob = K.profile("turret_bustle_profile", points, depth=w, axis="X")

    # Taper so sides lean in toward the top
    K.taper(ob, axis="Z", factor=0.92)

    # Three blow-out panel recesses (0.02 m deep)
    for x_pos in (-0.8, 0.0, 0.8):
        cut = K.box("bustle_panel_cut", (0.65, 0.8, 0.06))
        K.move(cut, x=x_pos, z=hz - 0.01)
        K.boolean(ob, cut)

    # Soften edges
    K.bevel_edges(ob, 0.015, segments=1)

    return ob
