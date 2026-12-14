def build_turret(bp: PartSpec) -> Object:
    """Small flat faceted turret, wider at the base than the roof, pointed wedge front, narrower rear bustle.

    Input:  bp["size"] = [1.7, 2.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y), front is -Y:
        (-0.5*hx, -hy), (0.5*hx, -hy), (hx, -hy + 0.6), (hx, hy - 0.4), (0.8*hx, hy - 0.4), (0.8*hx, hy),
        (-0.8*hx, hy), (-0.8*hx, hy - 0.4), (-hx, hy - 0.4), (-hx, -hy + 0.6)
        -> K.profile(name, points, depth=h, axis="Z")
      - K.taper(ob, axis="Z", factor=0.75)   (roof 0.75 of the base: faceted sloped sides; the base keeps the full size)
      - K.bevel_edges(ob, 0.015, segments=1)
      - do not call K.fit
    """
    w, l, h = bp["size"]
    hx, hy = w / 2, l / 2
    name = "turret"

    # Plan outline in (x, y), extruded along Z
    points = [
        (-0.5 * hx, -hy),       # front-left center
        (0.5 * hx, -hy),        # front-right center
        (hx, -hy + 0.6),        # right side front
        (hx, hy - 0.4),         # right side rear
        (0.8 * hx, hy - 0.4),   # rear right (narrowing)
        (0.8 * hx, hy),         # rear right corner
        (-0.8 * hx, hy),        # rear left corner
        (-0.8 * hx, hy - 0.4),  # rear left (narrowing)
        (-hx, hy - 0.4),        # left side rear
        (-hx, -hy + 0.6),       # left side front
    ]

    # Extrude the plan outline vertically
    ob = K.profile(name, points, depth=h, axis="Z")

    # Taper the roof to 75% of the base width (faceted sloped sides)
    K.taper(ob, axis="Z", factor=0.75)

    # Bevel sharp edges for a military look
    K.bevel_edges(ob, 0.015, segments=1)

    return K.join(name, [ob])
