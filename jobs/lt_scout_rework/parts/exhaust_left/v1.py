def build_exhaust_left(bp: PartSpec) -> Object:
    """Exhaust box on the rear plate with three horizontal slots on its rear (+Y) face.

    Input:  bp["size"] = [0.4, 0.2, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h), bevel=0.012, bevel_segments=1)
      - three slots in the rear (+Y) face: for z in (-0.07, 0.0, 0.07): cutter K.box(name, (w * 0.7, 0.08, 0.03)),
        K.move(cutter, y=l / 2, z=z); K.boolean(body, cutter)   (0.04 m deep slots)
    """
    w, l, h = bp["size"]
    body = K.box("exhaust_left_body", (w, l, h), bevel=0.012, bevel_segments=1)

    slot_depth = 0.08
    slot_width = w * 0.7
    slot_height = 0.03
    z_positions = (-0.07, 0.0, 0.07)

    for z in z_positions:
        cutter = K.box("exhaust_left_slot_cutter", (slot_width, slot_depth, slot_height))
        K.move(cutter, y=l / 2, z=z)
        K.boolean(body, cutter)

    return K.join("exhaust_left", [body])
