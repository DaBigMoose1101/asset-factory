def build_receiver(bp: PartSpec) -> Object:
    """Cannon receiver / breech housing: long bevelled box, a stepped-down narrower nose at the front (-Y) where the barrel enters, trunnion bosses through both sides, a raised breech cover with a hinge bar on top, a recoil buffer block under the rear.

    Input:  bp["size"] = [0.5, 1.2, 0.54] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.08, l - 0.25, h - 0.12), bevel=0.02); K.move(body, y=0.125, z=-0.02)
      - nose = K.box(name, (w - 0.16, 0.25, h - 0.24), bevel=0.015); K.move(nose, y=-l / 2 + 0.125)   (front at -l/2)
      - trunnion = K.cylinder(name, radius=0.09, depth=w, segments=16, axis="X"); K.move(trunnion, y=-0.2)   (full width; the gun pivot)
      - cover = K.box(name, (w - 0.16, 0.6, 0.08), bevel=0.01); K.move(cover, y=0.2, z=h / 2 - 0.04)   (top at +h/2)
      - hinge = K.cylinder(name, radius=0.025, depth=w - 0.14, segments=10, axis="X"); K.move(hinge, y=0.52, z=h / 2 - 0.05)
      - buffer = K.box(name, (w - 0.2, 0.4, 0.08)); K.move(buffer, y=l / 2 - 0.3, z=-h / 2 + 0.04)   (bottom at -h/2)
      - return K.join(name, [body, nose, trunnion, cover, hinge, buffer])
    """
    w, l, h = bp["size"]
    name = "receiver"

    # Main body: long bevelled box, shifted to leave room for nose and buffer
    body = K.box(f"{name}_body", (w - 0.08, l - 0.25, h - 0.12), bevel=0.02)
    K.move(body, y=0.125, z=-0.02)

    # Nose: stepped-down narrower box at front (-Y) where barrel enters
    nose = K.box(f"{name}_nose", (w - 0.16, 0.25, h - 0.24), bevel=0.015)
    K.move(nose, y=-l / 2 + 0.125)

    # Trunnion boss: cylinder through both sides for gun pivot
    trunnion = K.cylinder(f"{name}_trunnion", radius=0.09, depth=w, segments=16, axis="X")
    K.move(trunnion, y=-0.2)

    # Breech cover: raised box on top of body
    cover = K.box(f"{name}_cover", (w - 0.16, 0.6, 0.08), bevel=0.01)
    K.move(cover, y=0.2, z=h / 2 - 0.04)

    # Hinge bar: thin cylinder on top of cover
    hinge = K.cylinder(f"{name}_hinge", radius=0.025, depth=w - 0.14, segments=10, axis="X")
    K.move(hinge, y=0.52, z=h / 2 - 0.05)

    # Recoil buffer block under the rear
    buffer = K.box(f"{name}_buffer", (w - 0.2, 0.4, 0.08))
    K.move(buffer, y=l / 2 - 0.3, z=-h / 2 + 0.04)

    return K.join(name, [body, nose, trunnion, cover, hinge, buffer])
