Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `tow_hook`. Implement `build_tow_hook` in build.py, in place, between `# FACTORY:BEGIN tow_hook` and `# FACTORY:END tow_hook`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_tow_hook(bp: PartSpec) -> Object:
    """Tow eye: mounting plate on the +Y side and a pierced lug sticking out toward -Y.

    Input:  bp["size"] = [0.14, 0.16, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, 0.04, h), bevel=0.005, bevel_segments=1); K.move(plate, y=l / 2 - 0.02)   (sits against the hull on +Y)
      - lug = K.box(name, (0.06, l - 0.03, 0.13)); K.move(lug, y=-0.015)   (reaches y = -l/2)
      - hole = K.cylinder(name, radius=0.04, depth=0.12, segments=10, axis="X"); K.move(hole, y=-0.03); K.boolean(lug, hole)
      - K.boolean(plate, lug, op="UNION")
    """
    raise NotImplementedError("tow_hook")
```
Blueprint entry: {"id": "tow_hook", "size": [0.14, 0.16, 0.18], "desc": "Tow eye: mounting plate on the +Y side and a pierced lug sticking out toward -Y.", "material": "gun_steel", "max_tris": 150}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.