def build_trigger_guard(bp: PartSpec) -> Object:
    """Trigger guard loop under the receiver ahead of the grip, with a curved trigger blade inside the loop.

    Input:  bp["size"] = [0.02, 0.08, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - loop = K.box(name, (0.008, l, h), bevel=0.006, bevel_segments=2)
      - cut = K.box(name, (0.02, l - 0.016, h - 0.006)); K.move(cut, z=0.006); K.boolean(loop, cut)   (U-shaped loop, open at the top where it meets the receiver)
      - mounting tabs: for sy in (-1, 1): K.box(name, (w, 0.012, 0.006)) moved to (0, sy * (l / 2 - 0.006), h / 2 - 0.003); UNION   (full width)
      - trigger blade = K.box(name, (0.006, 0.006, 0.025)); K.rotate(it, x_deg=15); K.move(it, y=-0.005, z=0.002); UNION
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # U-shaped guard loop, open at the top where it meets the receiver
    # (bevel 0.003: the plate is only 0.008 thick, so a larger bevel collapses)
    loop = K.box(f"{name}_loop", (0.008, l, h), bevel=0.003, bevel_segments=1)
    cut = K.box(f"{name}_cut", (0.02, l - 0.016, h - 0.006))
    K.move(cut, z=0.006)
    K.boolean(loop, cut)

    # Full-width mounting tabs at both ends
    tabs = []
    for sy in (-1, 1):
        tab = K.box(f"{name}_tab", (w, 0.012, 0.006))
        K.move(tab, y=sy * (l / 2 - 0.006), z=h / 2 - 0.003)
        tabs.append(tab)

    # Curved-looking trigger blade raked slightly forward, hanging from the receiver line
    blade = K.box(f"{name}_blade", (0.006, 0.006, 0.03))
    K.rotate(blade, x_deg=15)
    K.move(blade, y=-0.005, z=0.004)

    return K.join(name, [loop, blade] + tabs)
