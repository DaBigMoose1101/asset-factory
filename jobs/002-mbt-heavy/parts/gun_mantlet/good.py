def build_gun_mantlet(bp: PartSpec) -> Object:
    """Gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.

    Input:  bp["size"] = [0.8, 0.5, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 350 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.1, h), bevel=0.04, bevel_segments=2); K.move(body, y=0.05)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.2, depth=0.12, segments=16, axis="Y"); K.move(collar, y=-l / 2 + 0.06); UNION   (front at -l/2)
      - coax port: port = K.cylinder(name, radius=0.03, depth=0.14, segments=8, axis="Y"); K.move(port, x=0.28, z=-0.1, y=-l / 2 + 0.1); K.boolean(body, port)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main body box with bevelled edges
    body = K.box(f"{name}_body", (w, l - 0.1, h), bevel=0.04, bevel_segments=2)
    K.move(body, y=0.05)

    # Barrel collar cylinder — UNION into body
    collar = K.cylinder(f"{name}_collar", radius=0.2, depth=0.12, segments=16, axis="Y")
    K.move(collar, y=-l / 2 + 0.06)
    body = K.boolean(body, collar, op='UNION')

    # Coaxial gun port — DIFFERENCE cut into body
    port = K.cylinder(f"{name}_port", radius=0.03, depth=0.14, segments=8, axis="Y")
    K.move(port, x=0.28, z=-0.1, y=-l / 2 + 0.1)
    body = K.boolean(body, port, op='DIFFERENCE')

    return K.join(name, [body])
