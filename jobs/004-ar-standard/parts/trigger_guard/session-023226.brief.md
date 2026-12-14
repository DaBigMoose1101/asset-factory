Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `trigger_guard`. Implement `build_trigger_guard` in build.py, in place, between `# FACTORY:BEGIN trigger_guard` and `# FACTORY:END trigger_guard`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_trigger_guard(bp: PartSpec) -> Object:
    """Trigger guard loop under the receiver ahead of the grip, with a curved trigger blade inside the loop.

    Input:  bp["size"] = [0.02, 0.08, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - loop = K.box(name, (0.008, l, h), bevel=0.006, bevel_segments=2)
      - cut = K.box(name, (0.02, l - 0.016, h - 0.006)); K.move(cut, z=0.006); K.boolean(loop, cut)   (U-shaped loop, open at the top where it meets the receiver)
      - mounting tabs: for sy in (-1, 1): K.box(name, (w, 0.012, 0.006)) moved to (0, sy * (l / 2 - 0.006), h / 2 - 0.003); UNION   (full width)
      - trigger blade = K.box(name, (0.006, 0.006, 0.025)); K.rotate(it, x_deg=15); K.move(it, y=-0.005, z=0.002); UNION
    """
    raise NotImplementedError("trigger_guard")
```
Blueprint entry: {"id": "trigger_guard", "size": [0.02, 0.08, 0.04], "desc": "Trigger guard loop under the receiver ahead of the grip, with a curved trigger blade inside the loop.", "material": "polymer_black", "max_tris": 300}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.