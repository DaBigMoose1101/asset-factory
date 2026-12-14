def build_toolbox_left(bp: PartSpec) -> Object:
    """Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.4, 0.8, 0.28] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.035)); K.move(body, z=-0.0175)
      - lid = K.box(name, (w, l, 0.04), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.02); UNION   (lid overhangs 0.01 m)
      - latches on the outer +X face: for y in (-l / 4, l / 4): K.box(name, (0.02, 0.06, 0.07)) moved to (w / 2 - 0.02, y, h / 2 - 0.08); UNION
    """
    w, l, h = bp["size"]
    name = bp["name"]

    # Main body box
    body = K.box(f"{name}_body", (w - 0.02, l - 0.02, h - 0.035))
    K.move(body, z=-0.0175)

    # Overhanging lid (slightly wider/longer than body, sits on top)
    lid = K.box(f"{name}_lid", (w, l, 0.04), bevel=0.008, bevel_segments=1)
    K.move(lid, z=h / 2 - 0.02)
    K.boolean(body, lid, op='UNION')

    # Two latches on the outer +X face
    for y_pos in (-l / 4, l / 4):
        latch = K.box(f"{name}_latch_{y_pos:+.2f}", (0.02, 0.06, 0.07))
        K.move(latch, x=w / 2 - 0.02, y=y_pos, z=h / 2 - 0.08)
        K.boolean(body, latch, op='UNION')

    return K.join(name, [body])
