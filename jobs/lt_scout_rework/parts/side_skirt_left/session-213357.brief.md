Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `side_skirt_left`. Implement `build_side_skirt_left` in build.py, in place, between `# FACTORY:BEGIN side_skirt_left` and `# FACTORY:END side_skirt_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_side_skirt_left(bp: PartSpec) -> Object:
    """Side skirt hanging over the upper track run: top mounting rail and four armour panels with small gaps.

    Input:  bp["size"] = [0.06, 4.6, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03; pl = (l - 3 * gap) / 4   (panel length)
      - rail = K.box(name, (w, l, 0.08)); K.move(rail, z=h / 2 - 0.04)
      - for i in range(4): panel K.box(name, (w, pl, h - 0.07), bevel=0.01, bevel_segments=1),
        K.move(panel, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.035); UNION into rail   (panels overlap the rail by 0.01 m)
      - front lower corner: cutter K.box(name, (w * 2, 0.4, 0.4)); K.rotate(cutter, x_deg=45);
        K.move(cutter, y=-l / 2, z=-h / 2); K.boolean(rail, cutter)
    """
    raise NotImplementedError("side_skirt_left")
```
Blueprint entry: {"id": "side_skirt_left", "size": [0.06, 4.6, 0.55], "desc": "Side skirt hanging over the upper track run: top mounting rail and four armour panels with small gaps.", "material": "armor_dark", "max_tris": 300}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.