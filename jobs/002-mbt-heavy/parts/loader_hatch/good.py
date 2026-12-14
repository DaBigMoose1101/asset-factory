def build_loader_hatch(bp: PartSpec) -> Object:
    """Loader hatch: flat ring with a round lid, hinge block and handle.

    Input:  bp["size"] = [0.7, 0.7, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]
      - ring = K.tube(name, radius_outer=w / 2, radius_inner=w / 2 - 0.08, depth=0.06, segments=16, axis="Z"); K.move(ring, z=-h / 2 + 0.03)
      - floor = K.cylinder(name, radius=w / 2 - 0.07, depth=0.03, segments=16, axis="Z"); K.move(floor, z=-h / 2 + 0.015); UNION   (closes the ring)
      - lid = K.cylinder(name, radius=w / 2 - 0.06, depth=0.05, segments=16, axis="Z"); K.move(lid, z=h / 2 - 0.025); UNION
      - hinge = K.box(name, (0.08, 0.18, 0.04)); K.move(hinge, x=-w / 2 + 0.1, z=h / 2 - 0.02); UNION
      - handle = K.box(name, (0.16, 0.03, 0.03)); K.move(handle, x=0.1, z=h / 2 - 0.015); UNION
    """
    w, _, h = bp["size"]
    segs = 12  # keep under 250 tri budget

    # Main ring body (tube)
    ring = K.tube("loader_hatch_ring", radius_outer=w / 2, radius_inner=w / 2 - 0.08, depth=0.06, segments=segs, axis="Z")
    K.move(ring, z=-h / 2 + 0.03)

    # Floor cylinder fills the entire inner hole to close the bottom
    floor = K.cylinder("loader_hatch_floor", radius=w / 2 - 0.07, depth=0.06, segments=segs, axis="Z")
    K.move(floor, z=-h / 2 + 0.03)
    K.boolean(ring, floor, op='UNION')

    # Lid cylinder sits on top of the ring
    lid = K.cylinder("loader_hatch_lid", radius=w / 2 - 0.06, depth=0.05, segments=segs, axis="Z")
    K.move(lid, z=h / 2 - 0.025)
    K.boolean(ring, lid, op='UNION')

    # Hinge block on the left side
    hinge = K.box("loader_hatch_hinge", (0.08, 0.18, 0.04))
    K.move(hinge, x=-w / 2 + 0.1, z=h / 2 - 0.02)
    K.boolean(ring, hinge, op='UNION')

    # Handle on the right side
    handle = K.box("loader_hatch_handle", (0.16, 0.03, 0.03))
    K.move(handle, x=0.1, z=h / 2 - 0.015)
    K.boolean(ring, handle, op='UNION')

    return ring
