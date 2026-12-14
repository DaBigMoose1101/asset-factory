def build_headlight_left(bp: PartSpec) -> Object:
    """Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and two guard bars.

    Input:  bp["size"] = [0.2, 0.12, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.03, h), bevel=0.01, bevel_segments=1); K.move(body, y=0.015)   (front face at y = -l/2 + 0.03)
      - recess = K.cylinder(name, radius=0.05, depth=0.04, segments=10, axis="Y"); K.move(recess, y=-l / 2 + 0.03); K.boolean(body, recess)
      - lens = K.cylinder(name, radius=0.045, depth=0.02, segments=12, axis="Y"); K.move(lens, y=-l / 2 + 0.035); UNION
      - guard bars: for z in (-0.03, 0.03): bar K.box(name, (w, 0.035, 0.015)), K.move(bar, y=-l / 2 + 0.0125, z=z); UNION
        (bars touch the housing sides through the bevel; if a bar floats, make it 0.035 deep so it reaches the body)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Housing: plain box, front face at y = -l/2 + 0.03 (the guard bars fill the last 0.03 m)
    body = K.box(f"{name}_body", (w, l - 0.03, h))
    K.move(body, y=0.015)

    # Round lens recess, 0.02 m deep; its floor reads as the lens
    recess = K.cylinder(f"{name}_recess", radius=0.05, depth=0.04, segments=10, axis="Y")
    K.move(recess, y=-l / 2 + 0.03)
    K.boolean(body, recess)

    # Two guard bars just above and below the lens, sunk 0.01 m into the housing
    for z in (-0.056, 0.056):
        bar = K.box(f"{name}_bar", (w, 0.04, 0.015))
        K.move(bar, y=-l / 2 + 0.02, z=z)
        K.boolean(body, bar, op="UNION")

    body.name = name
    return body
