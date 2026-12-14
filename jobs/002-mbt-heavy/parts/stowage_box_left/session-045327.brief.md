Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `stowage_box_left`. Implement `build_stowage_box_left` in build.py, in place, between `# FACTORY:BEGIN stowage_box_left` and `# FACTORY:END stowage_box_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_stowage_box_left(bp: PartSpec) -> Object:
    """Turret side stowage box: body with an overhanging lid, three vertical ribs and two latches on its outer (+X) face.

    Input:  bp["size"] = [0.35, 1.4, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.02, l - 0.02, h - 0.04)); K.move(body, x=-0.01, z=-0.02)
      - lid = K.box(name, (w, l, 0.04), bevel=0.008, bevel_segments=1); K.move(lid, z=h / 2 - 0.02); UNION
      - ribs on the outer +X face: for y in (-0.45, 0.0, 0.45): K.box(name, (0.02, 0.05, h - 0.06)) moved to (w / 2 - 0.02, y, -0.03); UNION
      - latches: for y in (-0.22, 0.22): K.box(name, (0.02, 0.06, 0.07)) moved to (w / 2 - 0.02, y, h / 2 - 0.09); UNION
    """
    raise NotImplementedError("stowage_box_left")
```
Blueprint entry: {"id": "stowage_box_left", "size": [0.35, 1.4, 0.45], "desc": "Turret side stowage box: body with an overhanging lid, three vertical ribs and two latches on its outer (+X) face.", "material": "armor_sand_dark", "max_tris": 250}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.