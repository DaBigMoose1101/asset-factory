Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `drive_sprocket_left`. Implement `build_drive_sprocket_left` in build.py, in place, between `# FACTORY:BEGIN drive_sprocket_left` and `# FACTORY:END drive_sprocket_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_drive_sprocket_left(bp: PartSpec) -> Object:
    """Front drive sprocket turning about X: disc with twelve teeth around the rim and a hub.

    Input:  bp["size"] = [0.36, 0.74, 0.74] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r - 0.07, depth=0.24, segments=16, axis="X")
      - teeth: tooth = K.box(name, (0.18, 0.09, 0.10))   (Y is the radial direction for ring_array axis "X")
        teeth = K.ring_array(tooth, 12, r - 0.045, axis="X"); K.boolean(disc, teeth, op="UNION")
      - hub = K.cylinder(name, radius=0.1, depth=w, segments=12, axis="X"); UNION
      - hub cap bolts: b = K.cylinder(name, radius=0.015, depth=0.02, segments=6, axis="X");
        b = K.ring_array(b, 5, 0.06, axis="X"); K.move(b, x=w / 2 - 0.01); UNION   (bolt heads end exactly at x = +w/2)
    """
    raise NotImplementedError("drive_sprocket_left")
```
Blueprint entry: {"id": "drive_sprocket_left", "size": [0.36, 0.74, 0.74], "desc": "Front drive sprocket turning about X: disc with twelve teeth around the rim and a hub.", "material": "track_steel", "max_tris": 600}
Neighbours:
- this part sits against track_left (size [0.5, 5.8, 0.95])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.