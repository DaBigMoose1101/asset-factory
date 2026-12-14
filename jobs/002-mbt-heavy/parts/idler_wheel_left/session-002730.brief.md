Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `idler_wheel_left`. Implement `build_idler_wheel_left` in build.py, in place, between `# FACTORY:BEGIN idler_wheel_left` and `# FACTORY:END idler_wheel_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_idler_wheel_left(bp: PartSpec) -> Object:
    """Front idler wheel turning about X: disc with six round lightening holes, a rim lip on the outer face and a hub.

    Input:  bp["size"] = [0.5, 0.78, 0.78] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.34, segments=20, axis="X")
      - lightening holes: holes = K.ring_array(K.cylinder(name, radius=0.07, depth=0.5, segments=10, axis="X"), 6, 0.23, axis="X"); K.boolean(disc, holes)
      - rim lip on the outer face: lip = K.tube(name, radius_outer=r, radius_inner=r - 0.05, depth=0.04, segments=20, axis="X"); K.move(lip, x=0.17 + 0.01); UNION
      - hub = K.cylinder(name, radius=0.1, depth=w, segments=12, axis="X"); UNION
    """
    raise NotImplementedError("idler_wheel_left")
```
Blueprint entry: {"id": "idler_wheel_left", "size": [0.5, 0.78, 0.78], "desc": "Front idler wheel turning about X: disc with six round lightening holes, a rim lip on the outer face and a hub.", "material": "track_steel", "max_tris": 450}
Neighbours:
- this part sits against track_left (size [0.65, 7.4, 1.0])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.