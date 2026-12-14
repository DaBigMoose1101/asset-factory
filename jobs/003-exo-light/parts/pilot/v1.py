def build_pilot(bp: PartSpec) -> Object:
    """Seated pilot figure made of simple primitives: helmeted head, torso, arms reaching forward, thighs forward, shins down to the footrest.

    Input:  bp["size"] = [0.5, 0.65, 1.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zs = -h / 2 + 0.3 (seat surface); build every piece, then K.join(name, pieces) (no booleans needed)
      - pelvis = K.box(name, (0.34, 0.26, 0.16), bevel=0.03, bevel_segments=1) at (0, 0.19, zs + 0.08)
      - torso = K.box(name, (0.38, 0.22, 0.48), bevel=0.04, bevel_segments=1) at (0, 0.2, zs + 0.16 + 0.24)
      - neck = K.cylinder(name, radius=0.05, depth=0.06, segments=8, axis="Z") at (0, 0.2, zs + 0.67)
      - helmet = K.sphere(name, radius=0.12, segments=12, rings=8) at (0, 0.19, h / 2 - 0.12)   (top at +h/2)
      - visor = K.box(name, (0.16, 0.04, 0.06)) at (0, 0.08, h / 2 - 0.12)
      - upper arms: for sx in (-1, 1): K.cylinder(name, radius=0.045, depth=0.28, segments=8, axis="Z"); K.rotate(it, x_deg=-32) at (sx * 0.23, 0.125, zs + 0.5)
      - forearms: for sx in (-1, 1): K.cylinder(name, radius=0.04, depth=0.3, segments=8, axis="Y") at (sx * 0.24, -0.08, zs + 0.37)
      - hands: for sx in (-1, 1): K.box(name, (0.08, 0.1, 0.08)) at (sx * 0.24, -0.26, zs + 0.37)
      - thighs: for sx in (-1, 1): K.cylinder(name, radius=0.07, depth=0.42, segments=8, axis="Y") at (sx * 0.1, 0.0, zs + 0.07)
      - shins: for sx in (-1, 1): K.cylinder(name, radius=0.055, depth=0.24, segments=8, axis="Z") at (sx * 0.1, -0.2, -h / 2 + 0.2)
      - boots: for sx in (-1, 1): K.box(name, (0.1, 0.2, 0.08), bevel=0.02, bevel_segments=1) at (sx * 0.1, -0.225, -h / 2 + 0.04)   (soles at -h/2)
      - check K.dims against bp["size"]; nudge arm/hand/boot positions so the figure fills the bbox within 5 %
    """
    w, l, h = bp["size"]
    name = "pilot"
    zs = -h / 2 + 0.3  # seat surface Z

    pieces = []

    # --- Core body (spine) ---
    # Pelvis / seat contact area
    pelvis = K.box(f"{name}_pelvis", (0.34, 0.26, 0.16), bevel=0.03, bevel_segments=1)
    K.move(pelvis, 0, 0.19, zs + 0.08)
    pieces.append(pelvis)

    # Torso (chest/abdomen)
    torso = K.box(f"{name}_torso", (0.38, 0.22, 0.48), bevel=0.04, bevel_segments=1)
    K.move(torso, 0, 0.2, zs + 0.16 + 0.24)
    pieces.append(torso)

    # Neck
    neck = K.cylinder(f"{name}_neck", radius=0.05, depth=0.06, segments=8, axis="Z")
    K.move(neck, 0, 0.2, zs + 0.67)
    pieces.append(neck)

    # --- Head ---
    # Helmet (sphere, top at +h/2)
    helmet = K.sphere(f"{name}_helmet", radius=0.12, segments=12, rings=8)
    K.move(helmet, 0, 0.19, h / 2 - 0.12)
    pieces.append(helmet)

    # Visor (front of helmet, facing -Y)
    visor = K.box(f"{name}_visor", (0.16, 0.04, 0.06))
    K.move(visor, 0, 0.08, h / 2 - 0.12)
    pieces.append(visor)

    # --- Arms ---
    # Upper arms: cylinders along Z, tilted forward 32° about X
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        upper_arm = K.cylinder(f"{name}_upper_arm_{side}", radius=0.045, depth=0.28, segments=8, axis="Z")
        K.rotate(upper_arm, x_deg=-32)
        K.move(upper_arm, sx * 0.21, 0.125, zs + 0.5)
        pieces.append(upper_arm)

    # Forearms: cylinders along Y, reaching forward (-Y)
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        forearm = K.cylinder(f"{name}_forearm_{side}", radius=0.04, depth=0.3, segments=8, axis="Y")
        K.move(forearm, sx * 0.22, -0.08, zs + 0.37)
        pieces.append(forearm)

    # Hands: small boxes at end of forearms
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        hand = K.box(f"{name}_hand_{side}", (0.08, 0.1, 0.08))
        K.move(hand, sx * 0.22, -0.26, zs + 0.37)
        pieces.append(hand)

    # --- Legs ---
    # Thighs: cylinders along Y, extending forward from pelvis
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        thigh = K.cylinder(f"{name}_thigh_{side}", radius=0.07, depth=0.42, segments=8, axis="Y")
        K.move(thigh, sx * 0.1, 0.0, zs + 0.07)
        pieces.append(thigh)

    # Shins: cylinders along Z, extending down to footrest
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        shin = K.cylinder(f"{name}_shin_{side}", radius=0.055, depth=0.24, segments=8, axis="Z")
        K.move(shin, sx * 0.1, -0.2, -h / 2 + 0.2)
        pieces.append(shin)

    # Boots: boxes with soles at -h/2
    for sx in (-1, 1):
        side = "left" if sx == -1 else "right"
        boot = K.box(f"{name}_boot_{side}", (0.1, 0.2, 0.08), bevel=0.02, bevel_segments=1)
        K.move(boot, sx * 0.1, -0.225, -h / 2 + 0.04)
        pieces.append(boot)

    # Join everything into one object
    return K.join(name, pieces)
