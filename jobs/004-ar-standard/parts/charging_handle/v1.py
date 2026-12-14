def build_charging_handle(bp: PartSpec) -> Object:
    """Side charging handle sticking out of the left (+X) side: short stem and a knurled-looking knob with three grooves.

    Input:  bp["size"] = [0.03, 0.04, 0.02] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (the receiver is on the -X side; the knob sticks out toward +X)
      - stem = K.box(name, (0.016, 0.012, 0.008)); K.move(stem, x=-w / 2 + 0.008)
      - knob = K.box(name, (0.015, l, h), bevel=0.004, bevel_segments=1); K.move(knob, x=w / 2 - 0.0075); UNION
      - grip grooves on the knob's outer face: for y in (-0.01, 0.0, 0.01): g = K.box(name, (0.006, 0.003, h * 1.2)); K.move(g, x=w / 2, y=y); DIFFERENCE
    """
    w, l, h = bp["size"]
    name = "charging_handle"

    # Stem: short connector that attaches to the receiver on the -X side
    stem = K.box(f"{name}_stem", (0.016, 0.012, 0.008))
    K.move(stem, x=-w / 2 + 0.008)

    # Knob: wider, bevelled part on the +X side for gripping
    knob = K.box(f"{name}_knob", (0.015, l, h), bevel=0.004, bevel_segments=1)
    K.move(knob, x=w / 2 - 0.0075)

    # Union stem and knob into one body
    handle = K.boolean(stem, knob, op='UNION')

    # Three grip grooves cut into the knob's outer face for knurled texture
    for y in (-0.01, 0.0, 0.01):
        g = K.box(f"{name}_groove_{y:+.2f}", (0.006, 0.003, h * 1.2))
        K.move(g, x=w / 2, y=y)
        handle = K.boolean(handle, g, op='DIFFERENCE')

    return handle
