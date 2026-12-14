Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `track_left`. Implement `build_track_left` in build.py, in place, between `# FACTORY:BEGIN track_left` and `# FACTORY:END track_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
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
    raise NotImplementedError("track_left")
```
Blueprint entry: {"id": "track_left", "size": [0.65, 7.4, 1.0], "desc": "Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.", "material": "track_steel", "max_tris": 2000}
Neighbours:
- this part sits against hull_lower (size [2.4, 7.2, 0.85])
- road_wheel_left (size [0.5, 0.66, 0.66]) attaches to this part and is built separately
- drive_sprocket_left (size [0.5, 0.78, 0.78]) attaches to this part and is built separately
- idler_wheel_left (size [0.5, 0.78, 0.78]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.