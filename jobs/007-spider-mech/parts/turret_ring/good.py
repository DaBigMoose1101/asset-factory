def build_turret_ring(bp: PartSpec) -> Object:
    """Turret race on top of the shell: wide flat drum, a narrower raised collar on top, eight bolts around the top of the drum.

    Input:  bp["size"] = [0.7, 0.7, 0.24] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.cylinder(name, radius=w / 2, depth=h * 0.55, segments=24, axis="Z"); K.move(base, z=-h / 2 + h * 0.275)   (bottom at -h/2)
      - collar = K.cylinder(name, radius=w / 2 - 0.08, depth=h * 0.5, segments=24, axis="Z"); K.move(collar, z=h / 2 - h * 0.25)   (top at +h/2)
      - bolt = K.cylinder(name, radius=0.018, depth=0.03, segments=8, axis="Z"); bolts = K.ring_array(bolt, 8, radius=w / 2 - 0.04, axis="Z"); K.move(bolts, z=-h / 2 + h * 0.55 + 0.01)
      - return K.join(name, [base, collar, bolts])
    """
    w, l, h = bp["size"]
    name = "turret_ring"

    # Wide flat base drum — spans full x/y envelope
    base = K.cylinder(f"{name}_base", radius=w / 2, depth=h * 0.55, segments=24, axis="Z")
    K.move(base, z=-h / 2 + h * 0.275)

    # Narrower raised collar on top
    collar = K.cylinder(f"{name}_collar", radius=w / 2 - 0.08, depth=h * 0.5, segments=24, axis="Z")
    K.move(collar, z=h / 2 - h * 0.25)

    # Eight bolt heads around the top of the drum
    bolt = K.cylinder(f"{name}_bolt", radius=0.018, depth=0.03, segments=8, axis="Z")
    bolts = K.ring_array(bolt, 8, radius=w / 2 - 0.04, axis="Z")
    K.move(bolts, z=-h / 2 + h * 0.55 + 0.01)

    return K.join(name, [base, collar, bolts])
