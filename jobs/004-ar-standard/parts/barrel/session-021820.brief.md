Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `barrel`. Implement `build_barrel` in build.py, in place, between `# FACTORY:BEGIN barrel` and `# FACTORY:END barrel`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_barrel(bp: PartSpec) -> Object:
    """Exposed barrel end along Y with a slotted flash hider at the -Y end and a hollow bore.

    Input:  bp["size"] = [0.032, 0.09, 0.032] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - tube = K.cylinder(name, radius=0.011, depth=l - 0.04, segments=12, axis="Y"); K.move(tube, y=0.02)   (rear end hides inside the handguard)
      - flash hider = K.cylinder(name, radius=w / 2, depth=0.05, segments=12, axis="Y"); K.move(it, y=-l / 2 + 0.025); UNION   (front at -l/2)
      - prong slots: a = K.box(name, (0.04, 0.03, 0.004)); b = K.box(name, (0.004, 0.03, 0.04)); move both to y=-l / 2 + 0.015; DIFFERENCE both
      - bore = K.cylinder(name, radius=0.005, depth=l * 1.1, segments=8, axis="Y"); DIFFERENCE   (open both ends)
    """
    raise NotImplementedError("barrel")
```
Blueprint entry: {"id": "barrel", "size": [0.032, 0.09, 0.032], "desc": "Exposed barrel end along Y with a slotted flash hider at the -Y end and a hollow bore.", "material": "metal_dark", "max_tris": 500}
Neighbours:
- this part sits against handguard (size [0.06, 0.18, 0.08])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.