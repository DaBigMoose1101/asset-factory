Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `capacitor_bank`. Implement `build_capacitor_bank` in build.py, in place, between `# FACTORY:BEGIN capacitor_bank` and `# FACTORY:END capacitor_bank`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_capacitor_bank(bp: PartSpec) -> Object:
    """Capacitor bank under the rails: open-sided tray along Y holding a row of three capacitor cylinders along Y, end caps on the tray.

    Input:  bp["size"] = [0.08, 0.44, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - tray floor = K.box(name, (w, l, 0.01)); K.move(it, z=-h / 2 + 0.005)
      - end caps: for sy in (-1, 1): K.box(name, (w, 0.015, h)) moved to y = sy * (l / 2 - 0.0075); UNION
      - capacitors: c = K.cylinder(name, radius=0.024, depth=0.12, segments=12, axis="Y"); K.move(c, y=-0.13, z=0.005); K.array(c, 3, (0, 0.13, 0)); UNION
        (they rest on the floor between the caps; open sides show them)
      - terminal bands: b = K.cylinder(name, radius=0.027, depth=0.01, segments=12, axis="Y"); K.move(b, y=-0.13 - 0.05, z=0.005); K.array(b, 3, (0, 0.13, 0)); UNION
    """
    raise NotImplementedError("capacitor_bank")
```
Blueprint entry: {"id": "capacitor_bank", "size": [0.08, 0.44, 0.06], "desc": "Capacitor bank under the rails: open-sided tray along Y holding a row of three capacitor cylinders along Y, end caps on the tray.", "material": "body_grey", "max_tris": 500}
Neighbours:
- this part sits against rail_assembly (size [0.08, 0.5, 0.1])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.