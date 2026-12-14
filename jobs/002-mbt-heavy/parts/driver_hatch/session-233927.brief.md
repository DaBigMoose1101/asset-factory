Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `driver_hatch`. Implement `build_driver_hatch` in build.py, in place, between `# FACTORY:BEGIN driver_hatch` and `# FACTORY:END driver_hatch`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_driver_hatch(bp: PartSpec) -> Object:
    """Driver hatch lying on the glacis: base plate, round hatch lid and three wedge periscopes along the front edge.

    Input:  bp["size"] = [0.7, 0.6, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.04), bevel=0.01, bevel_segments=1); K.move(plate, z=-h / 2 + 0.02)
      - lid = K.cylinder(name, radius=0.22, depth=0.04, segments=16, axis="Z"); K.move(lid, y=0.06, z=-h / 2 + 0.05); UNION
      - periscopes: wedge outline (y, z): (-0.04, -0.03), (0.04, -0.03), (0.04, 0.03), (0.0, 0.03)
        -> K.profile(name, points, depth=0.14, axis="X")   (front face slopes back)
        for x in (-0.2, 0.0, 0.2): copy moved to (x, -l / 2 + 0.05, h / 2 - 0.03); UNION   (top at +h/2)
    """
    raise NotImplementedError("driver_hatch")
```
Blueprint entry: {"id": "driver_hatch", "size": [0.7, 0.6, 0.1], "desc": "Driver hatch lying on the glacis: base plate, round hatch lid and three wedge periscopes along the front edge.", "material": "armor_sand", "max_tris": 300, "rotation": [9.5, 0, 0]}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.