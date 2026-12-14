def build_antenna(bp: PartSpec) -> Object:
    """Radio antenna: round base, short spring section and a thin tapering whip.

    Input:  bp["size"] = [0.08, 0.08, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - base = K.cylinder(name, radius=w / 2, depth=0.1, segments=10, axis="Z"); K.move(base, z=zb + 0.05)
      - spring = K.cylinder(name, radius=0.02, depth=0.09, segments=8, axis="Z"); K.move(spring, z=zb + 0.14); UNION
      - whip = K.cone(name, radius_bottom=0.012, radius_top=0.005, depth=h - 0.18, segments=6, axis="Z");
        K.move(whip, z=zb + 0.18 + (h - 0.18) / 2); UNION   (top at +h/2)
    """
    w, _, h = bp["size"]
    zb = -h / 2

    # Round base cylinder at bottom of antenna
    base = K.cylinder("antenna_base", radius=w / 2, depth=0.1, segments=8, axis="Z")
    K.move(base, z=zb + 0.05)

    # Spring section (solid cylinder for simplicity)
    spring = K.cylinder("antenna_spring", radius=0.02, depth=0.09, segments=8, axis="Z")
    K.move(spring, z=zb + 0.14)

    # Tapering whip cone
    whip_depth = h - 0.18
    whip = K.cone("antenna_whip", radius_bottom=0.012, radius_top=0.005, depth=whip_depth, segments=6, axis="Z")
    K.move(whip, z=zb + 0.18 + whip_depth / 2)

    # Union all three into one object
    antenna = K.join("antenna", [base, spring, whip])
    return antenna
