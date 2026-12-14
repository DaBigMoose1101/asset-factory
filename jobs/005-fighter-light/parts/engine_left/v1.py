def build_engine_left(bp: PartSpec) -> Object:
    """Engine nacelle along Y: round body with a recessed intake and intake spike at the front (-Y), two raised bands, and a mounting pylon on its inner (-X) side.

    Input:  bp["size"] = [1.3, 3.7, 1.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2   (the fuselage is on the -X side)
      - body = K.cylinder(name, radius=0.6, depth=l, segments=20, axis="Y"); K.move(body, x=0.05)
      - intake recess: cut = K.cylinder(name, radius=0.45, depth=0.6, segments=20, axis="Y"); K.move(cut, x=0.05, y=-hy); K.boolean(body, cut)
      - intake spike: s = K.cone(name, radius_bottom=0.28, radius_top=0.0, depth=0.5, segments=16, axis="Y"); K.rotate(s, z_deg=180) (tip toward -Y);
        K.move(s, x=0.05, y=-hy + 0.3); UNION
      - raised bands: for y in (-hy + 0.08, 0.6): K.cylinder(name, radius=0.6 + 0.03, depth=0.08, segments=20, axis="Y") moved to (0.05, y, 0); UNION
      - pylon on the inner side: p = K.box(name, (0.3, l * 0.7, 0.3), bevel=0.02, bevel_segments=1); K.move(p, x=-w / 2 + 0.15, z=0.2); UNION
      - check K.dims: x must span w (pylon at -w/2, bands at +0.68)
    """
    w, l, h = bp["size"]
    hy = l / 2.0

    # ── Main body cylinder ──────────────────────────────────────────────
    body = K.cylinder("engine_left_body", radius=0.6, depth=l, segments=20, axis="Y")
    K.move(body, x=0.05)

    # ── Intake recess: cylinder cut into the front (-Y) face ────────────
    cut = K.cylinder("engine_left_intake_cut", radius=0.45, depth=0.6, segments=20, axis="Y")
    K.move(cut, x=0.05, y=-hy)
    K.boolean(body, cut, op='DIFFERENCE')

    # ── Intake spike: cone with tip pointing toward -Y ──────────────────
    spike = K.cone("engine_left_spike", radius_bottom=0.28, radius_top=0.0, depth=0.5, segments=16, axis="Y")
    K.rotate(spike, z_deg=180)  # tip now faces -Y
    K.move(spike, x=0.05, y=-hy + 0.3)
    K.boolean(body, spike, op='UNION')

    # ── Raised bands (two rings on the body surface) ────────────────────
    for y_pos in (-hy + 0.08, 0.6):
        band = K.cylinder(f"engine_left_band_{y_pos:.2f}", radius=0.63, depth=0.08, segments=20, axis="Y")
        K.move(band, x=0.05, y=y_pos)
        K.boolean(body, band, op='UNION')

    # ── Mounting pylon on the inner (-X) side ───────────────────────────
    pylon = K.box("engine_left_pylon", (0.3, l * 0.7, 0.3), bevel=0.02, bevel_segments=1)
    K.move(pylon, x=-w / 2.0 + 0.15, z=0.2)
    K.boolean(body, pylon, op='UNION')

    # ── Verify bounding box ─────────────────────────────────────────────
    dims = K.dims(body)
    assert abs(dims[0] - w) < w * 0.05, f"X dim {dims[0]} != {w}"
    assert abs(dims[1] - l) < l * 0.05, f"Y dim {dims[1]} != {l}"
    assert abs(dims[2] - h) < h * 0.05, f"Z dim {dims[2]} != {h}"

    return body
