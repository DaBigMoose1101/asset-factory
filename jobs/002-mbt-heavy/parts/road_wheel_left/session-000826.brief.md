Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `road_wheel_left`. Implement `build_road_wheel_left` in build.py, in place, between `# FACTORY:BEGIN road_wheel_left` and `# FACTORY:END road_wheel_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_road_wheel_left(bp: PartSpec) -> Object:
    """Paired road wheel turning about X: two discs with a gap between them, a hub through both, a dished outer face with six bolts.

    Input:  bp["size"] = [0.5, 0.66, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 280 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - two discs: for sx in (-1, 1): disc = K.cylinder(name, radius=r, depth=0.18, segments=16, axis="X"); K.move(disc, x=sx * 0.13)
        (discs span x 0.04..0.22 and -0.22..-0.04: an 0.08 m gap between them); join the two with K.join
      - dish in the outer (+X) face: cut = K.cylinder(name, radius=r - 0.09, depth=0.05, segments=16, axis="X"); K.move(cut, x=0.22); K.boolean(wheel, cut)
      - hub = K.cylinder(name, radius=0.09, depth=w, segments=12, axis="X"); K.boolean(wheel, hub, op="UNION")   (spans the full width, ties the discs together)
      - bolts: b = K.cylinder(name, radius=0.015, depth=0.03, segments=6, axis="X"); b = K.ring_array(b, 6, 0.15, axis="X");
        K.move(b, x=0.21); UNION   (bolts stand on the dish floor)
    """
    raise NotImplementedError("road_wheel_left")
```
Blueprint entry: {"id": "road_wheel_left", "size": [0.5, 0.66, 0.66], "desc": "Paired road wheel turning about X: two discs with a gap between them, a hub through both, a dished outer face with six bolts.", "material": "track_steel", "max_tris": 280}
Neighbours:
- this part sits against track_left (size [0.65, 7.4, 1.0])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.