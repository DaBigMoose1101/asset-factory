def build_scope_mount(bp: PartSpec) -> Object:
    """Scope mount: rail clamp base along Y with two ring saddles rising from it, each a short half-ring cradle open at the top.

    Input:  bp["size"] = [0.04, 0.18, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - clamp base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.006)
      - two saddles: for y in (-0.06, 0.06): s = K.box(name, (w, 0.025, h - 0.012)); K.move(s, y=y, z=0.006)
        cradle cut: K.cylinder(name, radius=0.022, depth=0.04, segments=16, axis="Y") at (0, y, h / 2 + 0.006); DIFFERENCE from s   (a half-ring seat for the scope tube)
        UNION each saddle into the base
    """
    w, l, h = bp["size"]

    # Clamp base - flat rail mount plate
    base = K.box("scope_mount_base", (w, l, 0.012), bevel=0.002, bevel_segments=1)
    K.move(base, z=-h / 2 + 0.006)

    # Two ring saddles with cradle cuts
    saddles = []
    for i, y_pos in enumerate((-0.06, 0.06)):
        # Saddle body - box above the base
        saddle = K.box(f"scope_mount_saddle_{i}", (w, 0.025, h - 0.012))
        K.move(saddle, y=y_pos, z=0.006)

        # Cradle cut - cylinder boring through saddle to form U-shaped seat
        cutter = K.cylinder(f"scope_mount_cutter_{i}", 0.014, 0.04, segments=16, axis="Y")
        K.move(cutter, x=0.0, y=y_pos, z=-0.006)
        K.boolean(saddle, cutter, op="DIFFERENCE")

        saddles.append(saddle)

    # Join base and saddles into one object
    return K.join("scope_mount", [base] + saddles)
