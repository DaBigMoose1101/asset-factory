def build_sensor_mast(bp: PartSpec) -> Object:
    """Crosswind sensor mast: round base, thin pole and a small cross vane on top.

    Input:  bp["size"] = [0.1, 0.1, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - base = K.cylinder(name, radius=0.05, depth=0.05, segments=10, axis="Z"); K.move(base, z=zb + 0.025)
      - pole = K.cylinder(name, radius=0.015, depth=h - 0.1, segments=8, axis="Z"); K.move(pole, z=zb + 0.05 + (h - 0.1) / 2); UNION
      - vane: a = K.box(name, (w, 0.02, 0.06)); b = K.box(name, (0.02, w, 0.06)); move both to z = h / 2 - 0.03; UNION both
    """
    w, _, h = bp["size"]
    zb = -h / 2

    # Base disc
    base = K.cylinder("sensor_mast_base", radius=0.05, depth=0.05, segments=10, axis="Z")
    K.move(base, z=zb + 0.025)

    # Thin pole rising from base
    pole = K.cylinder("sensor_mast_pole", radius=0.015, depth=h - 0.1, segments=8, axis="Z")
    K.move(pole, z=zb + 0.05 + (h - 0.1) / 2)
    base = K.boolean(base, pole, op='UNION')

    # Cross vane on top
    vane_a = K.box("sensor_mast_vane_a", (w, 0.02, 0.06))
    K.move(vane_a, z=h / 2 - 0.03)

    vane_b = K.box("sensor_mast_vane_b", (0.02, w, 0.06))
    K.move(vane_b, z=h / 2 - 0.03)

    # Union both vanes into the assembly
    result = K.boolean(base, vane_a, op='UNION')
    result = K.boolean(result, vane_b, op='UNION')

    return result
