def build_smoke_launcher_left(bp: PartSpec) -> Object:
    """Smoke grenade launcher: six short open tubes in two rows of three, pointing forward (-Y) and up 30 degrees, on a mounting block.

    Input:  bp["size"] = [0.35, 0.4, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - mount = K.box(name, (w, 0.14, 0.1), bevel=0.008, bevel_segments=1); K.move(mount, y=l / 2 - 0.07, z=-h / 2 + 0.05)
      - six tubes: for x in (-0.11, 0.0, 0.11) and dz in (0.0, 0.09):
        t = K.tube(name, radius_outer=0.045, radius_inner=0.035, depth=0.25, segments=10, axis="Y"); K.rotate(t, x_deg=-30)   (front -Y end rises);
        K.move(t, x=x, y=-0.04, z=-0.03 + dz); UNION each into mount
      - the tube backs must sink into the mount; check K.dims against bp["size"] and shift the tube y/z offsets if the bbox is off
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Mounting block at the back, tall enough for both tube rows to sink into
    # (y 0.06..0.2, z -0.15..0.05)
    mount = K.box(f"{name}_mount", (w, 0.14, 0.2), bevel=0.008, bevel_segments=1)
    K.move(mount, y=l / 2 - 0.07, z=-h / 2 + 0.1)

    # Six open tubes in two rows of three, front (-Y) ends raised 30 degrees.
    # 0.28 m tubes centred at y -0.04 span y -0.184..0.104; rows 0.095 apart in z stay
    # 0.082 apart across the tilt, clear of each other (0.08 m diameter).
    tubes = []
    for dz in (0.0, 0.095):
        for x in (-0.11, 0.0, 0.11):
            t = K.tube(f"{name}_tube", radius_outer=0.04, radius_inner=0.031, depth=0.28,
                       segments=8, axis="Y")
            K.rotate(t, x_deg=-30)
            K.move(t, x=x, y=-0.04, z=-0.045 + dz)
            tubes.append(t)

    # Closed shells joined into one object (tube backs overlap the mount)
    return K.join(name, [mount] + tubes)
