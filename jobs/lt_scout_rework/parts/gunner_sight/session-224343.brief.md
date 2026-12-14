Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `gunner_sight`. Implement `build_gunner_sight` in build.py, in place, between `# FACTORY:BEGIN gunner_sight` and `# FACTORY:END gunner_sight`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_gunner_sight(bp: PartSpec) -> Object:
    """Gunner sight housing: box with a sloped top-front edge and a recessed window on its front (-Y) face.

    Input:  bp["size"] = [0.25, 0.3, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (hy, -hz), (hy, hz), (-hy + 0.1, hz), (-hy, hz - 0.07)
        -> K.profile(name, points, depth=w, axis="X")   (sloped top-front edge)
      - window: cut = K.box(name, (w - 0.06, 0.06, 0.07)); K.move(cut, y=-hy, z=0.0); K.boolean(body, cut)   (0.03 m deep)
      - K.bevel_edges(body, 0.008, segments=1)
    """
    raise NotImplementedError("gunner_sight")
```
Blueprint entry: {"id": "gunner_sight", "size": [0.25, 0.3, 0.2], "desc": "Gunner sight housing: box with a sloped top-front edge and a recessed window on its front (-Y) face.", "material": "gun_steel", "max_tris": 150}
Neighbours:
- this part sits against turret (size [1.7, 2.2, 0.5])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.