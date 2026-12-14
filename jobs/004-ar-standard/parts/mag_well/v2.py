def build_mag_well(bp: PartSpec) -> Object:
    """Flared magazine well collar under the receiver: rectangular ring around the magazine opening, flaring wider toward the bottom.

    Input:  bp["size"] = [0.04, 0.09, 0.03] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - collar = K.box(name, (w, l, h)); K.rotate(collar, x_deg=180); K.taper(collar, axis="Z", factor=0.8); K.rotate(collar, x_deg=180)
        (wider at the bottom, 0.8 of that at the top)
      - opening: cut = K.box(name, (0.027, 0.077, h * 1.5)); K.boolean(collar, cut)
      - K.bevel_edges(collar, 0.002, segments=1)
    """
    w, l, h = bp["size"]

    # Solid collar block
    collar = K.box("mag_well_collar", (w, l, h))

    # Rotate 180° → taper along Z → rotate back: +Z end becomes narrower (0.8×), -Z end stays full width
    # Result: wider at the bottom (-Z), narrower at the top (+Z)
    K.rotate(collar, x_deg=180)
    K.taper(collar, axis="Z", factor=0.8)
    K.rotate(collar, x_deg=180)

    # Cutting box for the magazine opening (slightly smaller than collar in X/Y, taller in Z)
    # Y reduced to 0.070 to stay within the tapered top (0.09*0.8=0.072) and avoid degenerate faces
    cut = K.box("mag_well_cut", (0.027, 0.070, h * 1.5))

    # Boolean difference to create the opening
    K.boolean(collar, cut)

    # Bevel edges for machined polymer look
    K.bevel_edges(collar, 0.002, segments=1)

    return collar
