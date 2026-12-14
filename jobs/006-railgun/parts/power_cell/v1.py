def build_power_cell(bp: PartSpec) -> Object:
    """Detachable power cell clipped to the left (+X) side of the receiver: rounded box with a raised latch at the rear end and a glowing strip groove along its outer (+X) face.

    Input:  bp["size"] = [0.03, 0.16, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (the receiver is on the -X side)
      - cell = K.box(name, (w - 0.004, l - 0.012, h), bevel=0.008, bevel_segments=2); K.move(cell, x=-0.002, y=-0.006)
      - glow strip groove on the outer (+X) face: g = K.box(name, (0.006, l * 0.7, 0.01)); K.move(g, x=(w - 0.004) / 2 - 0.002, y=-0.01); K.boolean(cell, g)
      - latch at the rear: K.box(name, (w, 0.012, 0.03), bevel=0.003, bevel_segments=1) moved to (0, l / 2 - 0.006, 0); UNION
    """
    w, l, h = bp["size"]

    # Main body: rounded box, offset toward -X (receiver side)
    cell = K.box("power_cell_body", (w - 0.004, l - 0.012, h), bevel=0.008, bevel_segments=2)
    K.move(cell, x=-0.002, y=-0.006)

    # Glow strip groove on the outer (+X) face - boolean DIFFERENCE
    groove = K.box("power_cell_groove", (0.006, l * 0.7, 0.01))
    K.move(groove, x=(w - 0.004) / 2 - 0.002, y=-0.01)
    K.boolean(cell, groove, op='DIFFERENCE')

    # Raised latch at the rear (+Y end) - boolean UNION
    latch = K.box("power_cell_latch", (w, 0.012, 0.03), bevel=0.003, bevel_segments=1)
    K.move(latch, x=0.0, y=l / 2 - 0.006, z=0.0)
    K.boolean(cell, latch, op='UNION')

    return K.join("power_cell", [cell])
