def build_gunner_sight(bp: PartSpec) -> Object:
    """Gunner sight doghouse: bevelled box with a recessed window on its front (-Y) face and a tilted armour hood above the window.

    Input:  bp["size"] = [0.6, 0.6, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h - 0.05), bevel=0.02, bevel_segments=1); K.move(body, z=-0.025)
      - window: cut = K.box(name, (w * 0.7, 0.06, 0.12)); K.move(cut, y=-l / 2, z=-0.04); K.boolean(body, cut)   (0.03 m deep)
      - hood: hood = K.box(name, (w * 0.75, 0.25, 0.03)); K.rotate(hood, x_deg=-20)   (front edge raised);
        K.move(hood, y=-l / 2 + 0.12, z=h / 2 - 0.057); UNION   (top of the part at +h/2)
    """
    w, l, h = bp["size"]

    # Main body: bevelled box, shifted down so top sits at +h/2
    body = K.box("gunner_sight_body", (w, l, h - 0.05), bevel=0.02, bevel_segments=1)
    K.move(body, z=-0.025)

    # Window recess: boolean cut into the front (-Y) face, 0.03m deep
    cut = K.box("gunner_sight_window_cut", (w * 0.7, 0.06, 0.12))
    K.move(cut, y=-l / 2, z=-0.04)
    K.boolean(body, cut, op='DIFFERENCE')

    # Tilted armour hood on top
    hood = K.box("gunner_sight_hood", (w * 0.75, 0.25, 0.03))
    K.rotate(hood, x_deg=-20)
    K.move(hood, y=-l / 2 + 0.12, z=h / 2 - 0.057)
    K.boolean(body, hood, op='UNION')

    return K.join("gunner_sight", [body])
