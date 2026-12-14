Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `headlight_left`. Implement `build_headlight_left` in build.py, in place, between `# FACTORY:BEGIN headlight_left` and `# FACTORY:END headlight_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_headlight_left(bp: PartSpec) -> Object:
    """Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and guard bars above and below the lens.

    Input:  bp["size"] = [0.25, 0.14, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 220 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.03, h)); K.move(body, y=0.015)   (front face at y = -l/2 + 0.03)
      - lens recess: cut = K.cylinder(name, radius=0.055, depth=0.04, segments=12, axis="Y"); K.move(cut, y=-l / 2 + 0.03); K.boolean(body, cut)
      - guard bars: for z in (-0.065, 0.065): bar = K.box(name, (w, 0.04, 0.015)); K.move(bar, y=-l / 2 + 0.02, z=z); UNION
        (bars sit just above and below the lens and sink 0.01 m into the housing)
    """
    raise NotImplementedError("headlight_left")
```
Blueprint entry: {"id": "headlight_left", "size": [0.25, 0.14, 0.16], "desc": "Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and guard bars above and below the lens.", "material": "gun_steel", "max_tris": 220}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.