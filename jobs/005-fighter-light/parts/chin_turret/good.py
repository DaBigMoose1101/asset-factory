def build_chin_turret(bp: PartSpec) -> Object:
    """Ball chin turret: sphere cut flat on top with a mounting ring, a gun embrasure slot on its front (-Y).

    Input:  bp["size"] = [0.7, 0.7, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = w / 2
      - ball = K.sphere(name, radius=r, segments=16, rings=8); K.move(ball, z=0.1)   (spans -0.25..0.45)
      - flat top: cut = K.box(name, (w * 1.5, l * 1.5, 0.4)); K.move(cut, z=h / 2 + 0.2); K.boolean(ball, cut)   (top at +h/2)
      - mounting ring = K.cylinder(name, radius=r - 0.05, depth=0.06, segments=16, axis="Z"); K.move(it, z=h / 2 - 0.03); UNION
      - embrasure: cut = K.box(name, (0.3, 0.2, 0.1)); K.move(cut, y=-r, z=-0.05); K.boolean(ball, cut)
    """
    w, l, h = bp["size"]
    r = w / 2

    # --- Ball sphere (centered at z=0.1, spans z=-0.25..0.45) ---
    ball = K.sphere("chin_turret_ball", radius=r, segments=16, rings=8)
    K.move(ball, z=0.1)

    # --- Flat top cut: box above z=0.25 (h/2), removes top of sphere ---
    cut_top = K.box("chin_turret_cut_top", (w * 1.5, l * 1.5, 0.4))
    K.move(cut_top, z=h / 2 + 0.2)
    K.boolean(ball, cut_top)

    # --- Mounting ring: cylinder at flat top, UNION into ball ---
    mount_ring = K.cylinder("chin_turret_ring", radius=r - 0.05, depth=0.06, segments=16, axis="Z")
    K.move(mount_ring, z=h / 2 - 0.03)
    K.boolean(ball, mount_ring, op='UNION')

    # --- Embrasure slot: box cut into front (-Y) of turret ---
    embrasure_cut = K.box("chin_turret_embrasure", (0.3, 0.2, 0.1))
    K.move(embrasure_cut, y=-r, z=-0.05)
    K.boolean(ball, embrasure_cut)

    # Join all into one object and return
    return K.join("chin_turret", [ball])
