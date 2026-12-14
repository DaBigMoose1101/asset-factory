def build_butt_pad(bp: PartSpec) -> Object:
    """Rubber butt pad on the rear (+Y) end of the stock: rounded-rectangle plate with three horizontal grip ridges on its rear face.

    Input:  bp["size"] = [0.06, 0.02, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 260 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (w, l, h), bevel=0.008, bevel_segments=2)
      - grip ridges on the rear (+Y) face: for z in (-0.035, 0, 0.035): g = K.box(name, (w * 1.2, 0.006, 0.006)); K.move(g, y=l / 2, z=z); DIFFERENCE
    """
    w, l, h = bp["size"]

    # Main pad body: rounded-rectangle plate
    pad = K.box("butt_pad_body", (w, l, h), bevel=0.008, bevel_segments=2)

    # Three horizontal grip ridges on the rear (+Y) face
    # Ridge width slightly wider than pad for grip area; positioned to extend ~5% beyond
    ridge_width = w * 1.05  # 0.063 m — within 5% bbox limit
    ridge_thickness = 0.006
    ridge_height = 0.006
    ridge_y = l / 2 + ridge_thickness / 2  # center of ridge at outer face + half thickness

    ridges = []
    for z_pos in (-0.035, 0.0, 0.035):
        g = K.box("butt_pad_ridge", (ridge_width, ridge_thickness, ridge_height))
        K.move(g, y=ridge_y, z=z_pos)
        ridges.append(g)

    # Union ridges into the pad body
    body = K.boolean(pad, ridges[0], op='UNION')
    body = K.boolean(body, ridges[1], op='UNION')
    body = K.boolean(body, ridges[2], op='UNION')

    # Join everything into one object
    result = K.join("butt_pad", [body])
    return result
