Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `sensor_mast`. Implement `build_sensor_mast` in build.py, in place, between `# FACTORY:BEGIN sensor_mast` and `# FACTORY:END sensor_mast`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_sensor_mast(bp: PartSpec) -> Object:
    """Crosswind sensor mast: round base, thin pole and a small cross vane on top.

    Input:  bp["size"] = [0.1, 0.1, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - base = K.cylinder(name, radius=0.05, depth=0.05, segments=10, axis="Z"); K.move(base, z=zb + 0.025)
      - pole = K.cylinder(name, radius=0.015, depth=h - 0.1, segments=8, axis="Z"); K.move(pole, z=zb + 0.05 + (h - 0.1) / 2); UNION
      - vane: a = K.box(name, (w, 0.02, 0.06)); b = K.box(name, (0.02, w, 0.06)); move both to z = h / 2 - 0.03; UNION both
    """
    raise NotImplementedError("sensor_mast")
```
Blueprint entry: {"id": "sensor_mast", "size": [0.1, 0.1, 0.6], "desc": "Crosswind sensor mast: round base, thin pole and a small cross vane on top.", "material": "gun_steel", "max_tris": 120}
Neighbours:
- this part sits against turret_bustle (size [2.6, 1.3, 0.6])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.