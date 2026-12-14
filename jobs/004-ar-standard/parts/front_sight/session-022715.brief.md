Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `front_sight`. Implement `build_front_sight` in build.py, in place, between `# FACTORY:BEGIN front_sight` and `# FACTORY:END front_sight`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_front_sight(bp: PartSpec) -> Object:
    """Folding front iron sight: rail clamp base, two protective ears and a thin centre post.

    Input:  bp["size"] = [0.022, 0.025, 0.035] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.006)
      - ears: for sx in (-1, 1): K.box(name, (0.004, 0.012, h - 0.012)) moved to (sx * (w / 2 - 0.002), 0, 0.006); UNION   (tops at +h/2)
      - post = K.box(name, (0.002, 0.004, h - 0.016)); K.move(post, z=0.004); UNION
    """
    raise NotImplementedError("front_sight")
```
Blueprint entry: {"id": "front_sight", "size": [0.022, 0.025, 0.035], "desc": "Folding front iron sight: rail clamp base, two protective ears and a thin centre post.", "material": "metal_dark", "max_tris": 200}
Neighbours:
- this part sits against top_rail (size [0.025, 0.5, 0.015])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.