def build_torso_frame(bp: PartSpec) -> Object:
    """Spine frame behind the pilot: back plate, two vertical side rails, a shoulder yoke across the top.

    Input:  bp["size"] = [0.8, 0.45, 0.85] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - back plate = K.box(name, (w * 0.8, 0.08, h * 0.9), bevel=0.01, bevel_segments=1); K.move(it, z=-h * 0.05)
      - side rails: for sx in (-1, 1): rail = K.box(name, (0.08, l, h), bevel=0.01, bevel_segments=1); K.move(rail, x=sx * (w / 2 - 0.04))
        lightening holes: for z in (-0.25, 0.0, 0.22): K.cylinder(name, radius=0.06, depth=0.12, segments=10, axis="X") at (sx * (w / 2 - 0.04), 0, z); DIFFERENCE from the rail
        UNION each rail into the back plate
      - shoulder yoke = K.box(name, (w, 0.2, 0.12), bevel=0.02, bevel_segments=1); K.move(it, z=h / 2 - 0.06); UNION
    """
    w, l, h = bp["size"]

    # --- Back plate ---
    back_plate = K.box("torso_back_plate", (w * 0.8, 0.08, h * 0.9), bevel=0.01, bevel_segments=1)
    K.move(back_plate, z=-h * 0.05)

    # --- Side rails with lightening holes ---
    for sx in (-1, 1):
        rail_x = sx * (w / 2 - 0.04)
        side = "left" if sx == -1 else "right"

        rail = K.box(f"torso_rail_{side}", (0.08, l, h), bevel=0.01, bevel_segments=1)
        K.move(rail, x=rail_x)

        # Lightening holes through each rail
        for z_pos in (-0.25, 0.0, 0.22):
            hole = K.cylinder(
                f"torso_hole_{side}_{z_pos:.2f}",
                radius=0.06, depth=0.12, segments=10, axis="X",
            )
            K.move(hole, x=rail_x, y=0.0, z=z_pos)
            K.boolean(rail, hole, op="DIFFERENCE")

        # Union rail into back plate
        K.boolean(back_plate, rail, op="UNION")

    # --- Shoulder yoke ---
    yoke = K.box("torso_yoke", (w, 0.2, 0.12), bevel=0.02, bevel_segments=1)
    K.move(yoke, z=h / 2 - 0.06)
    K.boolean(back_plate, yoke, op="UNION")

    return K.join("torso_frame", [back_plate])
