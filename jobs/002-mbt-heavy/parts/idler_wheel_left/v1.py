def build_idler_wheel_left(bp: PartSpec) -> Object:
    """Front idler wheel turning about X: disc with six round lightening holes, a rim lip on the outer face and a hub.

    Input:  bp["size"] = [0.5, 0.78, 0.78] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.34, segments=20, axis="X")
      - lightening holes: holes = K.ring_array(K.cylinder(name, radius=0.07, depth=0.5, segments=10, axis="X"), 6, 0.23, axis="X"); K.boolean(disc, holes)
      - rim lip on the outer face: lip = K.tube(name, radius_outer=r, radius_inner=r - 0.05, depth=0.04, segments=20, axis="X"); K.move(lip, x=0.17 + 0.01); UNION
      - hub = K.cylinder(name, radius=0.1, depth=w, segments=12, axis="X"); UNION
    """
    w, d, _ = bp["size"]
    r = d / 2  # 0.39

    # Main disc - cylinder along X axis
    disc = K.cylinder("idler_disc", radius=r, depth=0.34, segments=20, axis="X")

    # Lightening holes - 6 holes in a ring, subtracted from disc
    hole_cyl = K.cylinder("idler_hole_template", radius=0.07, depth=0.5, segments=10, axis="X")
    holes = K.ring_array(hole_cyl, count=6, radius=0.23, axis="X")
    K.boolean(disc, holes, op="DIFFERENCE")

    # Rim lip on the outer face (at x = +0.17)
    lip = K.tube("idler_lip", radius_outer=r, radius_inner=r - 0.05, depth=0.04, segments=20, axis="X")
    K.move(lip, x=0.17 + 0.01)

    # Hub - cylinder spanning the full width, centered
    hub = K.cylinder("idler_hub", radius=0.1, depth=w, segments=12, axis="X")

    # Join all parts into one object
    result = K.join("idler_wheel_left", [disc, lip, hub])

    # Smooth shading
    K.shade_auto(result)

    return result
