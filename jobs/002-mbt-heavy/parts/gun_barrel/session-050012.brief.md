Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `gun_barrel`. Implement `build_gun_barrel` in build.py, in place, between `# FACTORY:BEGIN gun_barrel` and `# FACTORY:END gun_barrel`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gun_barrel(bp: PartSpec) -> Object:
    """120 mm-class smoothbore gun along Y, muzzle toward -Y: slightly tapered tube, fume extractor, thermal sleeve bands, muzzle collar, muzzle reference sensor, hollow bore.

    Input:  bp["size"] = [0.3, 5.2, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1000 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.095, depth=l - 0.05, segments=20, axis="Y"); K.move(tube, y=0.025)   (spans -hy+0.05 .. hy)
      - K.taper(tube, axis="Y", factor=1.2)   (breech end (+Y) wider; muzzle radius 0.095)
      - muzzle collar = K.cylinder(name, radius=0.105, depth=0.08, segments=20, axis="Y"); K.move(it, y=-hy + 0.04); UNION   (front at -l/2)
      - fume extractor = K.cylinder(name, radius=w / 2, depth=0.6, segments=20, axis="Y"); K.bevel_edges(it, 0.03, segments=2);
        K.move(it, y=-hy + l * 0.55); UNION
      - thermal sleeve bands: for y in (-2.0, -1.5, -1.0, 1.0, 1.6): band radius = local tube radius + 0.012 (radius at y is
        0.095 * (1 + 0.2 * (y + hy - 0.05) / (l - 0.05))); band = K.cylinder(name, radius=..., depth=0.03, segments=20, axis="Y"); UNION
      - muzzle reference sensor = K.box(name, (0.06, 0.1, 0.05)); K.move(it, y=-hy + 0.2, z=0.12); UNION
      - bore = K.cylinder(name, radius=0.06, depth=l * 1.1, segments=16, axis="Y"); K.boolean(tube, bore)   (open both ends)
    """
    raise NotImplementedError("gun_barrel")
```
Blueprint entry: {"id": "gun_barrel", "size": [0.3, 5.2, 0.3], "desc": "120 mm-class smoothbore gun along Y, muzzle toward -Y: slightly tapered tube, fume extractor, thermal sleeve bands, muzzle collar, muzzle reference sensor, hollow bore.", "material": "gun_steel", "max_tris": 1000}
Neighbours:
- this part sits against gun_mantlet (size [0.8, 0.5, 0.6])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.