def build_commander_cupola(bp: PartSpec) -> Object:
    """Commander cupola: round ring with eight vision blocks around it, round hatch lid with a hinge and handle on top.

    Input:  bp["size"] = [0.8, 0.8, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 550 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.16, segments=16, axis="Z"); K.move(ring, z=zb + 0.08)
      - vision blocks: vbs = K.ring_array(K.box(name, (0.07, 0.12, 0.07)), 8, w / 2 - 0.035, axis="Z"); K.move(vbs, z=zb + 0.1); UNION
        (X is radial for ring_array axis "Z"; outer faces at radius w/2)
      - lid = K.cylinder(name, radius=0.3, depth=0.06, segments=16, axis="Z"); K.move(lid, z=zb + 0.16 + 0.03); UNION
      - hinge = K.box(name, (0.1, 0.2, 0.05)); K.move(hinge, x=-0.28, z=zb + 0.2); UNION
      - handle = K.box(name, (0.2, 0.03, 0.05)); K.move(handle, z=h / 2 - 0.025); UNION
    """
    w, _, h = bp["size"]
    zb = -h / 2
    name = bp["id"]

    # --- Base ring (solid cylinder) ---
    ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.16, segments=16, axis="Z")
    K.move(ring, z=zb + 0.08)

    # --- 8 vision blocks around the ring ---
    vb = K.box(name + "_vb", (0.07, 0.12, 0.07))
    vbs = K.ring_array(vb, 8, w / 2 - 0.035, axis="Z")
    K.move(vbs, z=zb + 0.1)

    # Union vision blocks into ring
    ring = K.boolean(ring, vbs, op="UNION", solver="EXACT")

    # --- Hatch lid on top ---
    lid = K.cylinder(name + "_lid", radius=0.3, depth=0.06, segments=16, axis="Z")
    K.move(lid, z=zb + 0.16 + 0.03)
    ring = K.boolean(ring, lid, op="UNION", solver="EXACT")

    # --- Hinge on the side ---
    hinge = K.box(name + "_hinge", (0.1, 0.2, 0.05))
    K.move(hinge, x=-0.28, z=zb + 0.2)
    ring = K.boolean(ring, hinge, op="UNION", solver="EXACT")

    # --- Handle on top ---
    handle = K.box(name + "_handle", (0.2, 0.03, 0.05))
    K.move(handle, z=h / 2 - 0.025)
    ring = K.boolean(ring, handle, op="UNION", solver="EXACT")

    K.shade_auto(ring)
    return ring
