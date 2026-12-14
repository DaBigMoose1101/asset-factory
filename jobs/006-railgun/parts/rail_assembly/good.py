def build_rail_assembly(bp: PartSpec) -> Object:
    """Twin exposed rails along Y: a top and a bottom rail bar with a square gap between them, held by four insulator plates on each side with lightening slots.

    Input:  bp["size"] = [0.08, 0.5, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03 (square bore between the rails)
      - rails: for sz in (-1, 1): r = K.box(name, (0.04, l, (h - gap) / 2 - 0.01), bevel=0.003, bevel_segments=1); K.move(r, z=sz * (gap / 2 + ((h - gap) / 2 - 0.01) / 2)); join them
      - insulator plates on both sides: for sx in (-1, 1) and i in range(4): p = K.box(name, (0.02, 0.08, h)); K.move(p, x=sx * (w / 2 - 0.01), y=-l / 2 + 0.06 + i * (l - 0.12) / 3)
        slot: K.box(name, (0.04, 0.04, 0.03)) at the same (x, y), z=0; DIFFERENCE from the plate; UNION the plate into the rails
        (plates reach x = +/- w/2 and z = +/- h/2; they leave the bore gap open)
    """
    w, l, h = bp["size"]
    gap = 0.03

    # Rail dimensions
    rail_thickness = (h - gap) / 2 - 0.01
    rail_z = gap / 2 + rail_thickness / 2

    # Build top and bottom rails
    rails = []
    for sz in (-1, 1):
        r = K.box(f"rail_{sz:+d}", (0.04, l, rail_thickness), bevel=0.003, bevel_segments=1)
        K.move(r, z=sz * rail_z)
        rails.append(r)

    # Build insulator plates with lightening slots
    plate_x = w / 2 - 0.01
    plate_y_positions = [-l / 2 + 0.06 + i * (l - 0.12) / 3 for i in range(4)]

    all_parts = list(rails)
    for sx in (-1, 1):
        for y_pos in plate_y_positions:
            # Create insulator plate
            plate = K.box(f"plate_{sx:+d}_{y_pos:.3f}", (0.02, 0.08, h))
            K.move(plate, x=sx * plate_x, y=y_pos)

            # Create lightening slot cutter (centered on plate at z=0)
            slot = K.box(f"slot_{sx:+d}_{y_pos:.3f}", (0.04, 0.04, 0.03))
            K.move(slot, x=sx * plate_x, y=y_pos, z=0.0)

            # Cut slot from plate
            plate = K.boolean(plate, slot, op='DIFFERENCE', solver='EXACT')

            # Add plate to parts list
            all_parts.append(plate)

    # Join everything into one object
    return K.join("rail_assembly", all_parts)
