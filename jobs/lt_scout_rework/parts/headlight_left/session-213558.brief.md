Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `headlight_left`. Implement `build_headlight_left` in build.py, in place, between `# FACTORY:BEGIN headlight_left` and `# FACTORY:END headlight_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_headlight_left(bp: PartSpec) -> Object:
    """Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and two guard bars.

    Input:  bp["size"] = [0.2, 0.12, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.03, h), bevel=0.01, bevel_segments=1); K.move(body, y=0.015)   (front face at y = -l/2 + 0.03)
      - recess = K.cylinder(name, radius=0.05, depth=0.04, segments=12, axis="Y"); K.move(recess, y=-l / 2 + 0.03); K.boolean(body, recess)
      - lens = K.cylinder(name, radius=0.045, depth=0.02, segments=12, axis="Y"); K.move(lens, y=-l / 2 + 0.035); UNION
      - guard bars: for z in (-0.03, 0.03): bar K.box(name, (w, 0.015, 0.015)), K.move(bar, y=-l / 2 + 0.0075, z=z); UNION
        (bars touch the housing sides through the bevel; if a bar floats, make it 0.035 deep so it reaches the body)
    """
    raise NotImplementedError("headlight_left")
```
Blueprint entry: {"id": "headlight_left", "size": [0.2, 0.12, 0.14], "desc": "Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and two guard bars.", "material": "gun_steel", "max_tris": 150}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.