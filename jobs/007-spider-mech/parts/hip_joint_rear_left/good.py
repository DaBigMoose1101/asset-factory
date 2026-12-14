def build_hip_joint_rear_left(bp: PartSpec) -> Object:
    """Hip joint of the rear (+Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt ring on the +X cap.

    Input:  bp["size"] = [0.36, 0.34, 0.34] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - turntable = K.cylinder(name, radius=l / 2, depth=0.1, segments=20, axis="Z"); K.move(turntable, z=-h / 2 + 0.05)   (bottom at -h/2)
      - drum = K.cylinder(name, radius=0.13, depth=w - 0.04, segments=20, axis="X"); K.move(drum, z=0.04)   (top at +h/2)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=0.09, depth=0.02, segments=16, axis="X"); K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01, z=0.04)
      - return K.join(name, [turntable, drum, caps..., bolts])
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Yaw turntable base (flat cylinder on Z)
    turntable = K.cylinder("hip_tt", radius=l / 2, depth=0.1, segments=20, axis="Z")
    K.move(turntable, z=-h / 2 + 0.05)

    # Hinge drum (cylinder along X)
    drum = K.cylinder("hip_drum", radius=0.13, depth=w - 0.04, segments=20, axis="X")
    K.move(drum, z=0.04)

    # End caps on both sides of the drum
    caps = []
    for i, sx in enumerate((1, -1)):
        c = K.cylinder(f"hip_cap_{i}", radius=0.09, depth=0.02, segments=16, axis="X")
        K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
        caps.append(c)

    # Bolt ring on the +X cap face
    bolt = K.cylinder("hip_bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2 - 0.01, z=0.04)

    return K.join("hip_joint_rear_left", [turntable, drum] + caps + [bolts])
