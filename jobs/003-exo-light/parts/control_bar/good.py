def build_control_bar(bp: PartSpec) -> Object:
    """Control bar across the cage front at hand height: round bar between the cage sides with two upright grips.

    Input:  bp["size"] = [0.85, 0.2, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 320 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - bar = K.cylinder(name, radius=0.025, depth=w - 0.06, segments=8, axis="X"); K.move(bar, z=-0.06)
      - side brackets: for sx in (-1, 1): K.box(name, (0.04, l, 0.12)) moved to (sx * (w / 2 - 0.02), 0, -h / 2 + 0.06); UNION
      - grips: for sx in (-1, 1): K.cylinder(name, radius=0.022, depth=0.17, segments=8, axis="Z") moved to (sx * 0.24, 0, h / 2 - 0.085); UNION   (tops at +h/2)
      - grip buttons: for sx in (-1, 1): K.box(name, (0.03, 0.03, 0.02)) moved to (sx * 0.24, -0.025, h / 2 - 0.03); UNION
    """
    w, l, h = bp["size"]

    # Main horizontal round bar
    bar = K.cylinder("cb_bar", radius=0.025, depth=w - 0.06, segments=8, axis="X")
    K.move(bar, z=-0.06)

    # Side brackets (left and right)
    for sx in (-1, 1):
        bracket = K.box(f"cb_bracket_{sx}", (0.04, l, 0.12))
        K.move(bracket, sx * (w / 2 - 0.02), 0, -h / 2 + 0.06)
        K.boolean(bar, bracket, op='UNION')

    # Upright grips (Z-axis cylinders)
    for sx in (-1, 1):
        grip = K.cylinder(f"cb_grip_{sx}", radius=0.022, depth=0.17, segments=8, axis="Z")
        K.move(grip, sx * 0.24, 0, h / 2 - 0.085)
        K.boolean(bar, grip, op='UNION')

    # Grip buttons on the grips
    for sx in (-1, 1):
        btn = K.box(f"cb_button_{sx}", (0.03, 0.03, 0.02))
        K.move(btn, sx * 0.24, -0.025, h / 2 - 0.03)
        K.boolean(bar, btn, op='UNION')

    K.center(bar)
    return bar
