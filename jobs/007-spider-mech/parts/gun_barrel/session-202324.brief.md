Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `gun_barrel`. Implement `build_gun_barrel` in build.py, in place, between `# FACTORY:BEGIN gun_barrel` and `# FACTORY:END gun_barrel`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gun_barrel(bp: PartSpec) -> Object:
    """Long cannon barrel along Y, muzzle toward -Y: thick breech sleeve at the rear (+Y), a short taper, a long thinner tube, a mid-barrel collar, a muzzle brake with two flanges at the front.

    Input:  bp["size"] = [0.2, 2.8, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl = l / 2
      - sleeve = K.cylinder(name, radius=0.085, depth=0.8, segments=20, axis="Y"); K.move(sleeve, y=hl - 0.4)   (rear at +l/2)
      - taper = K.cone(name, radius_bottom=0.065, radius_top=0.085, depth=0.12, segments=20, axis="Y"); K.move(taper, y=hl - 0.86)   (thin end toward -Y)
      - tube = K.cylinder(name, radius=0.065, depth=l - 1.0, segments=20, axis="Y"); K.move(tube, y=-0.3)   (runs from -l/2 + 0.2 to l/2 - 0.8)
      - collar = K.cylinder(name, radius=0.08, depth=0.08, segments=20, axis="Y"); K.move(collar, y=-0.4)
      - brake = K.cylinder(name, radius=0.09, depth=0.3, segments=20, axis="Y"); K.move(brake, y=-hl + 0.15)   (front at -l/2)
      - flanges: for y in (-hl + 0.015, -hl + 0.2): f = K.cylinder(name, radius=w / 2, depth=0.03, segments=20, axis="Y"); K.move(f, y=y)
      - return K.join(name, [sleeve, taper, tube, collar, brake, flanges...])   (overlapping closed shells, no booleans)
    """
    raise NotImplementedError("gun_barrel")
```
Blueprint entry: {"id": "gun_barrel", "size": [0.2, 2.8, 0.2], "desc": "Long cannon barrel along Y, muzzle toward -Y: thick breech sleeve at the rear (+Y), a short taper, a long thinner tube, a mid-barrel collar, a muzzle brake with two flanges at the front.", "features": ["w, l, h = bp[\"size\"]; hl = l / 2", "sleeve = K.cylinder(name, radius=0.085, depth=0.8, segments=20, axis=\"Y\"); K.move(sleeve, y=hl - 0.4)   (rear at +l/2)", "taper = K.cone(name, radius_bottom=0.065, radius_top=0.085, depth=0.12, segments=20, axis=\"Y\"); K.move(taper, y=hl - 0.86)   (thin end toward -Y)", "tube = K.cylinder(name, radius=0.065, depth=l - 1.0, segments=20, axis=\"Y\"); K.move(tube, y=-0.3)   (runs from -l/2 + 0.2 to l/2 - 0.8)", "collar = K.cylinder(name, radius=0.08, depth=0.08, segments=20, axis=\"Y\"); K.move(collar, y=-0.4)", "brake = K.cylinder(name, radius=0.09, depth=0.3, segments=20, axis=\"Y\"); K.move(brake, y=-hl + 0.15)   (front at -l/2)", "flanges: for y in (-hl + 0.015, -hl + 0.2): f = K.cylinder(name, radius=w / 2, depth=0.03, segments=20, axis=\"Y\"); K.move(f, y=y)", "return K.join(name, [sleeve, taper, tube, collar, brake, flanges...])   (overlapping closed shells, no booleans)"], "material": "gun_grey", "max_tris": 900}
Neighbours:
- this part sits against receiver (size [0.5, 1.2, 0.54])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.