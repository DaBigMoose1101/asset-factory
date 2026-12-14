Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `wingtip_cannon_left`. Implement `build_wingtip_cannon_left` in build.py, in place, between `# FACTORY:BEGIN wingtip_cannon_left` and `# FACTORY:END wingtip_cannon_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_wingtip_cannon_left(bp: PartSpec) -> Object:
    """Wingtip cannon along Y, muzzle toward -Y: rear housing, long barrel, three cooling rings and a muzzle sleeve.

    Input:  bp["size"] = [0.25, 1.6, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 480 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - barrel = K.cylinder(name, radius=0.05, depth=l, segments=12, axis="Y")
      - housing = K.box(name, (w, 0.7, h), bevel=0.03, bevel_segments=1); K.move(it, y=l / 2 - 0.35); UNION
      - cooling rings: for y in (-0.5, -0.3, -0.1): K.cylinder(name, radius=0.065, depth=0.03, segments=12, axis="Y") at y; UNION
      - muzzle sleeve = K.cylinder(name, radius=0.07, depth=0.12, segments=12, axis="Y"); K.move(it, y=-l / 2 + 0.06); UNION
      - bore: K.cylinder(name, radius=0.025, depth=0.3, segments=8, axis="Y") at y=-l / 2; DIFFERENCE
    """
    raise NotImplementedError("wingtip_cannon_left")
```
Blueprint entry: {"id": "wingtip_cannon_left", "size": [0.25, 1.6, 0.25], "desc": "Wingtip cannon along Y, muzzle toward -Y: rear housing, long barrel, three cooling rings and a muzzle sleeve.", "material": "hull_grey", "max_tris": 480}
Neighbours:
- this part sits against wing_left (size [4.2, 3.6, 0.25])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.