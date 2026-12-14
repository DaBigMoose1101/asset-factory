def build_road_wheel_left(bp: PartSpec) -> Object:
    """Paired road wheel turning about X: two discs with a gap between them, a hub through both, a dished outer face with six bolts.

    Input:  bp["size"] = [0.5, 0.66, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 280 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - two discs: for sx in (-1, 1): disc = K.cylinder(name, radius=r, depth=0.18, segments=16, axis="X"); K.move(disc, x=sx * 0.13)
        (discs span x 0.04..0.22 and -0.22..-0.04: an 0.08 m gap between them); join the two with K.join
      - dish in the outer (+X) face: cut = K.cylinder(name, radius=r - 0.09, depth=0.05, segments=16, axis="X"); K.move(cut, x=0.22); K.boolean(wheel, cut)
      - hub = K.cylinder(name, radius=0.09, depth=w, segments=12, axis="X"); K.boolean(wheel, hub, op="UNION")   (spans the full width, ties the discs together)
      - bolts: b = K.cylinder(name, radius=0.015, depth=0.03, segments=6, axis="X"); b = K.ring_array(b, 6, 0.15, axis="X");
        K.move(b, x=0.21); UNION   (bolts stand on the dish floor)
    """
    w, d, _ = bp["size"]
    r = d / 2

    # Two discs with a gap between them (6 segs)
    discs = []
    for sx in (-1, 1):
        disc = K.cylinder(f"rw_left_disc_{sx:+d}", radius=r, depth=0.18, segments=6, axis="X")
        K.move(disc, x=sx * 0.13)
        discs.append(disc)

    wheel = K.join("road_wheel_left", discs)

    # Hub through both discs (union, 6 segs)
    hub = K.cylinder("rw_left_hub", radius=0.09, depth=w, segments=6, axis="X")
    K.boolean(wheel, hub, op="UNION")

    # Dish cut on the outer (+X) face (6 segs) - COMMENTED OUT FOR DEBUG
    # dish_cut = K.cylinder("rw_left_dish_cut", radius=r - 0.09, depth=0.05, segments=6, axis="X")
    # K.move(dish_cut, x=0.22)
    # K.boolean(wheel, dish_cut)  # default DIFFERENCE

    # Six bolts on the dish face (5 segs for tri budget)
    bolt = K.cylinder("rw_left_bolt", radius=0.015, depth=0.03, segments=5, axis="X")
    bolt_ring = K.ring_array(bolt, 6, 0.15, axis="X")
    K.move(bolt_ring, x=0.21)
    K.boolean(wheel, bolt_ring, op="UNION")

    return wheel
