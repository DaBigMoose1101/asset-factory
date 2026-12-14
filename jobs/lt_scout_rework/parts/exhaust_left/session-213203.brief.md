Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `exhaust_left`. Implement `build_exhaust_left` in build.py, in place, between `# FACTORY:BEGIN exhaust_left` and `# FACTORY:END exhaust_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_exhaust_left(bp: PartSpec) -> Object:
    """Exhaust box on the rear plate with three horizontal slots on its rear (+Y) face.

    Input:  bp["size"] = [0.4, 0.2, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h), bevel=0.012, bevel_segments=1)
      - three slots in the rear (+Y) face: for z in (-0.07, 0.0, 0.07): cutter K.box(name, (w * 0.7, 0.08, 0.03)),
        K.move(cutter, y=l / 2, z=z); K.boolean(body, cutter)   (0.04 m deep slots)
    """
    raise NotImplementedError("exhaust_left")
```
Blueprint entry: {"id": "exhaust_left", "size": [0.4, 0.2, 0.25], "desc": "Exhaust box on the rear plate with three horizontal slots on its rear (+Y) face.", "material": "gun_steel", "max_tris": 200}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.