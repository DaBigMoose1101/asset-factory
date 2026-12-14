Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `turret_cheek_left`. Implement `build_turret_cheek_left` in build.py, in place, between `# FACTORY:BEGIN turret_cheek_left` and `# FACTORY:END turret_cheek_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_turret_cheek_left(bp: PartSpec) -> Object:
    """Arrowhead cheek armour block on the turret front: in plan the front edge sweeps back toward the outer side, with three bolt heads on top.

    Input:  bp["size"] = [0.7, 1.2, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y): (-hx, -hy), (hx, -hy + 0.7), (hx, hy), (-hx, hy)
        -> K.profile(name, points, depth=h, axis="Z")   (inner front corner forward, outer side swept back: an arrowhead with its twin)
      - K.taper(ob, axis="Z", factor=0.92); K.bevel_edges(ob, 0.02, segments=1)
      - bolt heads on top: for y in (-0.1, 0.15, 0.4): b = K.cylinder(name, radius=0.03, depth=0.03, segments=8, axis="Z");
        K.move(b, x=0.0, y=y, z=h / 2 - 0.015); UNION   (heads sink 0.015 m, tops at +h/2)
    """
    raise NotImplementedError("turret_cheek_left")
```
Blueprint entry: {"id": "turret_cheek_left", "size": [0.7, 1.2, 0.6], "desc": "Arrowhead cheek armour block on the turret front: in plan the front edge sweeps back toward the outer side, with three bolt heads on top.", "material": "armor_sand", "max_tris": 300}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.