def build_butt_pad(bp: PartSpec) -> Object:
    """Rubber butt pad: rounded-rectangle plate with three horizontal grip ridges on its rear (+Y) face.

    Input:  bp["size"] = [0.065, 0.025, 0.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (w, l, h), bevel=0.008, bevel_segments=2)
      - grip ridges on the rear (+Y) face: for z in (-0.04, 0.0, 0.04): g = K.box(name, (w * 1.2, 0.006, 0.006)); K.move(g, y=l / 2, z=z); DIFFERENCE
    """
    w, l, h = bp["size"]
    pad = K.box("butt_pad_body", (w, l, h), bevel=0.008, bevel_segments=2)

    # Three horizontal grip ridges (grooves) on the rear (+Y) face
    ridge_z_positions = (-0.04, 0.0, 0.04)
    ridge_width = w * 1.2
    ridge_depth = 0.006
    ridge_height = 0.006

    for z in ridge_z_positions:
        g = K.box("butt_pad_grip", (ridge_width, ridge_depth, ridge_height))
        K.move(g, y=l / 2, z=z)
        K.boolean(pad, g, op='DIFFERENCE')

    return K.join("butt_pad", [pad])
