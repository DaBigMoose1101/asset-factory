def build_sensor_head(bp: PartSpec) -> Object:
    """Sensor head on the cage roof: bevelled box with two round lens recesses on its front (-Y) face and a mounting foot.

    Input:  bp["size"] = [0.3, 0.2, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.02, h - 0.04), bevel=0.015, bevel_segments=1); K.move(body, y=0.01, z=0.02)
      - lens recesses: for x in (-0.07, 0.07): cut = K.cylinder(name, radius=0.035, depth=0.04, segments=12, axis="Y"); K.move(cut, x=x, y=-l / 2 + 0.02, z=0.02); K.boolean(body, cut)
      - bezels: for x in (-0.07, 0.07): K.tube(name, radius_outer=0.045, radius_inner=0.035, depth=0.02, segments=12, axis="Y") moved to (x, -l / 2 + 0.01, 0.02); UNION   (front at -l/2)
      - foot = K.box(name, (0.1, 0.1, 0.04)); K.move(foot, z=-h / 2 + 0.02); UNION   (bottom at -h/2)
    """
    w, l, h = bp["size"]
    name = "sensor_head"

    # Main body - box with slight bevel, slightly inset from full size
    body = K.box(name, (w, l - 0.02, h - 0.04), bevel=0.008, bevel_segments=1)
    K.move(body, y=0.01, z=0.02)

    # Lens recesses: cut two cylinders into the front (-Y) face
    for x in (-0.07, 0.07):
        cut = K.cylinder(name, radius=0.035, depth=0.04, segments=8, axis="Y")
        K.move(cut, x=x, y=-l / 2 + 0.02, z=0.02)
        K.boolean(body, cut)

    # Bezels: create ring by adding solid disc then cutting inner part
    for x in (-0.07, 0.07):
        # Add solid disc
        bezel_base = K.cylinder(name, radius=0.045, depth=0.02, segments=8, axis="Y")
        K.move(bezel_base, x=x, y=-l / 2 + 0.01, z=0.02)
        K.boolean(body, bezel_base, op='UNION')
        # Cut inner part to form ring
        inner_cut = K.cylinder(name, radius=0.034, depth=0.03, segments=8, axis="Y")
        K.move(inner_cut, x=x, y=-l / 2 + 0.01, z=0.02)
        K.boolean(body, inner_cut)

    # Mounting foot: box at the bottom
    foot = K.box(name, (0.1, 0.1, 0.04))
    K.move(foot, z=-h / 2 + 0.015)
    K.boolean(body, foot, op='UNION')

    return body
