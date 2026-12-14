def build_seat(bp: PartSpec) -> Object:
    """Pilot seat: seat pan, tall backrest against the frame, headrest, two side bolsters.

    Input:  bp["size"] = [0.5, 0.5, 0.8] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pan = K.box(name, (0.44, l, 0.1), bevel=0.02, bevel_segments=1); K.move(pan, z=-h / 2 + 0.05)   (bottom at -h/2)
      - backrest = K.box(name, (0.44, 0.08, 0.5), bevel=0.02, bevel_segments=1); K.move(it, y=l / 2 - 0.04, z=-h / 2 + 0.1 + 0.25); UNION
      - headrest = K.box(name, (0.24, 0.08, 0.14), bevel=0.02, bevel_segments=1); K.move(it, y=l / 2 - 0.04, z=h / 2 - 0.07); UNION   (top at +h/2)
      - headrest stem = K.box(name, (0.06, 0.04, 0.12)); K.move(it, y=l / 2 - 0.04, z=h / 2 - 0.17); UNION
      - side bolsters: for sx in (-1, 1): K.box(name, (0.03, l * 0.7, 0.12)) moved to (sx * (w / 2 - 0.015), -l * 0.1, -h / 2 + 0.16); UNION
    """
    w, l, h = bp["size"]
    n = "seat"

    # Seat pan - horizontal base
    pan = K.box(n, (0.44, l, 0.1), bevel=0.02, bevel_segments=1)
    K.move(pan, z=-h / 2 + 0.05)

    # Tall backrest against the frame
    backrest = K.box(n, (0.44, 0.08, 0.5), bevel=0.02, bevel_segments=1)
    K.move(backrest, y=l / 2 - 0.04, z=-h / 2 + 0.1 + 0.25)

    # Headrest at top
    headrest = K.box(n, (0.24, 0.08, 0.14), bevel=0.02, bevel_segments=1)
    K.move(headrest, y=l / 2 - 0.04, z=h / 2 - 0.07)

    # Headrest stem connecting headrest to backrest
    stem = K.box(n, (0.06, 0.04, 0.12))
    K.move(stem, y=l / 2 - 0.04, z=h / 2 - 0.17)

    # Side bolsters (left and right)
    bolsters = []
    for sx in (-1, 1):
        b = K.box(n, (0.03, l * 0.7, 0.12))
        K.move(b, sx * (w / 2 - 0.015), -l * 0.1, -h / 2 + 0.16)
        bolsters.append(b)

    # Union everything together
    result = K.join(n, [pan])
    for ob in [backrest, headrest, stem] + bolsters:
        result = K.boolean(result, ob, op='UNION')

    return result
