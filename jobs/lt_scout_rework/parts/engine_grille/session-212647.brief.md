Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `engine_grille`. Implement `build_engine_grille` in build.py, in place, between `# FACTORY:BEGIN engine_grille` and `# FACTORY:END engine_grille`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_engine_grille(bp: PartSpec) -> Object:
    """Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.

    Input:  bp["size"] = [1.4, 1.3, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.02)); K.move(plate, z=-h / 2 + 0.01)
      - rim: four bars of height h, 0.04 wide, along the four edges (two of (w, 0.04, h) at y = +/-(l/2 - 0.02),
        two of (0.04, l, h) at x = +/-(w/2 - 0.02)); UNION each into plate
      - slats: s = K.box(name, (w - 0.08, 0.09, 0.015)); K.rotate(s, x_deg=30); K.move(s, y=-l/2 + 0.1, z=0.0);
        K.array(s, 10, (0, (l - 0.2) / 9, 0)); UNION into plate   (slats stay inside the rim height)
    """
    raise NotImplementedError("engine_grille")
```
Blueprint entry: {"id": "engine_grille", "size": [1.4, 1.3, 0.06], "desc": "Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.", "material": "armor_dark", "max_tris": 500}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.