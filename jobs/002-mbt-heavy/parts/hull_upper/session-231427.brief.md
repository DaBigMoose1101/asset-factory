Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `hull_upper`. Implement `build_hull_upper` in build.py, in place, between `# FACTORY:BEGIN hull_upper` and `# FACTORY:END hull_upper`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hull_upper(bp: PartSpec) -> Object:
    """Upper hull deck overhanging the tracks: long heavy shallow glacis, chamfered top side edges, two shallow panel grooves on the engine deck.

    Input:  bp["size"] = [3.7, 7.6, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 800 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, -hz + 0.08), (-hy + 2.2, hz), (hy, hz), (hy, -hz)
        -> K.profile(name, points, depth=w, axis="X")   (heavy glacis: front 2.2 m slopes down to 0.08 m at the nose)
      - side chamfers: for sx in (-1, 1): cutter K.box(name, (0.212, l * 1.2, 0.212)); K.rotate(cutter, y_deg=45);
        K.move(cutter, x=sx * w / 2, z=hz); K.boolean(body, cutter)   (0.15 m chamfer along each top side edge)
      - deck panel grooves: for y in (1.6, 2.7): g = K.box(name, (w * 0.6, 0.03, 0.04)); K.move(g, y=y, z=hz); K.boolean(body, g)
      - K.bevel_edges(body, 0.015, segments=1)
    """
    raise NotImplementedError("hull_upper")
```
Blueprint entry: {"id": "hull_upper", "size": [3.7, 7.6, 0.45], "desc": "Upper hull deck overhanging the tracks: long heavy shallow glacis, chamfered top side edges, two shallow panel grooves on the engine deck.", "material": "armor_sand", "max_tris": 800}
Neighbours:
- this part sits against hull_lower (size [2.4, 7.2, 0.85])
- engine_grille (size [1.1, 0.7, 0.05]) attaches to this part and is built separately
- rear_exhaust (size [2.0, 0.12, 0.35]) attaches to this part and is built separately
- tow_hook (size [0.14, 0.16, 0.18]) attaches to this part and is built separately
- headlight_left (size [0.25, 0.14, 0.16]) attaches to this part and is built separately
- driver_hatch (size [0.7, 0.6, 0.1]) attaches to this part and is built separately
- side_skirt_left (size [0.1, 6.8, 0.75]) attaches to this part and is built separately
- toolbox_left (size [0.4, 0.8, 0.28]) attaches to this part and is built separately
- turret_body (size [3.0, 3.0, 0.7]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.