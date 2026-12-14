Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `driver_hatch`. Implement `build_driver_hatch` in build.py, in place, between `# FACTORY:BEGIN driver_hatch` and `# FACTORY:END driver_hatch`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_driver_hatch(bp: PartSpec) -> Object:
    """Driver hatch: base plate, round hatch lid and two wedge periscopes at the front edge.

    Input:  bp["size"] = [0.6, 0.7, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - plate = K.box(name, (w, l, 0.04), bevel=0.01, bevel_segments=1); K.move(plate, z=-h / 2 + 0.02)
      - lid = K.cylinder(name, radius=0.22, depth=0.05, segments=16, axis="Z"); K.move(lid, y=0.08, z=-h / 2 + 0.06); UNION
      - periscopes: wedge outline (y, z): (-0.04, -0.04), (0.04, -0.04), (0.04, 0.04), (0.0, 0.04)
        -> K.profile(name, points, depth=0.12, axis="X")   (front face slopes back)
        for x in (-0.13, 0.13): copy moved to (x, -l / 2 + 0.06, h / 2 - 0.04); UNION   (top at +h/2)
    """
    raise NotImplementedError("driver_hatch")
```
Blueprint entry: {"id": "driver_hatch", "size": [0.6, 0.7, 0.12], "desc": "Driver hatch: base plate, round hatch lid and two wedge periscopes at the front edge.", "material": "armor_olive", "max_tris": 250}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.