Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `gun_barrel`. Implement `build_gun_barrel` in build.py, in place, between `# FACTORY:BEGIN gun_barrel` and `# FACTORY:END gun_barrel`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gun_barrel(bp: PartSpec) -> Object:
    """Long thin gun barrel along Y, muzzle toward -Y: tube, thermal sleeve bands, fume extractor bulge, boxy muzzle brake, hollow bore.

    Input:  bp["size"] = [0.18, 3.8, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2
      - tube = K.cylinder(name, radius=0.06, depth=l - 0.2, segments=16, axis="Y"); K.move(tube, y=0.1)   (spans -hy+0.2 .. hy)
      - bulge = K.cylinder(name, radius=0.08, depth=0.4, segments=16, axis="Y"); K.move(bulge, y=hy - l / 3); UNION
      - thermal sleeve bands: for y in (-0.2, -0.8, -1.4): band = K.cylinder(name, radius=0.068, depth=0.04, segments=16, axis="Y"); K.move(band, y=y); UNION
      - brake = K.box(name, (w, 0.25, h), bevel=0.01, bevel_segments=1); K.move(brake, y=-hy + 0.125); UNION
      - brake ports: K.box(name, (w * 1.5, 0.05, 0.08)) at y=-hy + 0.08 and y=-hy + 0.17; DIFFERENCE each
      - bore: K.cylinder(name, radius=0.03, depth=l * 1.1, segments=12, axis="Y"); DIFFERENCE (open both ends)
    """
    raise NotImplementedError("gun_barrel")
```
Blueprint entry: {"id": "gun_barrel", "size": [0.18, 3.8, 0.18], "desc": "Long thin gun barrel along Y, muzzle toward -Y: tube, thermal sleeve bands, fume extractor bulge, boxy muzzle brake, hollow bore.", "material": "gun_steel", "max_tris": 900}
Neighbours:
- this part sits against gun_mantlet (size [0.5, 0.3, 0.35])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.