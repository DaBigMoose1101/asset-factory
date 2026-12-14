Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `top_rail`. Implement `build_top_rail` in build.py, in place, between `# FACTORY:BEGIN top_rail` and `# FACTORY:END top_rail`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_top_rail(bp: PartSpec) -> Object:
    """Picatinny rail along Y: flat base, dovetail top with bevelled sides, evenly spaced cross slots.

    Input:  bp["size"] = [0.025, 0.5, 0.015] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hz = h / 2
      - profile (x, z) seen from the front: (-0.008, -hz), (0.008, -hz), (0.008, -hz + 0.006), (w / 2, 0.0), (w / 2, hz - 0.002),
        (w / 2 - 0.002, hz), (-w / 2 + 0.002, hz), (-w / 2, hz - 0.002), (-w / 2, 0.0), (-0.008, -hz + 0.006)
        -> rail = K.profile(name, points, depth=l, axis="Y")   (narrow base, wide dovetail top)
      - cross slots: s = K.box(name, (w * 1.2, 0.005, 0.005)); K.move(s, y=-l / 2 + 0.01, z=hz); n = int((l - 0.02) / 0.02) + 1;
        K.array(s, n, (0, (l - 0.02) / (n - 1), 0)); K.boolean(rail, s)   (0.0025 m deep notches every 0.02 m)
    """
    raise NotImplementedError("top_rail")
```
Blueprint entry: {"id": "top_rail", "size": [0.025, 0.5, 0.015], "desc": "Picatinny rail along Y: flat base, dovetail top with bevelled sides, evenly spaced cross slots.", "material": "metal_dark", "max_tris": 700}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])
- front_sight (size [0.022, 0.025, 0.035]) attaches to this part and is built separately
- rear_sight (size [0.022, 0.03, 0.03]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.