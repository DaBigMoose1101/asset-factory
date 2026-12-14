def build_rear_deck(bp: PartSpec) -> Object:
    """Power-pack housing at the back of the body: bevelled box, a row of seven vertical cooling fins on its back (+Y) face, two short exhaust pipes on top.

    Input:  bp["size"] = [0.8, 0.35, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.04, h - 0.1), bevel=0.02); K.move(body, y=-0.02, z=-0.05)   (bottom at -h/2)
      - fins = K.box(name, (0.02, 0.04, h - 0.25)); K.array(fins, 7, (0.07, 0, 0)); K.move(fins, x=-0.21, y=l / 2 - 0.02, z=-0.05)   (back at +l/2)
      - exhausts: for x in (-0.2, 0.2): p = K.cylinder(name, radius=0.04, depth=0.12, segments=12, axis="Z"); K.move(p, x=x, y=0.05, z=h / 2 - 0.06)   (top at +h/2)
      - return K.join(name, [body, fins, pipes...])
    """
    w, l, h = bp["size"]
    name = bp["name"]

    # Main body — bevelled box, bottom at -h/2
    body = K.box(name, (w, l - 0.04, h - 0.1), bevel=0.02)
    K.move(body, y=-0.02, z=-0.05)

    # Seven vertical cooling fins on the back (+Y) face
    fin_box = K.box(name, (0.02, 0.04, h - 0.25))
    fins = K.array(fin_box, 7, (0.07, 0, 0))
    K.move(fins, x=-0.21, y=l / 2 - 0.02, z=-0.05)

    # Two exhaust pipes on top
    pipes = []
    for x in (-0.2, 0.2):
        p = K.cylinder(name, radius=0.04, depth=0.12, segments=12, axis="Z")
        K.move(p, x=x, y=0.05, z=h / 2 - 0.06)
        pipes.append(p)

    return K.join(name, [body, fins] + pipes)
