Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `dorsal_spine`. Implement `build_dorsal_spine` in build.py, in place, between `# FACTORY:BEGIN dorsal_spine` and `# FACTORY:END dorsal_spine`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_dorsal_spine(bp: PartSpec) -> Object:
    """Dorsal spine behind the canopy: low wedge-ended fairing with a half-sunk sensor dome near the front and a thin antenna blade near the rear.

    Input:  bp["size"] = [0.5, 4.5, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2; hb = h - 0.15 (fairing height; the antenna blade adds the rest)
      - side outline (y, z) with z measured from the bottom -h/2: (-hy, -h/2), (-hy + 0.8, -h/2 + hb), (hy - 0.5, -h/2 + hb), (hy, -h/2)
        -> fairing = K.profile(name, points, depth=w * 0.8, axis="X")
      - sensor dome = K.sphere(name, radius=0.12, segments=12, rings=8); K.move(it, y=-hy + 1.2, z=-h / 2 + hb); UNION   (half sunk)
      - antenna blade = K.box(name, (0.03, 0.4, 0.17)); K.move(it, y=hy - 0.8, z=h / 2 - 0.085); UNION   (top at +h/2)
      - base flange = K.box(name, (w, l * 0.7, 0.03)); K.move(it, z=-h / 2 + 0.015); UNION   (full width at the bottom)
    """
    raise NotImplementedError("dorsal_spine")
```
Blueprint entry: {"id": "dorsal_spine", "size": [0.5, 4.5, 0.35], "desc": "Dorsal spine behind the canopy: low wedge-ended fairing with a half-sunk sensor dome near the front and a thin antenna blade near the rear.", "material": "hull_grey", "max_tris": 500}
Neighbours:
- this part sits against fuselage_mid (size [2.4, 5.0, 1.8])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.