def build_road_wheel_left(bp: PartSpec) -> Object:
    """Paired road wheel turning about X: two discs with a gap between them, a hub through both, a dished outer face with six bolts.

    Input:  bp["size"] = [0.5, 0.66, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 360 tris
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
    name = bp["id"]

    # Inner disc and outer disc (0.18 m each, 0.08 m gap); the outer one gets a shallow dish
    inner = K.cylinder(f"{name}_inner", radius=r, depth=0.18, segments=14, axis="X")
    K.move(inner, x=-0.13)
    outer = K.cylinder(f"{name}_outer", radius=r, depth=0.18, segments=14, axis="X")
    K.move(outer, x=0.13)
    dish = K.cylinder(f"{name}_dish", radius=r - 0.09, depth=0.04, segments=14, axis="X")
    K.move(dish, x=0.22)
    K.boolean(outer, dish)

    # Full-width hub through both discs, and six bolt heads on the dish floor
    hub = K.cylinder(f"{name}_hub", radius=0.09, depth=w, segments=10, axis="X")
    bolts = K.ring_array(K.cylinder(f"{name}_bolt", radius=0.015, depth=0.02, segments=6, axis="X"), 6, 0.15, axis="X")
    K.move(bolts, x=0.21)

    # Closed shells joined into one object
    return K.join(name, [inner, outer, hub, bolts])
