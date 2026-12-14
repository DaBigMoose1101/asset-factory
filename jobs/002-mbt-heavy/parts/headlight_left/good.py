def build_headlight_left(bp: PartSpec) -> Object:
    """Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and guard bars above and below the lens.

    Input:  bp["size"] = [0.25, 0.14, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 220 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.03, h)); K.move(body, y=0.015)   (front face at y = -l/2 + 0.03)
      - lens recess: cut = K.cylinder(name, radius=0.055, depth=0.04, segments=12, axis="Y"); K.move(cut, y=-l / 2 + 0.03); K.boolean(body, cut)
      - guard bars: for z in (-0.065, 0.065): bar = K.box(name, (w, 0.04, 0.015)); K.move(bar, y=-l / 2 + 0.02, z=z); UNION
        (bars sit just above and below the lens and sink 0.01 m into the housing)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main housing body
    body = K.box(f"{name}_body", (w, l - 0.03, h))
    K.move(body, y=0.015)

    # Lens recess: cylinder cut into the front face
    cut = K.cylinder(f"{name}_cut", radius=0.055, depth=0.04, segments=12, axis="Y")
    K.move(cut, y=-l / 2 + 0.03)
    K.boolean(body, cut)

    # Guard bars above and below the lens
    for z in (-0.065, 0.065):
        bar = K.box(f"{name}_bar_{z:+.3f}", (w, 0.04, 0.015))
        K.move(bar, y=-l / 2 + 0.02, z=z)
        K.boolean(body, bar, op='UNION')

    return body
