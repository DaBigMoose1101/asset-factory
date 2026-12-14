def build_hip_joint_left(bp: PartSpec) -> Object:
    """Hip joint drum turning about X: cylinder with a raised cap and six bolts on its outer (+X) face.

    Input:  bp["size"] = [0.2, 0.3, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 350 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=0.16, segments=16, axis="X"); K.move(drum, x=-0.02)   (spans x -0.1..0.06)
      - cap = K.cylinder(name, radius=0.1, depth=0.03, segments=16, axis="X"); K.move(cap, x=0.075); UNION   (x 0.06..0.09)
      - bolts = K.ring_array(K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"), 6, 0.07, axis="X");
        K.move(bolts, x=w / 2 - 0.01); UNION   (bolt heads end at x = +w/2)
    """
    w, l, h = bp["size"]
    r = l / 2

    # Main drum body - cylinder along X axis
    drum = K.cylinder("hip_drum", radius=r, depth=0.16, segments=16, axis="X")
    K.move(drum, x=-0.02)

    # Raised cap on the +X face
    cap = K.cylinder("hip_cap", radius=0.1, depth=0.03, segments=16, axis="X")
    K.move(cap, x=0.075)

    # Union cap onto drum
    body = K.boolean(drum, cap, op='UNION')

    # Six bolts arranged in a ring on the +X face
    bolt = K.cylinder("hip_bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, 0.07, axis="X")
    K.move(bolts, x=w / 2 - 0.01)

    # Union bolts to the body
    result = K.boolean(body, bolts, op='UNION')

    return result
