def build_launcher_mount(bp: PartSpec) -> Object:
    """Launcher swivel mount: short round turntable on a small base block.

    Input:  bp["size"] = [0.2, 0.25, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.05), bevel=0.008, bevel_segments=1); K.move(base, z=-h / 2 + 0.025)
      - turntable = K.cylinder(name, radius=0.09, depth=0.075, segments=16, axis="Z"); K.move(it, z=h / 2 - 0.0375); UNION
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Base block: rectangular plate at the bottom
    base = K.box(f"{name}_base", (w, l, 0.05), bevel=0.008, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.025)

    # Turntable: cylindrical platform on top
    turntable = K.cylinder(f"{name}_turntable", radius=0.09, depth=0.075, segments=16, axis="Z")
    K.move(turntable, z=h / 2 - 0.0375)

    # Join into single object
    return K.join(name, [base, turntable])
