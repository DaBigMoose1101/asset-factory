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
    name = bp["id"]

    pieces = []
    for sx in (-1, 1):
        # Toothed ring: disc plus 12 teeth whose tips reach radius r (Y is radial for axis "X")
        ring = K.cylinder(f"{name}_ring", radius=r - 0.08, depth=0.12, segments=16, axis="X")
        teeth = K.ring_array(K.box(f"{name}_tooth", (0.12, 0.1, 0.1)), 12, r - 0.05, axis="X")
        K.move(ring, x=sx * 0.12)
        K.move(teeth, x=sx * 0.12)
        pieces += [ring, teeth]

    hub = K.cylinder(f"{name}_hub", radius=0.12, depth=w, segments=12, axis="X")
    return K.join(name, pieces + [hub])
