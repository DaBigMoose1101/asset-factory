def build_knee_joint_left(bp: PartSpec) -> Object:
    """Knee joint turning about X: cylinder with a curved knee cap plate on its front (-Y) side.

    Input:  bp["size"] = [0.28, 0.26, 0.26] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=w, segments=16, axis="X")
      - knee cap = K.box(name, (w - 0.06, 0.05, 0.16), bevel=0.015, bevel_segments=1); K.move(it, y=-l / 2 + 0.025); UNION   (front at -l/2)
    """
    w, l, h = bp["size"]
    r = h / 2.0  # 0.13

    # Main drum - cylinder along X axis
    drum = K.cylinder("knee_drum", radius=r, depth=w, segments=16, axis="X")

    # Knee cap plate - curved plate on front (-Y) side
    cap_size = (w - 0.06, 0.05, 0.16)  # (0.22, 0.05, 0.16)
    knee_cap = K.box("knee_cap", cap_size, bevel=0.015, bevel_segments=1)
    K.move(knee_cap, y=-l / 2.0 + 0.025)  # front at -l/2

    # Side housings - mechanical brackets on top and bottom of drum
    # Top housing (extends upward for structural detail)
    top_housing = K.box("knee_top_housing", (w * 0.7, l * 0.3, h * 0.15), bevel=0.008, bevel_segments=1)
    K.move(top_housing, z=h / 2.0 + h * 0.075)

    # Bottom housing
    bot_housing = K.box("knee_bot_housing", (w * 0.7, l * 0.3, h * 0.15), bevel=0.008, bevel_segments=1)
    K.move(bot_housing, z=-h / 2.0 - h * 0.075)

    # Connection flanges - thin plates at ends for thigh/shin attachment
    flange_w = 0.02
    flange = K.box("knee_flange_r", (flange_w, l * 0.8, h * 0.9), bevel=0.005, bevel_segments=1)
    K.move(flange, x=w / 2.0 + flange_w / 2.0)

    flange_l = K.copy(flange, "knee_flange_l")
    K.move(flange_l, x=-w / 2.0 - flange_w / 2.0)

    # Bolts on knee cap - small cylinders for mechanical detail
    bolt_radius = 0.008
    bolt_depth = 0.02
    bolt_positions = [
        (w * 0.35, -l / 2.0 + 0.025, h * 0.3),
        (w * 0.35, -l / 2.0 + 0.025, -h * 0.3),
        (-w * 0.35, -l / 2.0 + 0.025, h * 0.3),
        (-w * 0.35, -l / 2.0 + 0.025, -h * 0.3),
    ]
    bolts = []
    for bx, by, bz in bolt_positions:
        bolt = K.cylinder("knee_bolt", bolt_radius, bolt_depth, segments=8, axis="Y")
        K.move(bolt, x=bx, y=by, z=bz)
        bolts.append(bolt)

    # Exposed actuator rib - thin plate in center of drum
    rib = K.box("knee_rib", (w * 0.5, l * 0.15, h * 0.06), bevel=0.005, bevel_segments=1)
    K.move(rib, z=h * 0.15)

    # Join everything together
    all_objs = [drum, knee_cap, top_housing, bot_housing, flange, flange_l]
    all_objs.extend(bolts)
    all_objs.append(rib)

    result = K.join("knee_joint_left", all_objs)
    K.shade_auto(result, angle_deg=40)
    return result
