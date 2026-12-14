Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `roof_mg`. Implement `build_roof_mg` in build.py, in place, between `# FACTORY:BEGIN roof_mg` and `# FACTORY:END roof_mg`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_roof_mg(bp: PartSpec) -> Object:
    """Pintle-mounted machine gun pointing -Y: post, cradle, receiver, long thin barrel with flash hider, ammo box on the left, case bag on the right, spade grips at the back.

    Input:  bp["size"] = [0.3, 1.2, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zb = -h / 2; zg = zb + 0.26 (gun line)
      - post = K.cylinder(name, radius=0.04, depth=0.16, segments=8, axis="Z"); K.move(post, z=zb + 0.08)
      - cradle = K.box(name, (0.12, 0.3, 0.08)); K.move(cradle, y=0.1, z=zb + 0.19); UNION
      - receiver = K.box(name, (0.1, 0.45, 0.12)); K.move(receiver, y=0.15, z=zg); UNION
      - barrel = K.cylinder(name, radius=0.02, depth=0.55, segments=8, axis="Y"); K.move(barrel, y=-0.3, z=zg); UNION
      - flash hider = K.cylinder(name, radius=0.03, depth=0.08, segments=8, axis="Y"); K.move(it, y=-l / 2 + 0.04, z=zg); UNION   (front at -l/2)
      - ammo box = K.box(name, (0.12, 0.2, 0.15)); K.move(it, x=w / 2 - 0.06, y=0.15, z=zg - 0.03); UNION
      - case bag = K.box(name, (0.12, 0.15, 0.12)); K.move(it, x=-w / 2 + 0.06, y=0.15, z=zg - 0.04); UNION
      - spade grips = K.box(name, (0.12, 0.2, 0.1)); K.move(it, y=l / 2 - 0.1, z=zg); UNION   (back at +l/2)
      - rear sight = K.box(name, (0.03, 0.04, 0.04)); K.move(it, y=0.3, z=h / 2 - 0.02); UNION   (top at +h/2)
    """
    raise NotImplementedError("roof_mg")
```
Blueprint entry: {"id": "roof_mg", "size": [0.3, 1.2, 0.35], "desc": "Pintle-mounted machine gun pointing -Y: post, cradle, receiver, long thin barrel with flash hider, ammo box on the left, case bag on the right, spade grips at the back.", "material": "gun_steel", "max_tris": 400}
Neighbours:
- this part sits against loader_hatch (size [0.7, 0.7, 0.1])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.