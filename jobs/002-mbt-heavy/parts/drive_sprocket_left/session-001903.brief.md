Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `drive_sprocket_left`. Implement `build_drive_sprocket_left` in build.py, in place, between `# FACTORY:BEGIN drive_sprocket_left` and `# FACTORY:END drive_sprocket_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_drive_sprocket_left(bp: PartSpec) -> Object:
    """Rear drive sprocket turning about X: two toothed rings with a gap between them and a hub.

    Input:  bp["size"] = [0.5, 0.78, 0.78] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - for sx in (-1, 1): ring = K.cylinder(name, radius=r - 0.08, depth=0.12, segments=16, axis="X"); K.move(ring, x=sx * 0.12)
        teeth = K.ring_array(K.box(name, (0.12, 0.1, 0.1)), 13, r - 0.05, axis="X"); K.move(teeth, x=sx * 0.12); UNION teeth into ring
        (Y is the radial direction for ring_array axis "X"; the tooth tips reach radius r)
      - hub = K.cylinder(name, radius=0.12, depth=w, segments=12, axis="X"); UNION both rings into the hub
    """
    raise NotImplementedError("drive_sprocket_left")
```
Blueprint entry: {"id": "drive_sprocket_left", "size": [0.5, 0.78, 0.78], "desc": "Rear drive sprocket turning about X: two toothed rings with a gap between them and a hub.", "material": "track_steel", "max_tris": 600}
Neighbours:
- this part sits against track_left (size [0.65, 7.4, 1.0])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.