def build_ankle_joint_left(bp: PartSpec) -> Object:
    """Ankle joint turning about X: cylinder with a bolted cap on its outer (+X) face.

    Input:  bp["size"] = [0.22, 0.2, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=0.18, segments=16, axis="X"); K.move(drum, x=-0.02)
      - cap = K.cylinder(name, radius=0.07, depth=0.04, segments=12, axis="X"); K.move(cap, x=w / 2 - 0.02); UNION   (outer face at +w/2)
      - bolts = K.ring_array(K.cylinder(name, radius=0.01, depth=0.01, segments=6, axis="X"), 4, 0.045, axis="X"); K.move(bolts, x=w / 2 - 0.005); UNION
    """
    w, l, h = bp["size"]
    r = h / 2

    # Main drum cylinder (ankle joint body)
    drum = K.cylinder("ankle_drum", radius=r, depth=0.18, segments=16, axis="X")
    K.move(drum, x=-0.02)

    # Cap cylinder on the outer (+X) face
    cap = K.cylinder("ankle_cap", radius=0.07, depth=0.04, segments=12, axis="X")
    K.move(cap, x=w / 2 - 0.02)

    # Union drum and cap
    joint = K.boolean(drum, cap, op='UNION')

    # Bolts on the cap face
    bolt = K.cylinder("ankle_bolt", radius=0.01, depth=0.01, segments=6, axis="X")
    bolts = K.ring_array(bolt, 4, 0.045, axis="X")
    K.move(bolts, x=w / 2 - 0.005)

    # Union bolts into joint
    result = K.boolean(joint, bolts, op='UNION')

    return result
