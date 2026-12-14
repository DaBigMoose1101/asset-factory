Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `hull_upper`. Implement `build_hull_upper` in build.py, in place, between `# FACTORY:BEGIN hull_upper` and `# FACTORY:END hull_upper`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hull_upper(bp: PartSpec) -> Object:
    """Low upper hull deck overhanging the tracks, long shallow glacis, chamfered top side edges.

    Input:  bp["size"] = [2.8, 5.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.1), (-hy + 1.4, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (glacis: front 1.4 m slopes down to 0.1 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    raise NotImplementedError("hull_upper")
```
Blueprint entry: {"id": "hull_upper", "size": [2.8, 5.8, 0.4], "desc": "Low upper hull deck overhanging the tracks, long shallow glacis, chamfered top side edges.", "material": "armor_olive", "max_tris": 600}
Neighbours:
- this part sits against hull_lower (size [2.0, 5.6, 0.75])
- engine_grille (size [1.4, 1.3, 0.06]) attaches to this part and is built separately
- exhaust_left (size [0.4, 0.2, 0.25]) attaches to this part and is built separately
- tow_hook (size [0.12, 0.14, 0.16]) attaches to this part and is built separately
- side_skirt_left (size [0.06, 4.6, 0.55]) attaches to this part and is built separately
- headlight_left (size [0.2, 0.12, 0.14]) attaches to this part and is built separately
- toolbox_left (size [0.3, 0.8, 0.2]) attaches to this part and is built separately
- driver_hatch (size [0.6, 0.7, 0.12]) attaches to this part and is built separately
- turret (size [1.7, 2.2, 0.5]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.