Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `loader_hatch`. Implement `build_loader_hatch` in build.py, in place, between `# FACTORY:BEGIN loader_hatch` and `# FACTORY:END loader_hatch`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_loader_hatch(bp: PartSpec) -> Object:
    """Loader hatch: flat ring with a round lid, hinge block and handle.

    Input:  bp["size"] = [0.7, 0.7, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]
      - ring = K.tube(name, radius_outer=w / 2, radius_inner=w / 2 - 0.08, depth=0.06, segments=16, axis="Z"); K.move(ring, z=-h / 2 + 0.03)
      - floor = K.cylinder(name, radius=w / 2 - 0.07, depth=0.03, segments=16, axis="Z"); K.move(floor, z=-h / 2 + 0.015); UNION   (closes the ring)
      - lid = K.cylinder(name, radius=w / 2 - 0.06, depth=0.05, segments=16, axis="Z"); K.move(lid, z=h / 2 - 0.025); UNION
      - hinge = K.box(name, (0.08, 0.18, 0.04)); K.move(hinge, x=-w / 2 + 0.1, z=h / 2 - 0.02); UNION
      - handle = K.box(name, (0.16, 0.03, 0.03)); K.move(handle, x=0.1, z=h / 2 - 0.015); UNION
    """
    raise NotImplementedError("loader_hatch")
```
Blueprint entry: {"id": "loader_hatch", "size": [0.7, 0.7, 0.1], "desc": "Loader hatch: flat ring with a round lid, hinge block and handle.", "material": "armor_sand", "max_tris": 250}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])
- roof_mg (size [0.3, 1.2, 0.35]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.