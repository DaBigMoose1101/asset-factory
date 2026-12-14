Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `handguard`. Implement `build_handguard` in build.py, in place, between `# FACTORY:BEGIN handguard` and `# FACTORY:END handguard`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_handguard(bp: PartSpec) -> Object:
    """Handguard around the barrel ahead of the receiver: rounded-square tube shape, a row of vent slots on each side, accessory slots underneath.

    Input:  bp["size"] = [0.06, 0.18, 0.08] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - shell = K.box(name, (w, l, h), bevel=0.012, bevel_segments=2)
      - barrel channel: cut = K.cylinder(name, radius=0.02, depth=l * 1.2, segments=12, axis="Y"); K.boolean(shell, cut)
      - side vent slots: for sx in (-1, 1): s = K.box(name, (0.02, 0.02, 0.035)); K.move(s, x=sx * w / 2, y=-0.06); K.array(s, 5, (0, 0.03, 0)); K.boolean(shell, s)   (0.01 m deep)
      - accessory slots underneath: s = K.box(name, (0.02, 0.025, 0.012)); K.move(s, y=-0.05, z=-h / 2); K.array(s, 3, (0, 0.05, 0)); K.boolean(shell, s)
    """
    raise NotImplementedError("handguard")
```
Blueprint entry: {"id": "handguard", "size": [0.06, 0.18, 0.08], "desc": "Handguard around the barrel ahead of the receiver: rounded-square tube shape, a row of vent slots on each side, accessory slots underneath.", "material": "polymer_black", "max_tris": 900}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])
- barrel (size [0.032, 0.09, 0.032]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.