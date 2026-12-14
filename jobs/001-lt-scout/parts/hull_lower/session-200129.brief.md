Job folder: 001-lt-scout. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette

Your part: `hull_lower`. Implement `build_hull_lower` in build.py, in place, between `# FACTORY:BEGIN hull_lower` and `# FACTORY:END hull_lower`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hull_lower(bp: PartSpec) -> Object:
    """Lower hull tub between the tracks: one side-profile extrusion across the full width.

    Input:  bp["size"] = [2, 5.6, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.2, -hz), (-hy + 0.6, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
      - K.assign(ob, K.material("armor_olive")) is done by the runner; skip it
    """
    raise NotImplementedError("hull_lower")
```
Blueprint entry: {"id": "hull_lower", "size": [2.0, 5.6, 0.75], "desc": "Lower hull tub between the tracks, a side-profile extrusion across the full width.", "features": ["front lower plate: the bottom edge is 0.6 m behind the top front edge (about 40 degrees)", "rear plate: the bottom edge is 0.2 m in front of the top rear edge", "flat bottom and flat sides"], "material": "armor_olive", "max_tris": 500}
Neighbours:
- hull_upper (size [2.8, 5.8, 0.4]) attaches to this part and is built separately
- track_left (size [0.6, 5.8, 0.95]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.