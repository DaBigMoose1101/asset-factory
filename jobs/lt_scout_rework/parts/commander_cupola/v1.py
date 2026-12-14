def build_commander_cupola(bp: PartSpec) -> Object:
    """Commander cupola: short round ring with six vision blocks around it, round hatch lid with a handle on top.

    Input:  bp["size"] = [0.6, 0.6, 0.22] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.14, segments=16, axis="Z"); K.move(ring, z=zb + 0.07)
      - vision blocks: vb = K.box(name, (0.07, 0.1, 0.06))   (X is radial for ring_array axis "Z")
        vbs = K.ring_array(vb, 6, w / 2 - 0.035, axis="Z"); K.move(vbs, z=zb + 0.09); UNION   (outer faces at radius w/2)
      - lid = K.cylinder(name, radius=0.22, depth=0.05, segments=16, axis="Z"); K.move(lid, z=zb + 0.14 + 0.02); UNION
      - hinge = K.box(name, (0.08, 0.16, 0.05)); K.move(hinge, x=-0.2, z=zb + 0.16); UNION
      - handle = K.box(name, (0.16, 0.03, 0.04)); K.move(handle, z=h / 2 - 0.02); UNION   (top of the part at +h/2)
    """
    w, _, h = bp["size"]
    zb = -h / 2

    # Base ring — the structural body of the cupola
    ring = K.cylinder("cupola_ring", radius=w / 2 - 0.03, depth=0.14, segments=16, axis="Z")
    K.move(ring, z=zb + 0.07)

    # Six vision blocks arranged around the ring
    vb = K.box("cupola_vb", (0.07, 0.1, 0.06))
    vbs = K.ring_array(vb, 6, w / 2 - 0.035, axis="Z")
    K.move(vbs, z=zb + 0.09)

    # Hatch lid — smaller cylinder on top
    lid = K.cylinder("cupola_lid", radius=0.22, depth=0.05, segments=16, axis="Z")
    K.move(lid, z=zb + 0.14 + 0.02)

    # Hinge plate — on the left side of the cupola
    hinge = K.box("cupola_hinge", (0.08, 0.16, 0.05))
    K.move(hinge, x=-0.2, z=zb + 0.16)

    # Handle bar — on top of the lid
    handle = K.box("cupola_handle", (0.16, 0.03, 0.04))
    K.move(handle, z=h / 2 - 0.02)

    # Union all parts into the ring (cutters are deleted by K.boolean)
    K.boolean(ring, vbs, op='UNION')
    K.boolean(ring, lid, op='UNION')
    K.boolean(ring, hinge, op='UNION')
    K.boolean(ring, handle, op='UNION')

    return ring
