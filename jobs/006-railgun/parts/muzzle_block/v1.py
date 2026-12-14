def build_muzzle_block(bp: PartSpec) -> Object:
    """Muzzle frame on the rail ends: bevelled block with a square bore opening through it along Y and two small vent slots on its front (-Y) face.

    Input:  bp["size"] = [0.1, 0.06, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, l, h), bevel=0.008, bevel_segments=1)
      - square bore: cut = K.box(name, (0.032, l * 1.5, 0.032)); K.boolean(block, cut)
      - front vent slots: for x in (-0.032, 0.032): K.box(name, (0.012, 0.02, 0.06)) moved to (x, -l / 2, 0); DIFFERENCE   (0.01 m deep)
    """
    w, l, h = bp["size"]

    # Main bevelled block
    block = K.box("muzzle_block_body", (w, l, h), bevel=0.008, bevel_segments=1)

    # Square bore through the block along Y axis
    bore_cut = K.box("muzzle_bore_cut", (0.032, l * 1.5, 0.032))
    K.boolean(block, bore_cut)

    # Two vent slots on the front (-Y) face, ~0.01 m deep into the block
    for x_pos in (-0.032, 0.032):
        vent_cut = K.box("muzzle_vent_cut", (0.012, 0.02, 0.06))
        K.move(vent_cut, x=x_pos, y=-l / 2, z=0)
        K.boolean(block, vent_cut)

    return K.join("muzzle_block", [block])
