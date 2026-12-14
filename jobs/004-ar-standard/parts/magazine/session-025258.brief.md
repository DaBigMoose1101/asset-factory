Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `magazine`. Implement `build_magazine` in build.py, in place, between `# FACTORY:BEGIN magazine` and `# FACTORY:END magazine`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_magazine(bp: PartSpec) -> Object:
    """Straight box magazine: tall box with rounded front and back edges, two vertical ribs on each side, a row of witness holes on the left (+X) side, a wider base plate.

    Input:  bp["size"] = [0.025, 0.075, 0.17] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (0.021, 0.07, h - 0.012), bevel=0.006, bevel_segments=2); K.move(body, z=0.006)
      - side ribs: for sx in (-1, 1) and y in (-0.018, 0.018): K.box(name, (0.002, 0.006, h - 0.04)) moved to (sx * 0.0115, y, 0.01); UNION   (reach x = +/- w/2)
      - witness holes on the +X side: h = K.cylinder(name, radius=0.003, depth=0.006, segments=8, axis="X"); K.move(h, x=0.0105, z=-0.05); K.array(h, 4, (0, 0, 0.03)); DIFFERENCE
      - base plate = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1); K.move(it, z=-h / 2 + 0.006); UNION
    """
    raise NotImplementedError("magazine")
```
Blueprint entry: {"id": "magazine", "size": [0.025, 0.075, 0.17], "desc": "Straight box magazine: tall box with rounded front and back edges, two vertical ribs on each side, a row of witness holes on the left (+X) side, a wider base plate.", "material": "polymer_black", "max_tris": 500}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.