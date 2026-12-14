def build_carapace(bp: PartSpec) -> Object:
    """Upper armour shell over the crew cockpit (long enough for a seated human), one smooth curved form: a beetle-like carapace, low and narrow at the front (-Y), full and rounded through the middle, falling away to the rear, with a flat-ish belly; two raised armour bands wrap across it, a centre spine and a rounded hatch on top.

    Input:  bp["size"] = [1.3, 2.28, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl, hh = l / 2, h / 2
      - def sec(width: float, height: float) -> list: return K.outline_superellipse(width, height, n=2.6, segments=32, cy=-hh + height / 2, n_bottom=6)   (bottom of every section on z = -h/2)
      - shell = K.loft(name, [(-hl, sec(0.7, 0.25)), (-hl + 0.24, sec(1.0, 0.42)), (-hl + 0.66, sec(1.2, 0.55)), (0.0, sec(w - 0.04, h - 0.03)), (0.54, sec(w - 0.06, h - 0.04)), (hl - 0.18, sec(1.1, 0.42)), (hl, sec(0.9, 0.3))], axis="Y", smooth=3)
      - bands: for (y, bw, bh) in ((-hl + 0.66, 1.2, 0.55), (0.54, w - 0.06, h - 0.04)): o = K.outline_superellipse(bw + 0.03, bh + 0.03, n=2.6, segments=32, cy=-hh + (bh + 0.03) / 2, n_bottom=6); band = K.loft(name, [(y - 0.03, o), (y + 0.03, o)], axis="Y", smooth=1)
      - spine = K.box(name, (0.14, 1.08, 0.05), bevel=0.01); K.move(spine, y=0.12, z=hh - 0.025)   (top at +h/2)
      - hatch = K.profile(name, K.outline_rounded_rect(0.4, 0.35, 0.06), 0.04, axis="Z"); K.move(hatch, y=-0.36, z=hh - 0.06)
      - return K.join(name, [shell, band1, band2, spine, hatch])   (no booleans, no bevels: the loft is already smooth)
    """
    w, l, h = bp["size"]
    hl, hh = l / 2, h / 2
    name = bp["id"]

    # Cross-section helper: superellipse with flat belly (bottom at z = -hh)
    def sec(width: float, height: float) -> list:
        return K.outline_superellipse(width, height, n=2.6, segments=32,
                                      cy=-hh + height / 2, n_bottom=6)

    # Main shell: beetle-like carapace via loft along Y axis
    shell = K.loft(name, [
        (-hl, sec(0.7, 0.25)),
        (-hl + 0.24, sec(1.0, 0.42)),
        (-hl + 0.66, sec(1.2, 0.55)),
        (0.0, sec(w - 0.04, h - 0.03)),
        (0.54, sec(w - 0.06, h - 0.04)),
        (hl - 0.18, sec(1.1, 0.42)),
        (hl, sec(0.9, 0.3))
    ], axis="Y", smooth=3)

    # Two raised armour bands wrapping across the shell
    bands = []
    for y, bw, bh in ((-hl + 0.66, 1.2, 0.55), (0.54, w - 0.06, h - 0.04)):
        o = K.outline_superellipse(bw + 0.03, bh + 0.03, n=2.6, segments=32,
                                   cy=-hh + (bh + 0.03) / 2, n_bottom=6)
        band = K.loft(name, [(y - 0.03, o), (y + 0.03, o)], axis="Y", smooth=1)
        bands.append(band)
    band1, band2 = bands

    # Centre spine on top
    spine = K.box(name, (0.14, 1.08, 0.05), bevel=0.01)
    K.move(spine, y=0.12, z=hh - 0.025)

    # Rounded hatch on top
    hatch = K.profile(name, K.outline_rounded_rect(0.4, 0.35, 0.06), 0.04, axis="Z")
    K.move(hatch, y=-0.36, z=hh - 0.06)

    return K.join(name, [shell, band1, band2, spine, hatch])
