def build_commander_sight(bp: PartSpec) -> Object:
    """Independent commander sight: short round pedestal with a boxy head on top and a recessed window on its front (-Y) face.

    Input:  bp["size"] = [0.35, 0.35, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zb = -h / 2
      - pedestal = K.cylinder(name, radius=0.08, depth=0.22, segments=12, axis="Z"); K.move(pedestal, z=zb + 0.11)
      - head = K.box(name, (w, l, 0.28), bevel=0.02, bevel_segments=1); K.move(head, z=h / 2 - 0.14); UNION
      - window: cut = K.box(name, (0.22, 0.06, 0.12)); K.move(cut, y=-l / 2, z=h / 2 - 0.14); K.boolean(head, cut)   (0.03 m deep)
      - visor over the window: v = K.box(name, (0.26, 0.04, 0.03)); K.move(v, y=-l / 2 + 0.02, z=h / 2 - 0.05); UNION
    """
    w, l, h = bp["size"]
    zb = -h / 2
    name = "commander_sight"

    # Pedestal: short round cylinder at the base
    pedestal = K.cylinder(f"{name}_pedestal", radius=0.08, depth=0.22, segments=12, axis="Z")
    K.move(pedestal, z=zb + 0.11)

    # Head: boxy top section with bevelled edges
    head = K.box(f"{name}_head", (w, l, 0.28), bevel=0.02, bevel_segments=1)
    K.move(head, z=h / 2 - 0.14)

    # Union pedestal and head together
    body = K.join(f"{name}_body", [pedestal, head])

    # Window recess: boolean cut into the front (-Y) face of the head
    cut = K.box(f"{name}_cut", (0.22, 0.06, 0.12))
    K.move(cut, y=-l / 2, z=h / 2 - 0.14)
    K.boolean(body, cut, op='DIFFERENCE')

    # Visor: small box protruding over the window on the front face
    visor = K.box(f"{name}_visor", (0.26, 0.04, 0.03))
    K.move(visor, y=-l / 2 + 0.02, z=h / 2 - 0.05)
    K.boolean(body, visor, op='UNION')

    return body
