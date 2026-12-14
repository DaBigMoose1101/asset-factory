def build_launcher_pod(bp: PartSpec) -> Object:
    """Missile pod on the right shoulder: bevelled box with a 2x3 grid of round tube openings on its front (-Y) face, a side rail on its outer (-X) face and two exhaust ports on its rear (+Y) face.

    Input:  bp["size"] = [0.36, 0.7, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; cx = 0.015 (centre of the box body in x)
      - body = K.box(name, (w - 0.03, l, h), bevel=0.02, bevel_segments=1); K.move(body, x=cx)   (rail side is -X)
      - tube openings on the front (-Y) face: for x in (cx - 0.1, cx, cx + 0.1) and z in (-0.065, 0.065):
        cut = K.cylinder(name, radius=0.045, depth=0.2, segments=12, axis="Y"); K.move(cut, x=x, y=-l / 2, z=z); K.boolean(body, cut)   (0.1 m deep)
      - side rail on the outer (-X) face: K.box(name, (0.03, l * 0.8, 0.05)) moved to (-w / 2 + 0.015, 0, 0); UNION
      - rear exhaust ports: for x in (cx - 0.08, cx + 0.08): K.cylinder(name, radius=0.04, depth=0.06, segments=12, axis="Y") at (x, l / 2, 0); DIFFERENCE
    """
    w, l, h = bp["size"]
    cx = 0.015

    # Main body: bevelled box, offset in x to leave room for side rail
    body = K.box("launcher_pod_body", (w - 0.03, l, h), bevel=0.02, bevel_segments=1)
    K.move(body, x=cx)

    # Tube openings on the front (-Y) face: 3x2 grid
    tube_xs = [cx - 0.1, cx, cx + 0.1]
    tube_zs = [-0.065, 0.065]
    for tx in tube_xs:
        for tz in tube_zs:
            cut = K.cylinder("tube_cut", radius=0.045, depth=0.2, segments=12, axis="Y")
            K.move(cut, x=tx, y=-l / 2, z=tz)
            K.boolean(body, cut)

    # Side rail on the outer (-X) face: UNION
    rail = K.box("side_rail", (0.03, l * 0.8, 0.05))
    K.move(rail, x=-w / 2 + 0.015, y=0, z=0)
    K.boolean(body, rail, op='UNION')

    # Rear exhaust ports on the +Y face: DIFFERENCE
    exhaust_xs = [cx - 0.08, cx + 0.08]
    for ex in exhaust_xs:
        exhaust = K.cylinder("exhaust_cut", radius=0.04, depth=0.06, segments=12, axis="Y")
        K.move(exhaust, x=ex, y=l / 2, z=0)
        K.boolean(body, exhaust)

    # Join everything into one object and shade
    result = K.join("launcher_pod", [body])
    K.shade_auto(result)
    return result
