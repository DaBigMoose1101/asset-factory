def build_knee_joint_rear_left(bp: PartSpec) -> Object:
    """Knee hinge of the rear (+Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.

    Input:  bp["size"] = [0.36, 0.28, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.06, segments=20, axis="X")   (y extent = l)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=r - 0.03, depth=0.03, segments=20, axis="X"); K.move(c, x=sx * (w / 2 - 0.015))   (x extent = w)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01)
      - knuckle = K.box(name, (w - 0.1, l * 0.7, 0.05), bevel=0.01); K.move(knuckle, z=h / 2 - 0.025)   (top at +h/2; the drum alone is only l tall)
      - skid = K.box(name, (w - 0.16, l * 0.5, 0.03)); K.move(skid, z=-h / 2 + 0.015)   (bottom at -h/2)
      - return K.join(name, [drum, caps..., bolts, knuckle, skid])
    """
    w, l, h = bp["size"]
    r = l / 2.0
    name = bp["id"]

    # Main drum body - cylinder along X
    drum = K.cylinder("drum", radius=r, depth=w - 0.06, segments=20, axis="X")

    # Raised end caps on both ends
    caps = []
    for sx in (1, -1):
        c = K.cylinder("cap", radius=r - 0.03, depth=0.03, segments=20, axis="X")
        K.move(c, x=sx * (w / 2.0 - 0.015))
        caps.append(c)

    # Bolt ring on the +X cap face
    bolt = K.cylinder("bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2.0 - 0.01)

    # Knuckle plate across the top
    knuckle = K.box("knuckle", (w - 0.1, l * 0.7, 0.05), bevel=0.01)
    K.move(knuckle, z=h / 2.0 - 0.025)

    # Skid plate on the bottom
    skid = K.box("skid", (w - 0.16, l * 0.5, 0.03))
    K.move(skid, z=-h / 2.0 + 0.015)

    # Join everything into one object
    return K.join("knee_joint_rear_left", [drum] + caps + [bolts, knuckle, skid])
