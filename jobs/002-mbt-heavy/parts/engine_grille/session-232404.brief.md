Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `engine_grille`. Implement `build_engine_grille` in build.py, in place, between `# FACTORY:BEGIN engine_grille` and `# FACTORY:END engine_grille`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_engine_grille(bp: PartSpec) -> Object:
    """Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.

    Input:  bp["size"] = [1.1, 0.7, 0.05] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.02)); K.move(plate, z=-h / 2 + 0.01)
      - rim: two bars (w, 0.04, h) at y = +/-(l/2 - 0.02) and two bars (0.04, l, h) at x = +/-(w/2 - 0.02); UNION each into plate
      - slats: s = K.box(name, (w - 0.08, 0.07, 0.012)); K.rotate(s, x_deg=30); K.move(s, y=-l / 2 + 0.08, z=0.0);
        K.array(s, 8, (0, (l - 0.16) / 7, 0)); UNION into plate   (slats stay inside the rim height)
    """
    raise NotImplementedError("engine_grille")
```
Blueprint entry: {"id": "engine_grille", "size": [1.1, 0.7, 0.05], "desc": "Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.", "material": "armor_sand_dark", "max_tris": 400}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.