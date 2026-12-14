Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `road_wheel_left`. Implement `build_road_wheel_left` in build.py, in place, between `# FACTORY:BEGIN road_wheel_left` and `# FACTORY:END road_wheel_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_road_wheel_left(bp: PartSpec) -> Object:
    """Road wheel turning about X: disc with a dished outer face, a hub through it and six bolts in the dish.

    Input:  bp["size"] = [0.36, 0.56, 0.56] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.30, segments=16, axis="X")
      - dish in the outer (+X) face: cut = K.cylinder(name, radius=r - 0.08, depth=0.06, segments=16, axis="X");
        K.move(cut, x=0.15); K.boolean(disc, cut)   (0.03 m deep)
      - hub = K.cylinder(name, radius=0.08, depth=w, segments=12, axis="X"); UNION   (sticks out 0.03 m on each side)
      - bolts: b = K.cylinder(name, radius=0.015, depth=0.03, segments=6, axis="X");
        b = K.ring_array(b, 6, 0.13, axis="X"); K.move(b, x=0.13); UNION   (bolts stand on the dish floor)
    """
    raise NotImplementedError("road_wheel_left")
```
Blueprint entry: {"id": "road_wheel_left", "size": [0.36, 0.56, 0.56], "desc": "Road wheel turning about X: disc with a dished outer face, a hub through it and six bolts in the dish.", "material": "track_steel", "max_tris": 400}
Neighbours:
- this part sits against track_left (size [0.5, 5.8, 0.95])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.