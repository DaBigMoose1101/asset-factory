Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `chin_guns`. Implement `build_chin_guns` in build.py, in place, between `# FACTORY:BEGIN chin_guns` and `# FACTORY:END chin_guns`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_chin_guns(bp: PartSpec) -> Object:
    """Twin guns along Y, muzzles toward -Y: receiver block at the rear, two barrels side by side, muzzle sleeves.

    Input:  bp["size"] = [0.4, 1.2, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - receiver = K.box(name, (w, 0.35, h), bevel=0.02, bevel_segments=1); K.move(receiver, y=l / 2 - 0.175)
      - barrels: for x in (-0.12, 0.12): K.cylinder(name, radius=0.04, depth=l - 0.1, segments=10, axis="Y") moved to (x, -0.05, 0); UNION
      - muzzle sleeves: for x in (-0.12, 0.12): K.cylinder(name, radius=0.055, depth=0.15, segments=10, axis="Y") moved to (x, -l / 2 + 0.075, 0); UNION   (front at -l/2)
    """
    raise NotImplementedError("chin_guns")
```
Blueprint entry: {"id": "chin_guns", "size": [0.4, 1.2, 0.2], "desc": "Twin guns along Y, muzzles toward -Y: receiver block at the rear, two barrels side by side, muzzle sleeves.", "material": "engine_dark", "max_tris": 400}
Neighbours:
- this part sits against chin_turret (size [0.7, 0.7, 0.5])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.