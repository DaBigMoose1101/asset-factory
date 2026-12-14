def build_front_sight(bp: PartSpec) -> Object:
    """Folding front iron sight: rail clamp base, two protective ears and a thin centre post.

    Input:  bp["size"] = [0.022, 0.025, 0.035] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.006)
      - ears: for sx in (-1, 1): K.box(name, (0.004, 0.012, h - 0.012)) moved to (sx * (w / 2 - 0.002), 0, 0.006); UNION   (tops at +h/2)
      - post = K.box(name, (0.002, 0.004, h - 0.016)); K.move(post, z=0.004); UNION
    """
    w, l, h = bp["size"]
    name = "front_sight"

    # Rail clamp base - sits at the bottom
    base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)

    # Two protective ears on left and right sides
    ear_h = h - 0.012
    ear_x = w / 2 - 0.002
    for sx in (-1, 1):
        ear = K.box(f"{name}_ear_{sx}", (0.004, 0.012, ear_h))
        K.move(ear, x=sx * ear_x, z=0.006)
        K.boolean(base, ear, op='UNION')

    # Thin center post
    post = K.box(f"{name}_post", (0.002, 0.004, h - 0.016))
    K.move(post, z=0.004)
    K.boolean(base, post, op='UNION')

    return K.join(name, [base])
