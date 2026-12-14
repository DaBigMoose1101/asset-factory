def build_elbow_joint_left(bp: PartSpec) -> Object:
    """Elbow joint turning about X: cylinder with bolted caps on both ends.

    Input:  bp["size"] = [0.24, 0.18, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.04, segments=16, axis="X")
      - caps: for sx in (-1, 1): K.cylinder(name, radius=0.06, depth=0.02, segments=12, axis="X") moved to x = sx * (w / 2 - 0.01); UNION   (ends at +/- w/2)
    """
    w, l, h = bp["size"]
    r = h / 2.0

    # Main drum cylinder along X axis
    drum = K.cylinder("elbow_drum", radius=r, depth=w - 0.04, segments=16, axis="X")

    # Bolted caps on both ends
    cap_objs = []
    for sx in (-1, 1):
        cap = K.cylinder("elbow_cap", radius=0.06, depth=0.02, segments=12, axis="X")
        K.move(cap, x=sx * (w / 2.0 - 0.01))
        cap_objs.append(cap)

    # Union all together
    joint = K.join("elbow_joint_left", [drum] + cap_objs)

    K.shade_auto(joint)
    return joint
