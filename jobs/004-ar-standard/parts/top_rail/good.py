def build_top_rail(bp: PartSpec) -> Object:
    """Picatinny rail along Y: flat base, dovetail top with bevelled sides, evenly spaced cross slots.

    Input:  bp["size"] = [0.025, 0.5, 0.015] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hz = h / 2
      - profile (x, z) seen from the front: (-0.008, -hz), (0.008, -hz), (0.008, -hz + 0.006), (w / 2, 0.0), (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz), (-w / 2 + 0.002, hz), (-w / 2, hz - 0.002), (-w / 2, 0.0), (-0.008, -hz + 0.006)
        -> rail = K.profile(name, points, depth=l, axis="Y")   (narrow base, wide dovetail top)
      - cross slots: s = K.box(name, (w * 1.2, 0.005, 0.005)); K.move(s, y=-l / 2 + 0.01, z=hz); n = int((l - 0.02) / 0.02) + 1;
        K.array(s, n, (0, (l - 0.02) / (n - 1), 0)); K.boolean(rail, s)   (0.0025 m deep notches every 0.02 m)
    """
    w, l, h = bp["size"]
    hz = h / 2

    # 1. Picatinny rail profile (x, z) extruded along Y
    points = [
        (-0.008, -hz),
        (0.008, -hz),
        (0.008, -hz + 0.006),
        (w / 2, 0.0),
        (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz),
        (-w / 2 + 0.002, hz),
        (-w / 2, hz - 0.002),
        (-w / 2, 0.0),
        (-0.008, -hz + 0.006),
    ]
    rail = K.profile("top_rail_profile", points, depth=l, axis="Y")

    # 2. Cross slot cutter — wider than the rail to ensure full-width cut
    slot_width = w * 1.2
    slot_box = K.box("top_rail_slot", (slot_width, 0.005, 0.005))
    K.move(slot_box, y=-l / 2 + 0.01, z=hz)

    # 3. Array the slots evenly along the rail length
    n = int((l - 0.02) / 0.02) + 1
    K.array(slot_box, n, (0, (l - 0.02) / (n - 1), 0))

    # 4. Boolean the slots into the rail
    K.boolean(rail, slot_box)

    return rail
