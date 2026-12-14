def build_engine_nozzle_left(bp: PartSpec) -> Object:
    """Flared exhaust nozzle along Y: hollow cone widening toward the rear (+Y), eight ribs around the outside, an exhaust plate inside.

    Input:  bp["size"] = [1.1, 0.7, 1.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - shell = K.cone(name, radius_bottom=0.45, radius_top=w / 2 - 0.03, depth=l, segments=20, axis="Y")   (widens toward +Y)
      - hollow: cut = K.cone(name, radius_bottom=0.37, radius_top=w / 2 - 0.1, depth=l * 1.02, segments=20, axis="Y"); K.boolean(shell, cut)
      - ribs: r = K.box(name, (0.06, l * 0.9, 0.06)); ribs = K.ring_array(r, 8, w / 2 - 0.06, axis="Y"); UNION   (X is radial for axis "Y"; ribs reach radius w/2)
      - exhaust plate = K.cylinder(name, radius=0.4, depth=0.06, segments=16, axis="Y"); K.move(it, y=-l / 2 + 0.12); UNION
    """
    w, l, h = bp["size"]

    # Outer shell cone (widens toward +Y)
    shell = K.cone("engine_shell", radius_bottom=0.45, radius_top=w / 2 - 0.03, depth=l, segments=20, axis="Y")

    # Inner hollow cone (slightly deeper to ensure full cut-through)
    cut = K.cone("engine_cut", radius_bottom=0.37, radius_top=w / 2 - 0.1, depth=l * 1.02, segments=20, axis="Y")
    K.boolean(shell, cut, op='DIFFERENCE')

    # Ribs around the outside
    rib = K.box("rib", (0.06, l * 0.9, 0.06))
    ribs = K.ring_array(rib, 8, w / 2 - 0.055, axis="Y")
    K.boolean(shell, ribs, op='UNION')

    # Exhaust plate (baffle inside the nozzle)
    plate = K.cylinder("exhaust_plate", radius=0.4, depth=0.06, segments=16, axis="Y")
    K.move(plate, y=-l / 2 + 0.12)
    K.boolean(shell, plate, op='UNION')

    return shell
