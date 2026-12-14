def build_drive_sprocket_left(bp: PartSpec) -> Object:
    """Rear drive sprocket turning about X: two toothed rings with a gap between them and a hub.

    Input:  bp["size"] = [0.5, 0.78, 0.78] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - for sx in (-1, 1): ring = K.cylinder(name, radius=r - 0.08, depth=0.12, segments=16, axis="X"); K.move(ring, x=sx * 0.12)
        teeth = K.ring_array(K.box(name, (0.12, 0.1, 0.1)), 13, r - 0.05, axis="X"); K.move(teeth, x=sx * 0.12); UNION teeth into ring
        (Y is the radial direction for ring_array axis "X"; the tooth tips reach radius r)
      - hub = K.cylinder(name, radius=0.12, depth=w, segments=12, axis="X"); UNION both rings into the hub
    """
    w, d, _ = bp["size"]
    r = d / 2

    # Two toothed rings at x = ±0.12
    rings = []
    for i, sx in enumerate((-1, 1)):
        ring = K.cylinder(f"ds_ring_{i}", radius=r - 0.08, depth=0.12, segments=16, axis="X")
        K.move(ring, x=sx * 0.12)

        # 13 teeth on this ring using ring_array
        teeth_box = K.box("ds_tooth_box", (0.12, 0.1, 0.1), segments=2)
        teeth = K.ring_array(teeth_box, 13, r - 0.05, axis="X")
        K.move(teeth, x=sx * 0.12)

        # Union teeth into ring
        K.boolean(ring, teeth, op='UNION')
        rings.append(ring)

    # Hub connecting both rings (spans full width)
    hub = K.cylinder("ds_hub", radius=0.12, depth=w, segments=12, axis="X")

    # Union both rings into the hub
    for ring in rings:
        K.boolean(hub, ring, op='UNION')

    return K.join("drive_sprocket_left", [hub])
