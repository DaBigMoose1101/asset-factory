Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `hull_lower`. Implement `build_hull_lower` in build.py, in place, between `# FACTORY:BEGIN hull_lower` and `# FACTORY:END hull_lower`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hull_lower(bp: PartSpec) -> Object:
    """Lower hull tub between the tracks, a side-profile extrusion across the full width.

    Input:  bp["size"] = [2.4, 7.2, 0.85] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy, hz), (hy - 0.25, -hz), (-hy + 0.7, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (lower front plate ~40 deg, rear plate slight)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    raise NotImplementedError("hull_lower")
```
Blueprint entry: {"id": "hull_lower", "size": [2.4, 7.2, 0.85], "desc": "Lower hull tub between the tracks, a side-profile extrusion across the full width.", "material": "armor_sand", "max_tris": 300}
Neighbours:
- hull_upper (size [3.7, 7.6, 0.45]) attaches to this part and is built separately
- track_left (size [0.65, 7.4, 1.0]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.