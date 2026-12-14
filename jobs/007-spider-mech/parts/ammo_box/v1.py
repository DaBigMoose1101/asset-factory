def build_ammo_box(bp: PartSpec) -> Object:
    """Box magazine on the right side of the receiver: tall bevelled box, four horizontal stiffening ribs on its outer (-X) face, a feed chute on its inner (+X) face, a carry handle on top, a latch block on the front (-Y).

    Input:  bp["size"] = [0.3, 0.8, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.08, l - 0.04, h - 0.04), bevel=0.015); K.move(body, z=-0.02)   (bottom at -h/2)
      - ribs: for z in (-0.2, -0.07, 0.06, 0.19): r = K.box(name, (0.04, l - 0.12, 0.03)); K.move(r, x=-w / 2 + 0.02, z=z)   (outer face at -w/2)
      - chute = K.box(name, (0.04, 0.3, 0.2)); K.move(chute, x=w / 2 - 0.02, y=-0.1, z=0.1)   (inner face at +w/2)
      - handle: posts for y in (-0.135, 0.135): K.box(name, (0.04, 0.03, 0.04)) moved to (0, y, h / 2 - 0.04); bar = K.box(name, (0.04, 0.3, 0.03)); K.move(bar, z=h / 2 - 0.015)   (top at +h/2)
      - latch = K.box(name, (0.1, 0.04, 0.12)); K.move(latch, y=-l / 2 + 0.02, z=0.1)   (front at -l/2)
      - return K.join(name, [body, ribs..., chute, posts..., bar, latch])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body: tall bevelled box
    body = K.box(name + "_body", (w - 0.08, l - 0.04, h - 0.04), bevel=0.015)
    K.move(body, z=-0.02)

    # Four horizontal stiffening ribs on outer (-X) face
    ribs = []
    for z_pos in (-0.2, -0.07, 0.06, 0.19):
        r = K.box(name + "_rib", (0.04, l - 0.12, 0.03))
        K.move(r, x=-w / 2 + 0.02, z=z_pos)
        ribs.append(r)

    # Feed chute on inner (+X) face
    chute = K.box(name + "_chute", (0.04, 0.3, 0.2))
    K.move(chute, x=w / 2 - 0.02, y=-0.1, z=0.1)

    # Carry handle on top
    posts = []
    for y_pos in (-0.135, 0.135):
        p = K.box(name + "_post", (0.04, 0.03, 0.04))
        K.move(p, x=0.0, y=y_pos, z=h / 2 - 0.04)
        posts.append(p)
    bar = K.box(name + "_bar", (0.04, 0.3, 0.03))
    K.move(bar, x=0.0, z=h / 2 - 0.015)

    # Latch block on front (-Y)
    latch = K.box(name + "_latch", (0.1, 0.04, 0.12))
    K.move(latch, y=-l / 2 + 0.02, z=0.1)

    # Join everything into one object
    return K.join(name, [body] + ribs + [chute] + posts + [bar, latch])
