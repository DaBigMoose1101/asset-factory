def build_capacitor_bank(bp: PartSpec) -> Object:
    """Capacitor bank under the rails: open-sided tray along Y holding a row of three capacitor cylinders along Y, end caps on the tray.

    Input:  bp["size"] = [0.08, 0.44, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - tray floor = K.box(name, (w, l, 0.01)); K.move(it, z=-h / 2 + 0.005)
      - end caps: for sy in (-1, 1): K.box(name, (w, 0.015, h)) moved to y = sy * (l / 2 - 0.0075); UNION
      - capacitors: c = K.cylinder(name, radius=0.024, depth=0.12, segments=12, axis="Y"); K.move(c, y=-0.13, z=0.005); K.array(c, 3, (0, 0.13, 0)); UNION
        (they rest on the floor between the caps; open sides show them)
      - terminal bands: b = K.cylinder(name, radius=0.027, depth=0.01, segments=12, axis="Y"); K.move(b, y=-0.13 - 0.05, z=0.005); K.array(b, 3, (0, 0.13, 0)); UNION
    """
    w, l, h = bp["size"]

    # Tray floor
    floor = K.box("cap_floor", (w, l, 0.01))
    K.move(floor, z=-h / 2 + 0.005)

    # End caps
    end_caps = []
    for sy in (-1, 1):
        cap = K.box("cap_end", (w, 0.015, h))
        K.move(cap, y=sy * (l / 2 - 0.0075))
        end_caps.append(cap)

    # Capacitors (3 along Y)
    c = K.cylinder("cap_cyl", radius=0.024, depth=0.12, segments=12, axis="Y")
    K.move(c, y=-0.13, z=0.005)
    K.array(c, 3, (0, 0.13, 0))
    capacitors = [c]

    # Terminal bands (3 along Y)
    b = K.cylinder("term_band", radius=0.027, depth=0.01, segments=12, axis="Y")
    K.move(b, y=-0.13 - 0.05, z=0.005)
    K.array(b, 3, (0, 0.13, 0))
    bands = [b]

    # Join everything
    all_objs = [floor] + end_caps + capacitors + bands
    result = K.join("capacitor_bank", all_objs)

    K.shade_auto(result)
    return result
