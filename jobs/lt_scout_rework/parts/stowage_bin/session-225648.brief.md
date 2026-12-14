Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `stowage_bin`. Implement `build_stowage_bin` in build.py, in place, between `# FACTORY:BEGIN stowage_bin` and `# FACTORY:END stowage_bin`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_stowage_bin(bp: PartSpec) -> Object:
    """Open-top stowage basket on the turret rear with ribs on its back face and a rolled tarp inside.

    Input:  bp["size"] = [1.2, 0.45, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - box = K.box(name, (w, l - 0.02, h)); K.move(box, y=-0.01)
      - hollow: cut = K.box(name, (w - 0.06, l - 0.08, h)); K.move(cut, y=-0.01, z=0.03); K.boolean(box, cut)   (open top, 0.03 m walls and floor)
      - ribs on the rear (+Y) face: for x in (-0.4, 0.0, 0.4): K.box(name, (0.04, 0.02, h)) moved to (x, l / 2 - 0.01, 0); UNION
      - tarp roll: roll = K.cylinder(name, radius=0.1, depth=w - 0.15, segments=12, axis="X"); K.move(roll, y=-0.01, z=h / 2 - 0.1); UNION
    """
    raise NotImplementedError("stowage_bin")
```
Blueprint entry: {"id": "stowage_bin", "size": [1.2, 0.45, 0.3], "desc": "Open-top stowage basket on the turret rear with ribs on its back face and a rolled tarp inside.", "material": "armor_dark", "max_tris": 250}
Neighbours:
- this part sits against turret (size [1.7, 2.2, 0.5])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.