Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `track_left`. Implement `build_track_left` in build.py, in place, between `# FACTORY:BEGIN track_left` and `# FACTORY:END track_left`.
Current code (it already exists; improve it rather than starting over unless it is hopeless):
```python
def build_track_left(bp: PartSpec) -> Object:
    """Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.

    Input:  bp["size"] = [0.5, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; R = r - 0.03 (belt outer radius); t = 0.07 (belt thickness); c = l / 2 - r
      - stadium(rad): 12 segments per end; front arc (-c - rad*sin(a), rad*cos(a)) for a in 0..pi,
        rear arc (c + rad*sin(a), -rad*cos(a)) for a in 0..pi   (13 points each, (y, z), no duplicates)
      - belt = K.profile(name, stadium(R), depth=w, axis="X")
      - hole = K.profile(name, stadium(R - t), depth=w * 1.5, axis="X"); K.boolean(belt, hole)   (open loop: wheels show through)
      - grousers: n = int(2 * c / 0.16) + 1
        bottom: g = K.box(name, (w, 0.06, 0.04)); K.move(g, y=-c, z=-R - 0.01); K.array(g, n, (0, 2 * c / (n - 1), 0)); UNION into belt
        top:    same with z=+R + 0.01; UNION   (grousers stick out 0.03 m, so the bbox reaches +/- h/2)
    """
    w, l, h = bp["size"]
    r = h / 2
    R = r - 0.03       # belt outer radius
    t = 0.07           # belt thickness
    c = l / 2 - r      # half straight section length

    name = bp["id"]

    def stadium(rad: float, segments: int = 12) -> list[tuple[float, float]]:
        """Generate a closed stadium outline in (y, z) with given radius."""
        pts = []
        # Front arc: top to bottom (13 points, a=0..pi)
        for i in range(segments + 1):
            a = math.pi * i / segments
            pts.append((-c - rad * math.sin(a), rad * math.cos(a)))
        # Bottom straight: front to rear (11 intermediate points)
        for i in range(1, segments):
            y = -c + (2 * c) * i / segments
            pts.append((y, -rad))
        # Rear arc: bottom to top (13 points, a=0..pi)
        for i in range(segments + 1):
            a = math.pi * i / segments
            pts.append((c + rad * math.sin(a), -rad * math.cos(a)))
        # Top straight: rear to front (11 intermediate points)
        for i in range(1, segments):
            y = c - (2 * c) * i / segments
            pts.append((y, rad))
        return pts

    # --- Belt body (outer stadium profile) ---
    belt = K.profile(name + "_belt", stadium(R), depth=w, axis="X")

    # --- Through hole (inner stadium profile) ---
    hole = K.profile(name + "_hole", stadium(R - t), depth=w * 1.5, axis="X")
    K.boolean(belt, hole)

    # --- Grouser bars ---
    n = int(2 * c / 0.16) + 1
    spacing = 2 * c / (n - 1)

    # Bottom grousers
    g = K.box(name + "_grouser", (w, 0.06, 0.04))
    K.move(g, y=-c, z=-R - 0.01)
    g = K.array(g, n, (0, spacing, 0))
    belt = K.boolean(belt, g, op="UNION")

    # Top grousers
    g = K.box(name + "_grouser_top", (w, 0.06, 0.04))
    K.move(g, y=-c, z=R + 0.01)
    g = K.array(g, n, (0, spacing, 0))
    belt = K.boolean(belt, g, op="UNION")

    return belt
```
Blueprint entry: {"id": "track_left", "size": [0.5, 5.8, 0.95], "desc": "Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.", "material": "track_steel", "max_tris": 1400}
Neighbours:
- this part sits against hull_lower (size [2.0, 5.6, 0.75])
- road_wheel_left (size [0.36, 0.56, 0.56]) attaches to this part and is built separately
- drive_sprocket_left (size [0.36, 0.74, 0.74]) attaches to this part and is built separately
- idler_wheel_left (size [0.36, 0.74, 0.74]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.