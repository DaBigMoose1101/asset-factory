def build_handguard(bp: PartSpec) -> Object:
    """Handguard around the barrel ahead of the receiver: rounded-square tube shape, a row of vent slots on each side, accessory slots underneath.

    Input:  bp["size"] = [0.06, 0.18, 0.08] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - shell = K.box(name, (w, l, h), bevel=0.012, bevel_segments=2)
      - barrel channel: cut = K.cylinder(name, radius=0.02, depth=l * 1.2, segments=12, axis="Y"); K.boolean(shell, cut)
      - side vent slots: for sx in (-1, 1): s = K.box(name, (0.02, 0.02, 0.035)); K.move(s, x=sx * w / 2, y=-0.06); K.array(s, 5, (0, 0.03, 0)); K.boolean(shell, s)   (0.01 m deep)
      - accessory slots underneath: s = K.box(name, (0.02, 0.025, 0.012)); K.move(s, y=-0.05, z=-h / 2); K.array(s, 3, (0, 0.05, 0)); K.boolean(shell, s)
    """
    w, l, h = bp["size"]

    # Main shell — clean box first, bevel applied after booleans
    shell = K.box("handguard_shell", (w, l, h), bevel=0.0, bevel_segments=2)

    # Barrel channel — cylinder cut through the centre along Y
    barrel_cut = K.cylinder("barrel_channel", radius=0.02, depth=l * 1.2, segments=24, axis="Y")
    K.boolean(shell, barrel_cut)

    # Side vent slots — one row on each side face
    for sx in (-1, 1):
        vent = K.box("vent_slot", (0.018, 0.02, 0.035))
        K.move(vent, x=sx * w / 2, y=-0.06)
        K.array(vent, 5, (0, 0.03, 0))
        K.boolean(shell, vent)

    # Accessory slots — three recesses on the bottom face
    acc_slot = K.box("accessory_slot", (0.02, 0.025, 0.012))
    K.move(acc_slot, y=-0.05, z=-h / 2)
    K.array(acc_slot, 3, (0, 0.05, 0))
    K.boolean(shell, acc_slot)

    # Apply bevel to edges after booleans for clean manifold
    K.bevel_edges(shell, width=0.012, segments=3, angle_deg=30)

    return K.join("handguard", [shell])
