def build_trigger_guard(bp: PartSpec) -> Object:
    """Squared trigger guard loop under the receiver ahead of the grip, with a straight trigger blade inside.

    Input:  bp["size"] = [0.02, 0.07, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - loop = K.box(name, (0.008, l, h))
      - cut = K.box(name, (0.02, l - 0.016, h - 0.008)); K.move(cut, z=0.008); K.boolean(loop, cut)   (squared U loop, open at the top)
      - mounting tabs: for sy in (-1, 1): K.box(name, (w, 0.012, 0.006)) moved to (0, sy * (l / 2 - 0.006), h / 2 - 0.003); UNION
      - trigger blade = K.box(name, (0.006, 0.005, 0.024)); K.move(it, y=0.005, z=0.004); UNION
    """
    w, l, h = bp["size"]

    # Main U-loop body (solid box, will be cut to form U-shape)
    loop = K.box("trigger_guard_loop", (0.008, l, h))

    # Cut out the top portion to create the U-shape
    cut = K.box("trigger_guard_cut", (0.02, l - 0.016, h - 0.008))
    K.move(cut, z=0.008)
    K.boolean(loop, cut)

    # Mounting tabs on top of the loop (two tabs at each end)
    tabs = []
    for sy in (-1, 1):
        tab = K.box("trigger_guard_tab", (w, 0.012, 0.006))
        K.move(tab, 0, sy * (l / 2 - 0.006), h / 2 - 0.003)
        tabs.append(tab)

    # Trigger blade inside the guard
    blade = K.box("trigger_guard_blade", (0.006, 0.005, 0.024))
    K.move(blade, y=0.005, z=0.004)

    # Join everything into one object
    all_objs = [loop] + tabs + [blade]
    result = K.join("trigger_guard", all_objs)

    K.shade_auto(result)
    return result
