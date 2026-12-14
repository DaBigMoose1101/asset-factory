Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `coax_gun`. Implement `build_coax_gun` in build.py, in place, between `# FACTORY:BEGIN coax_gun` and `# FACTORY:END coax_gun`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_coax_gun(bp: PartSpec) -> Object:
    """Coaxial machine gun on the left of the cannon: square receiver block at the rear (+Y), a cooling jacket, a thin barrel forward, a small flash hider at the muzzle (-Y).

    Input:  bp["size"] = [0.1, 1.5, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, 0.35, h), bevel=0.008); K.move(block, y=l / 2 - 0.175)   (rear at +l/2)
      - jacket = K.cylinder(name, radius=0.035, depth=0.5, segments=12, axis="Y"); K.move(jacket, y=l / 2 - 0.6)
      - barrel = K.cylinder(name, radius=0.018, depth=l - 0.4, segments=10, axis="Y"); K.move(barrel, y=-0.2)   (from -l/2 to l/2 - 0.4)
      - hider = K.cylinder(name, radius=0.025, depth=0.08, segments=10, axis="Y"); K.move(hider, y=-l / 2 + 0.04)   (front at -l/2)
      - return K.join(name, [block, jacket, barrel, hider])
    """
    raise NotImplementedError("coax_gun")
```
Blueprint entry: {"id": "coax_gun", "size": [0.1, 1.5, 0.1], "desc": "Coaxial machine gun on the left of the cannon: square receiver block at the rear (+Y), a cooling jacket, a thin barrel forward, a small flash hider at the muzzle (-Y).", "features": ["w, l, h = bp[\"size\"]", "block = K.box(name, (w, 0.35, h), bevel=0.008); K.move(block, y=l / 2 - 0.175)   (rear at +l/2)", "jacket = K.cylinder(name, radius=0.035, depth=0.5, segments=12, axis=\"Y\"); K.move(jacket, y=l / 2 - 0.6)", "barrel = K.cylinder(name, radius=0.018, depth=l - 0.4, segments=10, axis=\"Y\"); K.move(barrel, y=-0.2)   (from -l/2 to l/2 - 0.4)", "hider = K.cylinder(name, radius=0.025, depth=0.08, segments=10, axis=\"Y\"); K.move(hider, y=-l / 2 + 0.04)   (front at -l/2)", "return K.join(name, [block, jacket, barrel, hider])"], "material": "gun_grey", "max_tris": 300}
Neighbours:
- this part sits against receiver (size [0.5, 1.2, 0.54])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.