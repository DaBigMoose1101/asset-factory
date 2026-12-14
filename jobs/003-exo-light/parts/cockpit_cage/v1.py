def build_cockpit_cage(bp: PartSpec) -> Object:
    """Open tubular roll cage around the seated pilot: floor plate with a footrest, four corner posts, two roof hoops and a top spine bar, open on all sides.

    Input:  bp["size"] = [0.95, 0.95, 1.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = 0.03 (tube radius); every tube K.cylinder(..., segments=8)
      - floor = K.box(name, (w, l, 0.04)); K.move(floor, z=-h / 2 + 0.02)
      - footrest = K.box(name, (w * 0.6, 0.12, 0.08)); K.move(it, y=-l / 2 + 0.15, z=-h / 2 + 0.08); UNION
      - four corner posts: for x in (+/-(w / 2 - r)) and y in (+/-(l / 2 - r)): K.cylinder(name, radius=r, depth=h - 0.05, axis="Z") at z=0.015; UNION
        (posts end 0.01 m below the roof so caps never sit on a tube's tangent)
      - roof frame: two bars along X K.cylinder(radius=r, depth=w - 0.02, axis="X") at y=+/-(l / 2 - r), z=h / 2 - r;
        two bars along Y K.cylinder(radius=r, depth=l - 0.02, axis="Y") at x=+/-(w / 2 - r), z=h / 2 - r; UNION all
      - top spine bar along Y at x=0, z=h / 2 - r (depth l - 0.02); UNION
      - waist rails: bars along Y at x=+/-(w / 2 - r), z=-0.1 (depth l - 0.02); UNION   (open front, back and sides otherwise)
    """
    w, l, h = bp["size"]
    r = 0.03
    seg = 8

    # Floor plate
    floor = K.box("cage_floor", (w, l, 0.04))
    K.move(floor, z=-h / 2 + 0.02)

    # Footrest
    footrest = K.box("cage_footrest", (w * 0.6, 0.12, 0.08))
    K.move(footrest, y=-l / 2 + 0.15, z=-h / 2 + 0.08)

    # Four corner posts
    half_w = w / 2 - r
    half_l = l / 2 - r
    posts = []
    for px in (+half_w, -half_w):
        for py in (+half_l, -half_l):
            post = K.cylinder(f"cage_post_{px:+.1f}_{py:+.1f}", r, h - 0.05, segments=seg, axis="Z")
            K.move(post, x=px, y=py, z=0.015)
            posts.append(post)

    # Roof frame - X bars
    roof_depth_x = w - 0.02
    roof_z = h / 2 - r
    roof_x = []
    for ry in (+half_l, -half_l):
        bar = K.cylinder(f"cage_roof_x_{ry:+.1f}", r, roof_depth_x, segments=seg, axis="X")
        K.move(bar, y=ry, z=roof_z)
        roof_x.append(bar)

    # Roof frame - Y bars
    roof_depth_y = l - 0.02
    roof_y = []
    for rx in (+half_w, -half_w):
        bar = K.cylinder(f"cage_roof_y_{rx:+.1f}", r, roof_depth_y, segments=seg, axis="Y")
        K.move(bar, x=rx, z=roof_z)
        roof_y.append(bar)

    # Top spine bar (Y axis, centered on X)
    spine = K.cylinder("cage_spine", r, roof_depth_y, segments=seg, axis="Y")
    K.move(spine, z=roof_z)

    # Waist rails (Y axis at x=±half_w, z=-0.1)
    waist_z = -0.1
    waist = []
    for rx in (+half_w, -half_w):
        bar = K.cylinder(f"cage_waist_{rx:+.1f}", r, roof_depth_y, segments=seg, axis="Y")
        K.move(bar, x=rx, z=waist_z)
        waist.append(bar)

    # Join everything
    all_objs = [floor, footrest] + posts + roof_x + roof_y + [spine] + waist
    return K.join("cockpit_cage", all_objs)
