def build_turret(bp: PartSpec) -> Object:
    """Small flat faceted turret: plan outline with a pointed wedge front and a narrower rear bustle, sides leaning in.

    Input:  bp["size"] = [1.7, 2.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y), front is -Y:
        (-0.5*hx, -hy), (0.5*hx, -hy), (hx, -hy + 0.6), (hx, hy - 0.4), (0.8*hx, hy - 0.4), (0.8*hx, hy),
        (-0.8*hx, hy), (-0.8*hx, hy - 0.4), (-hx, hy - 0.4), (-hx, -hy + 0.6)
        -> K.profile(name, points, depth=h, axis="Z")
      - K.taper(ob, axis="Z", factor=0.75)   (roof 0.75 of the base: faceted sloped sides)
      - K.bevel_edges(ob, 0.015, segments=1)
      - K.fit(ob, bp["size"]) at the end only if the bbox drifted outside 5 %
    """
    w, l, h = bp["size"]
    hx, hy = w / 2, l / 2

    # Plan outline points (x, y) in metres
    points = [
        (-0.5 * hx, -hy),
        (0.5 * hx, -hy),
        (hx, -hy + 0.6),
        (hx, hy - 0.4),
        (0.8 * hx, hy - 0.4),
        (0.8 * hx, hy),
        (-0.8 * hx, hy),
        (-0.8 * hx, hy - 0.4),
        (-hx, hy - 0.4),
        (-hx, -hy + 0.6),
    ]

    # Extrude the 2D profile along Z to get the base shape
    base = K.profile("turret_base", points, depth=h, axis="Z")

    # Taper the sides inward on Z (roof is 0.75 of the base width)
    K.taper(base, axis="Z", factor=0.75)

    # Bevel sharp edges for a faceted military look
    K.bevel_edges(base, 0.015, segments=1)

    # Fit to final size if bbox drifted outside 5%
    actual = K.dims(base)
    for i, (a, s) in enumerate(zip(actual, bp["size"])):
        if abs(a - s) / s > 0.05:
            K.fit(base, bp["size"])
            break

    return base
