def build_gun_mantlet(bp: PartSpec) -> Object:
    """Compact gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.

    Input:  bp["size"] = [0.5, 0.3, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2); K.move(body, y=0.04)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.09, depth=0.1, segments=16, axis="Y"); K.move(collar, y=-l / 2 + 0.05); UNION
      - coax port: port = K.cylinder(name, radius=0.025, depth=0.12, segments=8, axis="Y");
        K.move(port, x=0.16, z=-0.06, y=-l / 2 + 0.08); K.boolean(body, port)   (hole in the body front face)
    """
    w, l, h = bp["size"]

    # --- Main body block with bevelled edges ---
    body = K.box("gun_mantlet_body", (w, l - 0.08, h), bevel=0.03, bevel_segments=2)
    K.move(body, y=0.04)

    # --- Barrel collar: cylinder protruding from the front face ---
    collar = K.cylinder("gun_mantlet_collar", radius=0.09, depth=0.1, segments=16, axis="Y")
    K.move(collar, y=-l / 2 + 0.05)
    K.boolean(body, collar, op='UNION')

    # --- Coaxial gun port: hole through the front face ---
    port = K.cylinder("gun_mantlet_port", radius=0.025, depth=0.12, segments=8, axis="Y")
    K.move(port, x=0.16, z=-0.06, y=-l / 2 + 0.08)
    K.boolean(body, port, op='DIFFERENCE')

    return K.join("gun_mantlet", [body])
