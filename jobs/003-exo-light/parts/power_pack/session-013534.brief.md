Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `power_pack`. Implement `build_power_pack` in build.py, in place, between `# FACTORY:BEGIN power_pack` and `# FACTORY:END power_pack`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_power_pack(bp: PartSpec) -> Object:
    """Backpack power unit: box with bevelled rear edges, two vent grilles on its rear (+Y) face, two exhaust stacks on top.

    Input:  bp["size"] = [0.75, 0.4, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l, h - 0.12), bevel=0.04, bevel_segments=2); K.move(body, z=-0.06)
      - vents on the rear (+Y) face: for sx in (-1, 1): cut = K.box(name, (0.25, 0.06, 0.3)); K.move(cut, x=sx * 0.18, y=l / 2, z=-0.08); K.boolean(body, cut)
        slats: s = K.box(name, (0.23, 0.03, 0.015)); K.rotate(s, x_deg=30); K.move(s, x=sx * 0.18, y=l / 2 - 0.02, z=-0.2);
        K.array(s, 6, (0, 0, 0.048)); UNION   (slats stay inside the recess)
      - exhaust stacks: for sx in (-1, 1): K.tube(name, radius_outer=0.05, radius_inner=0.035, depth=0.14, segments=10, axis="Z")
        moved to (sx * 0.2, 0.05, h / 2 - 0.07); UNION   (tops at +h/2, bases sunk into the body)
    """
    raise NotImplementedError("power_pack")
```
Blueprint entry: {"id": "power_pack", "size": [0.75, 0.4, 0.7], "desc": "Backpack power unit: box with bevelled rear edges, two vent grilles on its rear (+Y) face, two exhaust stacks on top.", "material": "armor_grey", "max_tris": 600}
Neighbours:
- this part sits against torso_frame (size [0.8, 0.45, 0.85])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.