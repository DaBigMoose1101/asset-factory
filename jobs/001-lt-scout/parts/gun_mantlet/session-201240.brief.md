Job folder: 001-lt-scout. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette

Your part: `gun_mantlet`. Implement `build_gun_mantlet` in build.py, in place, between `# FACTORY:BEGIN gun_mantlet` and `# FACTORY:END gun_mantlet`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gun_mantlet(bp: PartSpec) -> Object:
    """Compact gun mantlet block with bevelled edges and a round barrel collar on its front (-Y) face.

    Input:  bp["size"] = [0.5, 0.3, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.08, h), bevel=0.03, bevel_segments=2); K.move(body, y=0.04)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.09, depth=0.1, segments=16, axis="Y"); K.move(collar, y=-l/2 + 0.05)
      - K.boolean(body, collar, op="UNION")   (collar front face at y = -l/2)
    """
    raise NotImplementedError("gun_mantlet")
```
Blueprint entry: {"id": "gun_mantlet", "size": [0.5, 0.3, 0.35], "desc": "Compact gun mantlet block with bevelled front edges and a round barrel socket.", "material": "gun_steel", "max_tris": 300}
Neighbours:
- this part sits against turret (size [1.7, 2.2, 0.5])
- gun_barrel (size [0.18, 3.8, 0.18]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.