def build_top_rail(bp: PartSpec) -> Object:
    """Picatinny rail along Y: narrow base, wide dovetail top with bevelled sides, evenly spaced cross slots.

    Input:  bp["size"] = [0.025, 0.4, 0.015] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hz = h / 2
      - profile (x, z) seen from the front: (-0.008, -hz), (0.008, -hz), (0.008, -hz + 0.006), (w / 2, 0.0), (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz), (-w / 2 + 0.002, hz), (-w / 2, hz - 0.002), (-w / 2, 0.0), (-0.008, -hz + 0.006)
        -> rail = K.profile(name, points, depth=l, axis="Y")
      - cross slots: s = K.box(name, (w * 1.2, 0.005, 0.005)); K.move(s, y=-l / 2 + 0.01, z=hz); n = int((l - 0.02) / 0.02) + 1;
        K.array(s, n, (0, (l - 0.02) / (n - 1), 0)); K.boolean(rail, s)
    """
    w, l, h = bp["size"]
    hz = h / 2

    # Build the rail body from a cross-section profile extruded along Y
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
    rail = K.profile("top_rail_body", points, depth=l, axis="Y")

    # Create a single slot box as the boolean cutter
    slot_box = K.box("top_rail_slot", (w * 1.2, 0.005, 0.005))
    K.move(slot_box, y=-l / 2 + 0.01, z=hz)

    # Array the slot along Y to cover the rail length
    n = int((l - 0.02) / 0.02) + 1
    if n > 1:
        K.array(slot_box, n, (0, (l - 0.02) / (n - 1), 0))

    # Boolean the slots out of the rail body
    K.boolean(rail, slot_box, op='DIFFERENCE')

    return K.join("top_rail", [rail])
