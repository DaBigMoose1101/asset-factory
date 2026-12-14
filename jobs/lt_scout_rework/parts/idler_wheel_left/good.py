def build_idler_wheel_left(bp: PartSpec) -> Object:
    """Rear idler wheel turning about X: disc with five round lightening holes and a hub.

    Input:  bp["size"] = [0.36, 0.74, 0.74] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.26, segments=20, axis="X")
      - lightening holes: hole = K.cylinder(name, radius=0.08, depth=0.4, segments=10, axis="X");
        holes = K.ring_array(hole, 5, 0.21, axis="X"); K.boolean(disc, holes)
      - rim lip on the outer face: lip = K.tube(name, radius_outer=r, radius_inner=r - 0.05, depth=0.03, segments=20, axis="X");
        K.move(lip, x=0.13 + 0.015 - 0.01); UNION
      - hub = K.cylinder(name, radius=0.09, depth=w, segments=12, axis="X"); UNION
    """
    w, d, _ = bp["size"]
    r = d / 2

    # Main disc (cylinder along X)
    disc = K.cylinder("idler_disc", radius=r, depth=0.26, segments=20, axis="X")

    # Lightening holes via boolean
    hole = K.cylinder("idler_hole", radius=0.08, depth=0.4, segments=10, axis="X")
    holes = K.ring_array(hole, 5, 0.21, axis="X")
    disc = K.boolean(disc, holes, op="DIFFERENCE")

    # Rim lip on the outer face
    lip = K.tube("idler_lip", radius_outer=r, radius_inner=r - 0.05, depth=0.03, segments=20, axis="X")
    K.move(lip, x=0.13 + 0.015 - 0.01)

    # Hub through the center
    hub = K.cylinder("idler_hub", radius=0.09, depth=w, segments=12, axis="X")

    # Join everything together
    return K.join("idler_wheel_left", [disc, lip, hub])
