Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `gunner_sight`. Implement `build_gunner_sight` in build.py, in place, between `# FACTORY:BEGIN gunner_sight` and `# FACTORY:END gunner_sight`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gunner_sight(bp: PartSpec) -> Object:
    """Gunner sight doghouse: bevelled box with a recessed window on its front (-Y) face and a tilted armour hood above the window.

    Input:  bp["size"] = [0.6, 0.6, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h - 0.05), bevel=0.02, bevel_segments=1); K.move(body, z=-0.025)
      - window: cut = K.box(name, (w * 0.7, 0.06, 0.12)); K.move(cut, y=-l / 2, z=-0.04); K.boolean(body, cut)   (0.03 m deep)
      - hood: hood = K.box(name, (w * 0.75, 0.25, 0.03)); K.rotate(hood, x_deg=-20)   (front edge raised);
        K.move(hood, y=-l / 2 + 0.12, z=h / 2 - 0.057); UNION   (top of the part at +h/2)
    """
    raise NotImplementedError("gunner_sight")
```
Blueprint entry: {"id": "gunner_sight", "size": [0.6, 0.6, 0.35], "desc": "Gunner sight doghouse: bevelled box with a recessed window on its front (-Y) face and a tilted armour hood above the window.", "material": "gun_steel", "max_tris": 300}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.