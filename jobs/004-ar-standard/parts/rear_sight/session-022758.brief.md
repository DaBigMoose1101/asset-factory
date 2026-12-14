Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `rear_sight`. Implement `build_rear_sight` in build.py, in place, between `# FACTORY:BEGIN rear_sight` and `# FACTORY:END rear_sight`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_rear_sight(bp: PartSpec) -> Object:
    """Folding rear iron sight: rail clamp base and an upright aperture plate with a round peep hole and side guards.

    Input:  bp["size"] = [0.022, 0.03, 0.03] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.01), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.005)
      - aperture plate = K.box(name, (0.016, 0.004, h - 0.01)); K.move(it, z=0.005); UNION   (top at +h/2)
      - peep hole: K.cylinder(name, radius=0.002, depth=0.01, segments=8, axis="Y") moved to z = h / 2 - 0.007; DIFFERENCE
      - side guards: for sx in (-1, 1): K.box(name, (0.003, 0.012, h - 0.012)) moved to (sx * (w / 2 - 0.0015), 0, 0.004); UNION
    """
    raise NotImplementedError("rear_sight")
```
Blueprint entry: {"id": "rear_sight", "size": [0.022, 0.03, 0.03], "desc": "Folding rear iron sight: rail clamp base and an upright aperture plate with a round peep hole and side guards.", "material": "metal_dark", "max_tris": 200}
Neighbours:
- this part sits against top_rail (size [0.025, 0.5, 0.015])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.