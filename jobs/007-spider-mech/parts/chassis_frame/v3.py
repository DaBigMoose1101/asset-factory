def build_chassis_frame(bp: PartSpec) -> Object:
    """Belly chassis under the armour shell: long frame block, wider at the top than the bottom, a flat skid plate underneath, four hip mount blocks on its side faces.

    Input:  bp["size"] = [1, 1.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.profile(name, points=[(-w / 2, h / 2), (w / 2, h / 2), (w / 2 - 0.12, -h / 2 + 0.08), (-w / 2 + 0.12, -h / 2 + 0.08)], depth=l, axis="Y")   (points are (x, z): a trapezoid, full width at the top)
      - K.bevel_edges(body, 0.02, segments=2)
      - skid = K.box(name, (w - 0.34, l - 0.3, 0.08), bevel=0.01); K.move(skid, z=-h / 2 + 0.04)   (bottom at -h/2)
      - hip mounts: for (sx, y) in ((1, -0.7), (1, 0.5), (-1, -0.7), (-1, 0.5)): m = K.box(name, (0.1, 0.32, 0.26), bevel=0.01); K.move(m, x=sx * (w / 2 - 0.05), y=y, z=h / 2 - 0.13)
      - side rails: for sx in (1, -1): rail = K.box(name, (0.03, l - 0.5, 0.05)); K.move(rail, x=sx * (w / 2 - 0.1), z=-0.02)
      - return K.join(name, [body, skid, mounts..., rails...])   (no booleans in this part)
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main trapezoidal body profile
    body = K.profile(name, points=[(-w / 2, h / 2), (w / 2, h / 2),
                                    (w / 2 - 0.12, -h / 2 + 0.08),
                                    (-w / 2 + 0.12, -h / 2 + 0.08)],
                     depth=l, axis="Y")
    K.bevel_edges(body, 0.02, segments=1)

    # Flat skid plate underneath
    skid = K.box(name, (w - 0.34, l - 0.3, 0.08), bevel=0.01, bevel_segments=1)
    K.move(skid, z=-h / 2 + 0.04)

    # Four hip mount blocks on side faces
    mounts = []
    for sx, y in ((1, -0.7), (1, 0.5), (-1, -0.7), (-1, 0.5)):
        m = K.box(name, (0.1, 0.32, 0.26), bevel=0.01, bevel_segments=1)
        K.move(m, x=sx * (w / 2 - 0.05), y=y, z=h / 2 - 0.13)
        mounts.append(m)

    # Side rails along the sides
    rails = []
    for sx in (1, -1):
        rail = K.box(name, (0.03, l - 0.5, 0.05), bevel_segments=1)
        K.move(rail, x=sx * (w / 2 - 0.1), z=-0.02)
        rails.append(rail)

    # Join everything into one object
    all_objs = [body, skid] + mounts + rails
    return K.join(name, all_objs)
