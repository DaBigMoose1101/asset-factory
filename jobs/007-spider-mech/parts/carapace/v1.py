def build_carapace(bp: PartSpec) -> Object:
    """Upper armour shell over the cockpit: side profile low and rounded at the front (-Y), flat on top through the middle, sloping down to the rear; heavily bevelled edges, a raised centre spine on top, bolted armour plates on both sides.

    Input:  bp["size"] = [1.3, 1.9, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl, hh = l / 2, h / 2
      - shell = K.profile(name, points=[(-hl, -hh), (-hl, -0.05), (-hl + 0.25, 0.18), (-0.3, hh - 0.03), (0.5, hh - 0.03), (hl, 0.1), (hl, -hh)], depth=w - 0.08, axis="X")   (points are (y, z); the spine adds the last 0.03 on top, the side plates the last 0.04 each side)
      - K.bevel_edges(shell, 0.06, segments=3)   (do this first, before joining anything; no booleans in this part)
      - spine = K.box(name, (0.14, 0.9, 0.05), bevel=0.01); K.move(spine, y=0.1, z=hh - 0.025)   (top at +h/2)
      - side plates: for sx in (1, -1): p = K.box(name, (0.04, 1.1, 0.3), bevel=0.008); K.move(p, x=sx * (w / 2 - 0.02), y=0.05, z=-0.02)
      - bolts: for sx in (1, -1), for y in (-0.4, -0.1, 0.2, 0.5): b = K.cylinder(name, radius=0.018, depth=0.03, segments=8, axis="X"); K.move(b, x=sx * (w / 2 - 0.015), y=y, z=0.08)
      - return K.join(name, [shell, spine, plates..., bolts...])
    """
    w, l, h = bp["size"]
    hl, hh = l / 2, h / 2
    name = bp.get("name", "carapace")

    # Main shell: side profile extruded along X
    shell = K.profile(name, points=[
        (-hl, -hh),
        (-hl, -0.05),
        (-hl + 0.25, 0.18),
        (-0.3, hh - 0.03),
        (0.5, hh - 0.03),
        (hl, 0.1),
        (hl, -hh),
    ], depth=w - 0.08, axis="X")

    # Heavy bevel on shell edges (before joining)
    K.bevel_edges(shell, 0.06, segments=3)

    # Raised centre spine on top
    spine = K.box(name, (0.14, 0.9, 0.05), bevel=0.01)
    K.move(spine, y=0.1, z=hh - 0.025)

    # Side armour plates on both sides
    plates = []
    for sx in (1, -1):
        p = K.box(name, (0.04, 1.1, 0.3), bevel=0.008)
        K.move(p, x=sx * (w / 2 - 0.02), y=0.05, z=-0.02)
        plates.append(p)

    # Bolts on both sides
    bolts = []
    for sx in (1, -1):
        for y_pos in (-0.4, -0.1, 0.2, 0.5):
            b = K.cylinder(name, radius=0.018, depth=0.03, segments=8, axis="X")
            K.move(b, x=sx * (w / 2 - 0.015), y=y_pos, z=0.08)
            bolts.append(b)

    # Join all parts into one object
    all_objs = [shell, spine] + plates + bolts
    return K.join(name, all_objs)
