def build_shoulder_left(bp: PartSpec) -> Object:
    """Shoulder pauldron: bevelled armour shell sloping down toward the outer (+X) side, a joint drum underneath turning about X.

    Input:  bp["size"] = [0.32, 0.42, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2, h / 2
      - shell outline (x, z), front view: (-hx, -0.02), (-hx, hz - 0.06), (-hx + 0.08, hz), (hx - 0.1, hz - 0.04), (hx, hz - 0.14), (hx, -0.04)
        -> K.profile(name, points, depth=l, axis="Y")   (slopes down toward the outer +X side)
      - K.bevel_edges(shell, 0.015, segments=1)
      - joint drum = K.cylinder(name, radius=0.1, depth=0.2, segments=16, axis="X"); K.move(it, x=-0.02, z=-hz + 0.1); UNION   (bottom at -h/2)
      - edge lip = K.box(name, (0.04, l, 0.05)) at (hx - 0.02, 0, -0.065); UNION   (a thicker rim along the outer lower edge)
    """
    w, l, h = bp["size"]
    name = "shoulder_left"
    hx = w / 2
    hz = h / 2

    # --- Armour shell: profile extruded along Y ---
    # Shell outline in (x, z) for front view, extruded along Y (depth = l)
    shell_points = [
        (-hx, -0.02),
        (-hx, hz - 0.06),
        (-hx + 0.08, hz),
        (hx - 0.1, hz - 0.04),
        (hx, hz - 0.14),
        (hx, -0.04),
    ]
    shell = K.profile(f"{name}_shell", shell_points, depth=l, axis="Y")

    # Bevel the edges for a smoother armour look
    K.bevel_edges(shell, 0.015, segments=1)

    # --- Joint drum underneath: cylinder along X axis ---
    # Positioned so its bottom aligns with -h/2
    drum = K.cylinder(f"{name}_drum", radius=0.1, depth=0.2, segments=16, axis="X")
    K.move(drum, x=-0.02, z=-hz + 0.1)
    K.boolean(shell, drum, op='UNION')

    # --- Edge lip: thicker rim along the outer lower edge ---
    lip = K.box(f"{name}_lip", (0.04, l, 0.05))
    K.move(lip, x=hx - 0.02, y=0.0, z=-0.065)
    K.boolean(shell, lip, op='UNION')

    return K.join(name, [shell])
