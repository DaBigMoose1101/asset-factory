Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `fuselage_mid`. Implement `build_fuselage_mid` in build.py, in place, between `# FACTORY:BEGIN fuselage_mid` and `# FACTORY:END fuselage_mid`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_fuselage_mid(bp: PartSpec) -> Object:
    """Mid fuselage: hexagonal cross-section extruded along Y with chamfered corners, slightly narrower at the rear, two panel grooves around it.

    Input:  bp["size"] = [2.4, 5, 1.8] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2, h / 2
      - hexagonal front outline (x, z): (-hx + 0.3, -hz), (hx - 0.3, -hz), (hx, -hz + 0.5), (hx, hz - 0.4), (hx - 0.4, hz), (-hx + 0.4, hz), (-hx, hz - 0.4), (-hx, -hz + 0.5)
        -> body = K.profile(name, points, depth=l, axis="Y")
      - K.taper(body, axis="Y", factor=0.85)   (rear end narrower; the front keeps the full size)
      - panel grooves: for y in (-1.0, 1.0): cut four strips as for the nose (0.03 m wide, 0.02 m deep) on the top, bottom and both sides
      - K.bevel_edges(body, 0.02, segments=1)
    """
    raise NotImplementedError("fuselage_mid")
```
Blueprint entry: {"id": "fuselage_mid", "size": [2.4, 5.0, 1.8], "desc": "Mid fuselage: hexagonal cross-section extruded along Y with chamfered corners, slightly narrower at the rear, two panel grooves around it.", "material": "hull_light", "max_tris": 900}
Neighbours:
- this part sits against fuselage_front (size [1.8, 5.5, 1.5])
- tail_section (size [1.2, 3.0, 1.0]) attaches to this part and is built separately
- dorsal_spine (size [0.5, 4.5, 0.35]) attaches to this part and is built separately
- rcs_block (size [0.25, 0.25, 0.25]) attaches to this part and is built separately
- engine_left (size [1.3, 3.7, 1.3]) attaches to this part and is built separately
- wing_left (size [4.2, 3.6, 0.25]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.