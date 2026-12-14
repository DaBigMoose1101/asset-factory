def build_wingtip_cannon_left(bp: PartSpec) -> Object:
    """Wingtip cannon along Y, muzzle toward -Y: rear housing, long barrel, three cooling rings and a muzzle sleeve.

    Input:  bp["size"] = [0.25, 1.6, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 480 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - barrel = K.cylinder(name, radius=0.05, depth=l, segments=12, axis="Y")
      - housing = K.box(name, (w, 0.7, h), bevel=0.03, bevel_segments=1); K.move(it, y=l / 2 - 0.35); UNION
      - cooling rings: for y in (-0.5, -0.3, -0.1): K.cylinder(name, radius=0.065, depth=0.03, segments=12, axis="Y") at y; UNION
      - muzzle sleeve = K.cylinder(name, radius=0.07, depth=0.12, segments=12, axis="Y"); K.move(it, y=-l / 2 + 0.06); UNION
      - bore: K.cylinder(name, radius=0.025, depth=0.3, segments=8, axis="Y") at y=-l / 2; DIFFERENCE
    """
    w, l, h = bp["size"]
    name = bp["id"]

    # Barrel: main cylinder along Y axis
    barrel = K.cylinder(f"{name}_barrel", radius=0.05, depth=l, segments=8, axis="Y")

    # Rear housing: bevelled box at the back end of the barrel
    housing = K.box(f"{name}_housing", (w, 0.7, h), bevel=0.03, bevel_segments=1)
    K.move(housing, y=l / 2 - 0.35)
    barrel = K.boolean(barrel, housing, op='UNION')

    # Cooling rings: three rings along the barrel at specified positions
    for y_pos in (-0.5, -0.3, -0.1):
        ring = K.cylinder(f"{name}_ring_{y_pos}", radius=0.065, depth=0.04, segments=8, axis="Y")
        K.move(ring, y=y_pos)
        barrel = K.boolean(barrel, ring, op='UNION')

    # Muzzle sleeve: wider cylinder at the front (-Y end)
    # Offset slightly to avoid sharing a face with barrel end cap
    muzzle = K.cylinder(f"{name}_muzzle", radius=0.07, depth=0.12, segments=8, axis="Y")
    K.move(muzzle, y=-l / 2 + 0.06 - 0.005)
    barrel = K.boolean(barrel, muzzle, op='UNION')

    # Bore: hollow out the center from the muzzle end inward
    bore = K.cylinder(f"{name}_bore", radius=0.025, depth=l * 0.2, segments=8, axis="Y")
    K.move(bore, y=-l / 2 + 0.01)
    barrel = K.boolean(barrel, bore, op='DIFFERENCE')

    return barrel
