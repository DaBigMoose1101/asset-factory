Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `toolbox_left`. Implement `build_toolbox_left` in build.py, in place, between `# FACTORY:BEGIN toolbox_left` and `# FACTORY:END toolbox_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_toolbox_left(bp: PartSpec) -> Object:
    """Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.3, 0.8, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.03)); K.move(body, z=-0.015)
      - lid = K.box(name, (w, l, 0.035), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.0175); UNION   (lid overhangs 0.01 m)
      - latches on the outer +X face: for y in (-l / 4, l / 4): K.box(name, (0.02, 0.05, 0.06)) moved to (w / 2 - 0.02, y, h / 2 - 0.07); UNION
    """
    raise NotImplementedError("toolbox_left")
```
Blueprint entry: {"id": "toolbox_left", "size": [0.3, 0.8, 0.2], "desc": "Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.", "material": "armor_dark", "max_tris": 150}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.