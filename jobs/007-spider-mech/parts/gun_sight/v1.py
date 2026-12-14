def build_gun_sight(bp: PartSpec) -> Object:
    """Gunner's sight head on top of the receiver: armoured box with a chamfered top front (-Y) edge, a visor hood over the front, thin protective wings on both sides.

    Input:  bp["size"] = [0.14, 0.3, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - head = K.profile(name, points=[(-l / 2, -h / 2), (-l / 2, h / 2 - 0.06), (-l / 2 + 0.08, h / 2 - 0.02), (l / 2, h / 2 - 0.02), (l / 2, -h / 2)], depth=w - 0.02, axis="X")   (points are (y, z))
      - K.bevel_edges(head, 0.008, segments=1)
      - hood = K.box(name, (w - 0.02, 0.12, 0.02)); K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)   (top at +h/2)
      - wings: for sx in (1, -1): wg = K.box(name, (0.01, l * 0.5, h * 0.6)); K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)
      - return K.join(name, [head, hood, wings...])
    """
    w, l, h = bp["size"]
    name = bp["name"]

    # Main head profile — side silhouette extruded along X
    head = K.profile(
        name + "_head",
        points=[
            (-l / 2, -h / 2),
            (-l / 2, h / 2 - 0.06),
            (-l / 2 + 0.08, h / 2 - 0.02),
            (l / 2, h / 2 - 0.02),
            (l / 2, -h / 2),
        ],
        depth=w - 0.02,
        axis="X",
    )
    K.bevel_edges(head, 0.008, segments=1)

    # Visor hood at the front-top edge
    hood = K.box(name + "_hood", (w - 0.02, 0.12, 0.02))
    K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)

    # Thin protective wings on both sides
    wings: list[Object] = []
    for sx in (1, -1):
        wg = K.box(name + f"_wing_{sx}", (0.01, l * 0.5, h * 0.6))
        K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)
        wings.append(wg)

    return K.join(name, [head, hood] + wings)
