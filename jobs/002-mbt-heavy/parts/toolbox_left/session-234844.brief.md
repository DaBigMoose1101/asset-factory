Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `toolbox_left`. Implement `build_toolbox_left` in build.py, in place, between `# FACTORY:BEGIN toolbox_left` and `# FACTORY:END toolbox_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_toolbox_left(bp: PartSpec) -> Object:
    """Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.4, 0.8, 0.28] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.035)); K.move(body, z=-0.0175)
      - lid = K.box(name, (w, l, 0.04), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.02); UNION   (lid overhangs 0.01 m)
      - latches on the outer +X face: for y in (-l / 4, l / 4): K.box(name, (0.02, 0.06, 0.07)) moved to (w / 2 - 0.02, y, h / 2 - 0.08); UNION
    """
    raise NotImplementedError("toolbox_left")
```
Blueprint entry: {"id": "toolbox_left", "size": [0.4, 0.8, 0.28], "desc": "Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.", "material": "armor_sand_dark", "max_tris": 200}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.