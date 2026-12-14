Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `commander_sight`. Implement `build_commander_sight` in build.py, in place, between `# FACTORY:BEGIN commander_sight` and `# FACTORY:END commander_sight`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_commander_sight(bp: PartSpec) -> Object:
    """Independent commander sight: short round pedestal with a boxy head on top and a recessed window on its front (-Y) face.

    Input:  bp["size"] = [0.35, 0.35, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zb = -h / 2
      - pedestal = K.cylinder(name, radius=0.08, depth=0.22, segments=12, axis="Z"); K.move(pedestal, z=zb + 0.11)
      - head = K.box(name, (w, l, 0.28), bevel=0.02, bevel_segments=1); K.move(head, z=h / 2 - 0.14); UNION
      - window: cut = K.box(name, (0.22, 0.06, 0.12)); K.move(cut, y=-l / 2, z=h / 2 - 0.14); K.boolean(head, cut)   (0.03 m deep)
      - visor over the window: v = K.box(name, (0.26, 0.04, 0.03)); K.move(v, y=-l / 2 + 0.02, z=h / 2 - 0.05); UNION
    """
    raise NotImplementedError("commander_sight")
```
Blueprint entry: {"id": "commander_sight", "size": [0.35, 0.35, 0.5], "desc": "Independent commander sight: short round pedestal with a boxy head on top and a recessed window on its front (-Y) face.", "material": "gun_steel", "max_tris": 250}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.