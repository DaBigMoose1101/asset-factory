def build_upper_arm_left(bp: PartSpec) -> Object:
    """Upper arm strut hanging down: box strut with a bolted armour plate on its outer (+X) face.

    Input:  bp["size"] = [0.18, 0.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - strut = K.box(name, (0.12, 0.14, h), bevel=0.01, bevel_segments=1)
      - outer plate = K.box(name, (0.03, l, h * 0.65), bevel=0.008, bevel_segments=1); K.move(it, x=w / 2 - 0.025); UNION
      - plate bolts: for (y, z) in ((-0.06, 0.12), (0.06, 0.12), (-0.06, -0.12), (0.06, -0.12)): K.cylinder(name, radius=0.012, depth=0.015, segments=6, axis="X")
        moved to (w / 2 - 0.0075, y, z); UNION   (heads end at x = +w/2)
      - inner cable conduit = K.cylinder(name, radius=0.02, depth=h * 0.7, segments=8, axis="Z"); K.move(it, x=-w / 2 + 0.02); UNION
    """
    w, l, h = bp["size"]
    name = "upper_arm_left"

    # --- Main structural strut (box, built upright along Z) ---
    strut = K.box(f"{name}_strut", (0.12, 0.14, h), bevel=0.01, bevel_segments=1)

    # --- Outer armour plate on the +X face ---
    plate = K.box(f"{name}_plate", (0.03, l, h * 0.65), bevel=0.008, bevel_segments=1)
    K.move(plate, x=w / 2 - 0.025)
    K.boolean(strut, plate, op='UNION')

    # --- Plate bolts on the outer face ---
    bolt_positions = [(-0.06, 0.12), (0.06, 0.12), (-0.06, -0.12), (0.06, -0.12)]
    for by, bz in bolt_positions:
        bolt = K.cylinder(f"{name}_bolt", radius=0.012, depth=0.015, segments=6, axis="X")
        K.move(bolt, x=w / 2 - 0.0075, y=by, z=bz)
        K.boolean(strut, bolt, op='UNION')

    # --- Inner cable conduit on the -X face ---
    conduit = K.cylinder(f"{name}_conduit", radius=0.02, depth=h * 0.7, segments=8, axis="Z")
    K.move(conduit, x=-w / 2 + 0.02)
    K.boolean(strut, conduit, op='UNION')

    return K.join(name, [strut])
