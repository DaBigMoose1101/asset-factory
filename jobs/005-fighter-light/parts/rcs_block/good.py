def build_rcs_block(bp: PartSpec) -> Object:
    """Reaction-control thruster block: bevelled cube with a small round nozzle recess on its outer (+X) face, its top and its front (-Y) face.

    Input:  bp["size"] = [0.25, 0.25, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 260 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, l, h), bevel=0.02, bevel_segments=1)
      - nozzle recesses: K.cylinder(name, radius=0.05, depth=0.06, segments=10, axis="X") at x=+w/2; axis="Z" at z=+h/2; axis="Y" at y=-l/2; DIFFERENCE each
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Main bevelled block
    block = K.box(name, (w, l, h), bevel=0.02, bevel_segments=1)

    # Nozzle recess on +X face (outer)
    nozzle_x = K.cylinder(f"{name}_nozzle_x", 0.05, 0.06, segments=10, axis="X")
    K.move(nozzle_x, x=w / 2, y=0.0, z=0.0)
    K.boolean(block, nozzle_x, op='DIFFERENCE')

    # Nozzle recess on +Z face (top)
    nozzle_z = K.cylinder(f"{name}_nozzle_z", 0.05, 0.06, segments=10, axis="Z")
    K.move(nozzle_z, x=0.0, y=0.0, z=h / 2)
    K.boolean(block, nozzle_z, op='DIFFERENCE')

    # Nozzle recess on -Y face (front)
    nozzle_y = K.cylinder(f"{name}_nozzle_y", 0.05, 0.06, segments=10, axis="Y")
    K.move(nozzle_y, x=0.0, y=-l / 2, z=0.0)
    K.boolean(block, nozzle_y, op='DIFFERENCE')

    return block
