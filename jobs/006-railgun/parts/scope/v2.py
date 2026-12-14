def build_scope(bp: PartSpec) -> Object:
    """Magnified rifle scope along Y, objective toward -Y: main tube, wider objective bell at the front with a recessed lens, eyepiece bell at the rear with a recessed lens, turret block in the middle with an elevation knob on top and side knobs on both sides.

    Input:  bp["size"] = [0.07, 0.32, 0.065] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zc = h / 2 - 0.035 (tube axis, so the elevation knob reaches the top); r = 0.022
      - tube = K.cylinder(name, radius=r, depth=l - 0.02, segments=16, axis="Y"); K.move(tube, z=zc)
      - objective bell = K.cone(name, radius_bottom=0.03, radius_top=r, depth=0.09, segments=16, axis="Y"); K.move(it, y=-l / 2 + 0.045, z=zc); UNION   (front at -l/2)
      - eyepiece bell = K.cone(name, radius_bottom=r, radius_top=0.028, depth=0.07, segments=16, axis="Y"); K.move(it, y=l / 2 - 0.035, z=zc); UNION   (rear at +l/2)
      - lens recesses: K.cylinder(name, radius=0.024, depth=0.02, segments=16, axis="Y") at (0, -l / 2, zc) and radius 0.022 at (0, l / 2, zc); DIFFERENCE both
      - turret block = K.box(name, (0.04, 0.05, 0.04), bevel=0.004, bevel_segments=1); K.move(it, y=0.0, z=zc); UNION
      - elevation knob = K.cylinder(name, radius=0.012, depth=0.015, segments=12, axis="Z"); K.move(it, z=h / 2 - 0.0075); UNION   (top at +h/2)
      - side knobs: for sx in (-1, 1): K.cylinder(name, radius=0.012, depth=0.015, segments=12, axis="X") moved to (sx * (w / 2 - 0.0075), 0.0, zc); UNION   (reach x = +/- w/2)
    """
    w, l, h = bp["size"]
    zc = h / 2 - 0.035
    r = 0.022

    # Main tube
    tube = K.cylinder("scope_tube", radius=r, depth=l - 0.02, segments=16, axis="Y")
    K.move(tube, z=zc)

    # Objective bell (front, toward -Y)
    obj_bell = K.cone("scope_obj_bell", radius_bottom=0.03, radius_top=r, depth=0.09, segments=16, axis="Y")
    K.move(obj_bell, y=-l / 2 + 0.045, z=zc)

    # Eyepiece bell (rear, toward +Y)
    eye_bell = K.cone("scope_eye_bell", radius_bottom=r, radius_top=0.028, depth=0.07, segments=16, axis="Y")
    K.move(eye_bell, y=l / 2 - 0.035, z=zc)

    # Turret block (centered on tube)
    turret = K.box("scope_turret", (0.04, 0.05, 0.04), bevel=0.004, bevel_segments=1)
    K.move(turret, y=0.0, z=zc)

    # Elevation knob (top of turret)
    elev_knob = K.cylinder("scope_elev_knob", radius=0.012, depth=0.015, segments=12, axis="Z")
    K.move(elev_knob, z=h / 2 - 0.0075)

    # Side knobs (left and right of turret)
    side_knobs = []
    for sx in (-1, 1):
        knob = K.cylinder(f"scope_side_knob_{sx}", radius=0.012, depth=0.015, segments=12, axis="X")
        K.move(knob, x=sx * (w / 2 - 0.0075), y=0.0, z=zc)
        side_knobs.append(knob)

    # UNION all main parts together
    main = K.join("scope_main", [tube, obj_bell, eye_bell, turret, elev_knob] + side_knobs)

    # Lens recesses (DIFFERENCE cutouts at both ends)
    obj_lens = K.cylinder("scope_obj_lens", radius=0.024, depth=0.02, segments=16, axis="Y")
    K.move(obj_lens, y=-l / 2, z=zc)
    main = K.boolean(main, obj_lens, op='DIFFERENCE')

    eye_lens = K.cylinder("scope_eye_lens", radius=0.022, depth=0.02, segments=16, axis="Y")
    K.move(eye_lens, y=l / 2, z=zc)
    main = K.boolean(main, eye_lens, op='DIFFERENCE')

    # Fix inside-out normals
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(main.data)
    bmesh.ops.recalculate_normals(bm, faces=bm.faces)
    bm.to_mesh(main.data)
    bm.free()

    K.shade_auto(main)
    return main
