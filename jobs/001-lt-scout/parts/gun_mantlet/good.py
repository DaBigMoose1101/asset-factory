def build_gun_mantlet(bp: PartSpec) -> Object:
    """Compact gun mantlet block with bevelled edges and a round barrel collar on its front (-Y) face.

    Input:  bp["size"] = [0.5, 0.3, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2); K.move(body, y=0.04)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.09, depth=0.1, segments=16, axis="Y"); K.move(collar, y=-l/2 + 0.05)
      - K.boolean(body, collar, op="UNION")   (collar front face at y = -l/2)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body: bevelled box, shifted so back face is at +l/2
    body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2)
    K.move(body, y=0.04)

    # Barrel collar: cylinder on the front (-Y) face
    collar = K.cylinder(name + "_collar", radius=0.09, depth=0.1, segments=16, axis="Y")
    K.move(collar, y=-l / 2 + 0.05)

    # Union collar into body
    K.boolean(body, collar, op="UNION")

    # Shade and return
    K.shade_auto(body)
    return body
