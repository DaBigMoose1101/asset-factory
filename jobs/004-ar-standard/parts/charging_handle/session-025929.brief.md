Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `charging_handle`. Implement `build_charging_handle` in build.py, in place, between `# FACTORY:BEGIN charging_handle` and `# FACTORY:END charging_handle`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_charging_handle(bp: PartSpec) -> Object:
    """Side charging handle sticking out of the left (+X) side: short stem and a knurled-looking knob with three grooves.

    Input:  bp["size"] = [0.03, 0.04, 0.02] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (the receiver is on the -X side; the knob sticks out toward +X)
      - stem = K.box(name, (0.016, 0.012, 0.008)); K.move(stem, x=-w / 2 + 0.008)
      - knob = K.box(name, (0.015, l, h), bevel=0.004, bevel_segments=1); K.move(knob, x=w / 2 - 0.0075); UNION
      - grip grooves on the knob's outer face: for y in (-0.01, 0.0, 0.01): g = K.box(name, (0.006, 0.003, h * 1.2)); K.move(g, x=w / 2, y=y); DIFFERENCE
    """
    raise NotImplementedError("charging_handle")
```
Blueprint entry: {"id": "charging_handle", "size": [0.03, 0.04, 0.02], "desc": "Side charging handle sticking out of the left (+X) side: short stem and a knurled-looking knob with three grooves.", "material": "metal_dark", "max_tris": 150}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.