Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `power_cell`. Implement `build_power_cell` in build.py, in place, between `# FACTORY:BEGIN power_cell` and `# FACTORY:END power_cell`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_power_cell(bp: PartSpec) -> Object:
    """Detachable power cell clipped to the left (+X) side of the receiver: rounded box with a raised latch at the rear end and a glowing strip groove along its outer (+X) face.

    Input:  bp["size"] = [0.03, 0.16, 0.06] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (the receiver is on the -X side)
      - cell = K.box(name, (w - 0.004, l - 0.012, h), bevel=0.008, bevel_segments=2); K.move(cell, x=-0.002, y=-0.006)
      - glow strip groove on the outer (+X) face: g = K.box(name, (0.006, l * 0.7, 0.01)); K.move(g, x=(w - 0.004) / 2 - 0.002, y=-0.01); K.boolean(cell, g)
      - latch at the rear: K.box(name, (w, 0.012, 0.03), bevel=0.003, bevel_segments=1) moved to (0, l / 2 - 0.006, 0); UNION   (reaches +l/2 and x = +/- w/2)
    """
    raise NotImplementedError("power_cell")
```
Blueprint entry: {"id": "power_cell", "size": [0.03, 0.16, 0.06], "desc": "Detachable power cell clipped to the left (+X) side of the receiver: rounded box with a raised latch at the rear end and a glowing strip groove along its outer (+X) face.", "material": "accent_cyan", "max_tris": 300}
Neighbours:
- this part sits against receiver_block (size [0.09, 0.5, 0.16])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.