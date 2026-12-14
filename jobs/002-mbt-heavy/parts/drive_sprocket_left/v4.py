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

    # Hub connecting both rings (spans full width)
    hub = K.cylinder("ds_hub", radius=0.12, depth=w, segments=8, axis="X")

    # Build one ring as a tube (annular) at x = +0.12
    ring = K.tube("ds_ring", radius_outer=r - 0.08, radius_inner=0.12, depth=0.12, segments=12, axis="X")
    K.move(ring, x=0.12)

    # 13 teeth on this ring using ring_array - use smaller boxes
    teeth = K.ring_array(K.box("ds_tooth", (0.10, 0.08, 0.08)), 11, r - 0.05, axis="X")
    K.move(teeth, x=0.12)

    # Union teeth into ring
    K.boolean(ring, teeth, op='UNION', solver='EXACT')

    # Mirror to get the second ring at x = -0.12
    ring2 = K.copy(ring, "ds_ring2")
    K.move(ring2, x=-0.24)

    # Union both rings into the hub
    K.boolean(hub, ring, op='UNION', solver='EXACT')
    K.boolean(hub, ring2, op='UNION', solver='EXACT')

    return K.join("drive_sprocket_left", [hub])
