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

    # Mount block - sits at the back of the assembly
    mount = K.box("smoke_launcher_left_mount", (w, 0.14, 0.1), bevel=0.008, bevel_segments=1)
    K.move(mount, y=l / 2 - 0.07, z=-h / 2 + 0.05)

    # Tube grid: 3 columns (x) x 2 rows (z offset)
    tube_x_positions = (-0.11, 0.0, 0.11)
    tube_z_offsets = (-0.03, 0.07)  # front row and back row z offsets

    for x in tube_x_positions:
        for dz in tube_z_offsets:
            # Create tube pointing along Y, then rotate to point forward-up
            tube = K.tube("smoke_launcher_left_tube", radius_outer=0.045, radius_inner=0.035, depth=0.25, segments=8, axis="Y")
            K.rotate(tube, x_deg=-30)  # front -Y end rises 30 degrees
            K.move(tube, x=x, y=-0.04, z=-0.03 + dz)

            # Cap both tube ends to close the manifold
            # After -30° rotation around X, the tube's +Y end points to (y=+0.10825, z=+0.0625)
            cap_front = K.cylinder("smoke_launcher_left_cap_front", radius=0.045, depth=0.002, segments=8)
            cap_back = K.cylinder("smoke_launcher_left_cap_back", radius=0.045, depth=0.002, segments=8)
            K.move(cap_front, y=0.10825, z=0.0625)
            K.move(cap_back, y=-0.10825, z=-0.0625)

            # Boolean union all pieces into mount
            K.boolean(mount, tube, op="UNION")
            K.boolean(mount, cap_front, op="UNION")
            K.boolean(mount, cap_back, op="UNION")

    return mount
