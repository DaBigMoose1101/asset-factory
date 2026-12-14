def build_pelvis_block(bp: PartSpec) -> Object:
    """Central hip block: bevelled box narrower at the bottom, a bolted armour plate on its front (-Y) face, round axle bosses on both side faces.

    Input:  bp["size"] = [0.7, 0.4, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2 - 0.03, h / 2   (body half width; the bosses reach the full width)
      - front outline (x, z): (-0.75*hx, -hz), (0.75*hx, -hz), (hx, -hz + 0.1), (hx, hz), (-hx, hz), (-hx, -hz + 0.1)
        -> body = K.profile(name, points, depth=l - 0.04, axis="Y"); K.move(body, y=0.02)   (narrower at the bottom)
      - front plate = K.box(name, (w * 0.55, 0.04, h * 0.75), bevel=0.01, bevel_segments=1); K.move(it, y=-l / 2 + 0.03); UNION
      - plate bolts: for (x, z) in ((-0.13, -0.07), (0.13, -0.07), (-0.13, 0.07), (0.13, 0.07)):
        K.cylinder(name, radius=0.015, depth=0.02, segments=6, axis="Y") moved to (x, -l / 2 + 0.01, z); UNION   (front at -l/2)
      - axle bosses: for sx in (-1, 1): K.cylinder(name, radius=0.1, depth=0.05, segments=12, axis="X") moved to x = sx * (w / 2 - 0.025); UNION
      - K.bevel_edges(body, 0.01, segments=1) last, only if the tri budget allows
    """
    w, l, h = bp["size"]
    hx = w / 2 - 0.03
    hz = h / 2

    # Body profile — narrower at the bottom, wider at the top
    points = [
        (-0.75 * hx, -hz),
        (0.75 * hx, -hz),
        (hx, -hz + 0.1),
        (hx, hz),
        (-hx, hz),
        (-hx, -hz + 0.1),
    ]
    body = K.profile("pelvis_block_body", points, depth=l - 0.04, axis="Y")
    K.move(body, y=0.02)

    # Front armour plate
    plate = K.box("pelvis_block_plate",
                  (w * 0.55, 0.04, h * 0.75),
                  bevel=0.01, bevel_segments=1)
    K.move(plate, y=-l / 2 + 0.03)

    # Plate bolts (hexagonal heads)
    bolts = []
    for bx, bz in [(-0.13, -0.07), (0.13, -0.07),
                   (-0.13, 0.07), (0.13, 0.07)]:
        bolt = K.cylinder("pelvis_block_bolt",
                          radius=0.015, depth=0.02,
                          segments=6, axis="Y")
        K.move(bolt, x=bx, y=-l / 2 + 0.01, z=bz)
        bolts.append(bolt)

    # Axle bosses on both side faces
    bosses = []
    for sx in (-1, 1):
        boss = K.cylinder("pelvis_block_boss",
                          radius=0.1, depth=0.05,
                          segments=12, axis="X")
        K.move(boss, x=sx * (w / 2 - 0.025))
        bosses.append(boss)

    # Merge everything into one object via boolean UNIONs
    result = K.join("pelvis_block", [body])
    result = K.boolean(result, plate, op="UNION")
    for bolt in bolts:
        result = K.boolean(result, bolt, op="UNION")
    for boss in bosses:
        result = K.boolean(result, boss, op="UNION")

    # Bevel sharp edges — budget check
    if result.data.polygons.__len__() < 350:
        K.bevel_edges(result, 0.01, segments=1)

    return result
