def build_road_wheel_left(bp: PartSpec) -> Object:
    """Road wheel turning about X: disc with a dished outer face, a hub through it and six bolts in the dish.

    Input:  bp["size"] = [0.36, 0.56, 0.56] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.30, segments=16, axis="X")
      - dish in the outer (+X) face: cut = K.cylinder(name, radius=r - 0.08, depth=0.06, segments=16, axis="X");
        K.move(cut, x=0.15); K.boolean(disc, cut)   (0.03 m deep)
      - hub = K.cylinder(name, radius=0.08, depth=w, segments=12, axis="X"); UNION   (sticks out 0.03 m on each side)
      - bolts: b = K.cylinder(name, radius=0.015, depth=0.03, segments=6, axis="X");
        b = K.ring_array(b, 6, 0.13, axis="X"); K.move(b, x=0.13); UNION   (bolts stand on the dish floor)
    """
    w, d, _ = bp["size"]
    r = d / 2
    name = bp["id"]

    # --- Main disc (cylinder along X) ---
    disc = K.cylinder(f"{name}_disc", radius=r, depth=0.30, segments=16, axis="X")

    # --- Dish cutout on the +X face (0.03 m deep) ---
    dish_cut = K.cylinder(f"{name}_dish_cut", radius=r - 0.08, depth=0.06, segments=16, axis="X")
    K.move(dish_cut, x=0.15)
    K.boolean(disc, dish_cut)

    # --- Hub through the centre (extends 0.03 m past each disc face) ---
    hub = K.cylinder(f"{name}_hub", radius=0.08, depth=w, segments=12, axis="X")
    K.boolean(disc, hub, op="UNION")

    # --- Six bolts in the dish (ring array, then shifted onto the dish floor) ---
    bolt = K.cylinder(f"{name}_bolt", radius=0.015, depth=0.03, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, 0.13, axis="X")
    K.move(bolts, x=0.13)
    K.boolean(disc, bolts, op="UNION")

    return disc
