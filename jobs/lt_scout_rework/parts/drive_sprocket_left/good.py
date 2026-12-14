def build_drive_sprocket_left(bp: PartSpec) -> Object:
    """Front drive sprocket turning about X: disc with twelve teeth around the rim and a hub.

    Input:  bp["size"] = [0.36, 0.74, 0.74] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r - 0.07, depth=0.24, segments=16, axis="X")
      - teeth: tooth = K.box(name, (0.18, 0.09, 0.10))   (Y is the radial direction for ring_array axis "X")
        teeth = K.ring_array(tooth, 12, r - 0.045, axis="X"); K.boolean(disc, teeth, op="UNION")
      - hub = K.cylinder(name, radius=0.1, depth=w, segments=12, axis="X"); UNION
      - hub cap bolts: b = K.cylinder(name, radius=0.015, depth=0.02, segments=6, axis="X");
        b = K.ring_array(b, 5, 0.06, axis="X"); K.move(b, x=w / 2 - 0.01); UNION   (bolt heads end exactly at x = +w/2)
    """
    w, d, _ = bp["size"]
    r = d / 2

    # Main sprocket disc (cylinder along X)
    disc = K.cylinder("disc", radius=r - 0.07, depth=0.24, segments=16, axis="X")

    # Twelve teeth around the rim
    tooth = K.box("tooth", (0.18, 0.09, 0.10))
    teeth = K.ring_array(tooth, 12, r - 0.045, axis="X")
    K.boolean(disc, teeth, op="UNION", solver="MANIFOLD")

    # Central hub extending full width
    hub = K.cylinder("hub", radius=0.1, depth=w, segments=12, axis="X")
    K.boolean(disc, hub, op="UNION", solver="MANIFOLD")

    # Hub cap bolts on the +X face
    bolt = K.cylinder("bolt", radius=0.015, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 5, 0.06, axis="X")
    K.move(bolts, x=w / 2 - 0.01)
    K.boolean(disc, bolts, op="UNION", solver="MANIFOLD")

    return K.join("drive_sprocket_left", [disc])
