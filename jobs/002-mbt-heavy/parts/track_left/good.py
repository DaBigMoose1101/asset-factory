def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.65, 7.4, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 2000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.08 (belt thickness); c = l / 2 - r
      - def stadium(rad: float) -> list[tuple[float, float]]: 12 segments per end; front arc (-c - rad*sin(a), rad*cos(a))
        for a in 0..pi, rear arc (c + rad*sin(a), -rad*cos(a)) for a in 0..pi   (13 points each, (y, z), no duplicates)
      - belt = K.profile(name, stadium(R), depth=w, axis="X")
      - hole = K.profile(name, stadium(R - t), depth=w * 1.5, axis="X"); K.boolean(belt, hole)   (open loop: wheels show through)
      - grousers: n = int(2 * c / 0.2) + 1
        bottom: g = K.box(name, (w, 0.07, 0.04)); K.move(g, y=-c, z=-R - 0.01); K.array(g, n, (0, 2 * c / (n - 1), 0)); UNION into belt
        top:    same with z=+R + 0.01; UNION   (grousers stick out 0.03 m, so the bbox reaches +/- h/2)
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03          # belt outer radius (grousers add the last 0.03 m)
    t = 0.08              # belt thickness
    c = l / 2 - r         # half length of the straight runs
    name = bp["id"]
    segs = 16

    # Outer stadium: two end cylinders and a middle block, overlapping shells
    outer = K.join(f"{name}_outer", [
        K.move(K.cylinder(f"{name}_ol", R, w, segments=segs, axis="X"), y=-c),
        K.move(K.cylinder(f"{name}_or", R, w, segments=segs, axis="X"), y=c),
        K.box(f"{name}_om", (w, 2 * c, 2 * R)),
    ])
    # Inner stadium cut through along X: an open loop the wheels show through
    inner = K.join(f"{name}_inner", [
        K.move(K.cylinder(f"{name}_il", R - t, w * 1.5, segments=segs, axis="X"), y=-c),
        K.move(K.cylinder(f"{name}_ir", R - t, w * 1.5, segments=segs, axis="X"), y=c),
        K.box(f"{name}_im", (w * 1.5, 2 * c, 2 * (R - t))),
    ])
    K.boolean(outer, inner, op="DIFFERENCE", solver="MANIFOLD")

    # Grouser bars on the top and bottom runs, 0.25 m apart, standing on the belt
    n = int(2 * c / 0.25) + 1
    step = 2 * c / (n - 1)
    runs = []
    for sz in (-1, 1):
        g = K.box(f"{name}_grouser", (w, 0.07, 0.03))
        K.move(g, y=-c, z=sz * (R + 0.015))
        runs.append(K.array(g, n, (0, step, 0)))

    return K.join(name, [outer] + runs)
