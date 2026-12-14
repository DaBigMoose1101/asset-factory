Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `side_skirt_left`. Implement `build_side_skirt_left` in build.py, in place, between `# FACTORY:BEGIN side_skirt_left` and `# FACTORY:END side_skirt_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_side_skirt_left(bp: PartSpec) -> Object:
    """Heavy side skirt over the upper track run: top mounting rail with bolt heads and six armour panels with small gaps.

    Input:  bp["size"] = [0.1, 6.8, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03; pl = (l - 5 * gap) / 6   (panel length)
      - rail = K.box(name, (w, l, 0.1)); K.move(rail, z=h / 2 - 0.05)
      - for i in range(6): panel K.box(name, (w - 0.02, pl, h - 0.09), bevel=0.01, bevel_segments=1),
        K.move(panel, x=-0.01, y=-l / 2 + pl / 2 + i * (pl + gap), z=-0.045); UNION into rail   (panels overlap the rail by 0.01 m)
      - front lower corner: cutter K.box(name, (w * 2, 0.5, 0.5)); K.rotate(cutter, x_deg=45); K.move(cutter, y=-l / 2, z=-h / 2); K.boolean(rail, cutter)
      - bolt heads on the rail's outer (+X) face: b = K.cylinder(name, radius=0.025, depth=0.02, segments=6, axis="X");
        K.move(b, x=w / 2 - 0.01, y=-l / 2 + 0.3, z=h / 2 - 0.05); K.array(b, 12, (0, (l - 0.6) / 11, 0)); UNION   (heads end at x = +w/2)
    """
    raise NotImplementedError("side_skirt_left")
```
Blueprint entry: {"id": "side_skirt_left", "size": [0.1, 6.8, 0.75], "desc": "Heavy side skirt over the upper track run: top mounting rail with bolt heads and six armour panels with small gaps.", "material": "armor_sand_dark", "max_tris": 450}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.