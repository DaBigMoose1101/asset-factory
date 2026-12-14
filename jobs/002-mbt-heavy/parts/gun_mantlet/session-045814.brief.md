Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `gun_mantlet`. Implement `build_gun_mantlet` in build.py, in place, between `# FACTORY:BEGIN gun_mantlet` and `# FACTORY:END gun_mantlet`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gun_mantlet(bp: PartSpec) -> Object:
    """Gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.

    Input:  bp["size"] = [0.8, 0.5, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 350 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.1, h), bevel=0.04, bevel_segments=2); K.move(body, y=0.05)   (back flush at +l/2)
      - collar = K.cylinder(name, radius=0.2, depth=0.12, segments=16, axis="Y"); K.move(collar, y=-l / 2 + 0.06); UNION   (front at -l/2)
      - coax port: port = K.cylinder(name, radius=0.03, depth=0.14, segments=8, axis="Y"); K.move(port, x=0.28, z=-0.1, y=-l / 2 + 0.1); K.boolean(body, port)
    """
    raise NotImplementedError("gun_mantlet")
```
Blueprint entry: {"id": "gun_mantlet", "size": [0.8, 0.5, 0.6], "desc": "Gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.", "material": "gun_steel", "max_tris": 350}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])
- gun_barrel (size [0.3, 5.2, 0.3]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.