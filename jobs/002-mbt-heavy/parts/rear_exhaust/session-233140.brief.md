Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `rear_exhaust`. Implement `build_rear_exhaust` in build.py, in place, between `# FACTORY:BEGIN rear_exhaust` and `# FACTORY:END rear_exhaust`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_rear_exhaust(bp: PartSpec) -> Object:
    """Wide exhaust grille on the rear plate: frame with a deep recess on its rear (+Y) face filled with horizontal louvres.

    Input:  bp["size"] = [2, 0.12, 0.35] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - frame = K.box(name, (w, l, h), bevel=0.01, bevel_segments=1)
      - recess in the rear (+Y) face: cut = K.box(name, (w - 0.1, 0.1, h - 0.08)); K.move(cut, y=l / 2); K.boolean(frame, cut)   (0.05 m deep)
      - louvres: s = K.box(name, (w - 0.1, 0.05, 0.015)); K.rotate(s, x_deg=-30); K.move(s, y=l / 2 - 0.035, z=-h / 2 + 0.07);
        K.array(s, 6, (0, 0, (h - 0.14) / 5)); UNION into frame   (louvres sit inside the recess, never past y = +l/2)
    """
    raise NotImplementedError("rear_exhaust")
```
Blueprint entry: {"id": "rear_exhaust", "size": [2.0, 0.12, 0.35], "desc": "Wide exhaust grille on the rear plate: frame with a deep recess on its rear (+Y) face filled with horizontal louvres.", "material": "gun_steel", "max_tris": 400}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.