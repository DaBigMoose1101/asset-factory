Job folder: 001-lt-scout. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette

Your part: `hull_upper`. Implement `build_hull_upper` in build.py, in place, between `# FACTORY:BEGIN hull_upper` and `# FACTORY:END hull_upper`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hull_upper(bp: PartSpec) -> Object:
    """Low upper hull deck overhanging the tracks, long shallow glacis, chamfered sides, raised engine grille.

    Input:  bp["size"] = [2.8, 5.8, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2; zt = hz - 0.06 (deck top; the grille adds the last 0.06)
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.1), (-hy + 1.4, zt), (hy, zt), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (glacis: front 1.4 m slopes down to 0.1 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(size=(0.212, l * 1.2, 0.212)), K.rotate(y_deg=45),
        K.move(x=sx * w / 2, z=zt), K.boolean(body, cutter)   (removes a 0.15 m chamfer along each top side edge)
      - engine grille: K.box(size=(1.4, 1.2, 0.08)) moved to (0, hy - 0.8, zt + 0.02) so its top is at hz;
        K.boolean(body, grille, op="UNION")
    """
    raise NotImplementedError("hull_upper")
```
Blueprint entry: {"id": "hull_upper", "size": [2.8, 5.8, 0.4], "desc": "Low upper hull deck overhanging the tracks, with a long shallow glacis.", "features": ["upper glacis: front 1.4 m of length slopes from full height down to 0.1 m at the nose", "sides chamfered: top edge inset 0.15 m from each side", "raised engine grille block at the rear: 1.4 m wide, 1.2 m long, 0.06 m tall, set into the top"], "material": "armor_olive", "max_tris": 900}
Neighbours:
- this part sits against hull_lower (size [2.0, 5.6, 0.75])
- turret (size [1.7, 2.2, 0.5]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.