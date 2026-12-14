def build_magazine(bp: PartSpec) -> Object:
    """Detachable slug magazine: straight blocky box with chamfered vertical edges, a long window slot on the left (+X) side, two grip ribs on the front, a wider base plate.

    Input:  bp["size"] = [0.035, 0.09, 0.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.004, l - 0.006, h - 0.012)); K.move(body, z=0.006)
      - vertical edge chamfers: for sx in (-1, 1) and sy in (-1, 1): c = K.box(name, (0.008, 0.008, h * 1.2)); K.rotate(c, z_deg=45);
        K.move(c, x=sx * (w - 0.004) / 2, y=sy * (l - 0.006) / 2); K.boolean(body, c)
      - window slot on the +X side: K.box(name, (0.006, 0.012, h * 0.6)) at (w / 2 - 0.002, 0, 0.01); DIFFERENCE
      - front grip ribs: for z in (-0.03, 0.0): K.box(name, (w - 0.01, 0.003, 0.008)) at (0, -l / 2 + 0.0015, z); UNION   (front at -l/2)
      - base plate = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1); K.move(it, z=-h / 2 + 0.006); UNION
    """
    w, l, h = bp["size"]
    name = "magazine"

    # Main body - slightly smaller than full size, shifted up
    body = K.box(name, (w - 0.004, l - 0.006, h - 0.012))
    K.move(body, z=0.006)

    # Vertical edge chamfers - 4 diagonal boxes that carve out chamfers
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = K.box(name, (0.008, 0.008, h * 1.2))
            K.rotate(c, z_deg=45)
            K.move(c, x=sx * (w - 0.004) / 2, y=sy * (l - 0.006) / 2)
            K.boolean(body, c, op='DIFFERENCE')

    # Window slot on the +X side
    win = K.box(name, (0.006, 0.012, h * 0.6))
    K.move(win, x=w / 2 - 0.002, z=0.01)
    K.boolean(body, win, op='DIFFERENCE')

    # Front grip ribs - two small boxes on the front (-Y) face
    for rz in (-0.03, 0.0):
        rib = K.box(name, (w - 0.01, 0.003, 0.008))
        K.move(rib, y=-l / 2 + 0.0015, z=rz)
        K.boolean(body, rib, op='UNION')

    # Base plate - wider plate at the bottom
    base = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)
    K.boolean(body, base, op='UNION')

    return K.join(name, [body])
