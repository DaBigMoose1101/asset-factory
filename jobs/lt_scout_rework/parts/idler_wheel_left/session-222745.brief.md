Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `idler_wheel_left`. Implement `build_idler_wheel_left` in build.py, in place, between `# FACTORY:BEGIN idler_wheel_left` and `# FACTORY:END idler_wheel_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_idler_wheel_left(bp: PartSpec) -> Object:
    """Rear idler wheel turning about X: disc with five round lightening holes and a hub.

    Input:  bp["size"] = [0.36, 0.74, 0.74] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, d, _ = bp["size"]; r = d / 2
      - disc = K.cylinder(name, radius=r, depth=0.26, segments=20, axis="X")
      - lightening holes: hole = K.cylinder(name, radius=0.08, depth=0.4, segments=10, axis="X");
        holes = K.ring_array(hole, 5, 0.21, axis="X"); K.boolean(disc, holes)
      - rim lip on the outer face: lip = K.tube(name, radius_outer=r, radius_inner=r - 0.05, depth=0.03, segments=20, axis="X");
        K.move(lip, x=0.13 + 0.015 - 0.01); UNION
      - hub = K.cylinder(name, radius=0.09, depth=w, segments=12, axis="X"); UNION
    """
    raise NotImplementedError("idler_wheel_left")
```
Blueprint entry: {"id": "idler_wheel_left", "size": [0.36, 0.74, 0.74], "desc": "Rear idler wheel turning about X: disc with five round lightening holes and a hub.", "material": "track_steel", "max_tris": 500}
Neighbours:
- this part sits against track_left (size [0.5, 5.8, 0.95])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.