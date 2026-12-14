Job folder: 001-lt-scout. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette

Your part: `turret`. Implement `build_turret` in build.py, in place, between `# FACTORY:BEGIN turret` and `# FACTORY:END turret`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_turret(bp: PartSpec) -> Object:
    """Small flat faceted turret: plan outline with a pointed wedge front and a narrower rear bustle, sides leaning in.

    Input:  bp["size"] = [1.7, 2.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y), front is -Y:
        (-0.5*hx, -hy), (0.5*hx, -hy), (hx, -hy + 0.6), (hx, hy - 0.4), (0.8*hx, hy - 0.4), (0.8*hx, hy),
        (-0.8*hx, hy), (-0.8*hx, hy - 0.4), (-hx, hy - 0.4), (-hx, -hy + 0.6)
        -> K.profile(name, points, depth=h, axis="Z")
      - K.taper(ob, axis="Z", factor=0.75)   (roof 0.75 of the base: faceted sloped sides)
      - K.bevel_edges(ob, 0.015, segments=1)
      - K.fit(ob, bp["size"]) at the end only if the bbox drifted outside 5 %
    """
    raise NotImplementedError("turret")
```
Blueprint entry: {"id": "turret", "size": [1.7, 2.2, 0.5], "desc": "Small flat faceted turret, wider at the base than the roof, pointed wedge front.", "features": ["sides angled inward: roof is 0.75 of the base width", "front wedge: the front 0.6 m narrows in plan to 0.5 of the width at the nose", "small rear bustle: rear 0.4 m of length is 0.8 of the width"], "material": "armor_olive", "max_tris": 1000}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])
- gun_mantlet (size [0.5, 0.3, 0.35]) attaches to this part and is built separately
- commander_hatch (size [0.5, 0.5, 0.08]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.