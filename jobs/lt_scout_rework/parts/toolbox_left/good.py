def build_toolbox_left(bp: PartSpec) -> Object:
    """Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.3, 0.8, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.03)); K.move(body, z=-0.015)
      - lid = K.box(name, (w, l, 0.035), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.0175); UNION   (lid overhangs 0.01 m)
      - latches on the outer +X face: for y in (-l / 4, l / 4): K.box(name, (0.02, 0.05, 0.06)) moved to (w / 2 - 0.02, y, h / 2 - 0.07); UNION
    """
    w, l, h = bp["size"]

    # Body box (slightly smaller than full size)
    body = K.box("toolbox_left_body", (w - 0.02, l - 0.02, h - 0.03))
    K.move(body, z=-0.015)

    # Lid box with bevel (overhangs body by 0.01 m on each side)
    lid = K.box("toolbox_left_lid", (w, l, 0.035), bevel=0.008, bevel_segments=1)
    K.move(lid, z=h / 2 - 0.0175)

    # Boolean union lid onto body
    K.boolean(body, lid, op='UNION')

    # Two latches on the +X face
    latch_positions = [(-l / 4, l / 4)]
    for y_pos in latch_positions[0]:
        latch = K.box(f"toolbox_left_latch_{y_pos:+.1f}", (0.02, 0.05, 0.06))
        K.move(latch, x=w / 2 - 0.02, y=y_pos, z=h / 2 - 0.07)
        K.boolean(body, latch, op='UNION')

    return K.join("toolbox_left", [body])
