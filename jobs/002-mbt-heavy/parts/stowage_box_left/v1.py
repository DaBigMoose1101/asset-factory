def build_stowage_box_left(bp: PartSpec) -> Object:
    """Turret side stowage box: body with an overhanging lid, three vertical ribs and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.35, 1.4, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.04)); K.move(body, x=-0.01, z=-0.02)
      - lid = K.box(name, (w, l, 0.04), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.02); UNION
      - ribs on the outer +X face: for y in (-0.45, 0.0, 0.45): K.box(name, (0.02, 0.05, h - 0.06)) moved to (w / 2 - 0.02, y, -0.03); UNION
      - latches: for y in (-0.22, 0.22): K.box(name, (0.02, 0.06, 0.07)) moved to (w / 2 - 0.02, y, h / 2 - 0.09); UNION
    """
    w, l, h = bp["size"]
    name = "stowage_box_left"

    # Main body
    body = K.box(name, (w - 0.02, l - 0.02, h - 0.04))
    K.move(body, x=-0.01, z=-0.02)

    # Overhanging lid with bevel
    lid = K.box(name + "_lid", (w, l, 0.04), bevel=0.008, bevel_segments=1)
    K.move(lid, z=h / 2 - 0.02)

    # Three vertical ribs on the outer +X face
    ribs = []
    for y_pos in (-0.45, 0.0, 0.45):
        rib = K.box(name + "_rib", (0.02, 0.05, h - 0.06))
        K.move(rib, x=w / 2 - 0.02, y=y_pos, z=-0.03)
        ribs.append(rib)

    # Two latches on the outer +X face
    latches = []
    for y_pos in (-0.22, 0.22):
        latch = K.box(name + "_latch", (0.02, 0.06, 0.07))
        K.move(latch, x=w / 2 - 0.02, y=y_pos, z=h / 2 - 0.09)
        latches.append(latch)

    # Union all parts together
    all_objs = [body, lid] + ribs + latches
    return K.join(name, all_objs)
