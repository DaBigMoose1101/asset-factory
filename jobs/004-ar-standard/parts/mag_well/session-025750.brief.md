Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `mag_well`. Implement `build_mag_well` in build.py, in place, between `# FACTORY:BEGIN mag_well` and `# FACTORY:END mag_well`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_mag_well(bp: PartSpec) -> Object:
    """Flared magazine well collar under the receiver: rectangular ring around the magazine opening, flaring wider toward the bottom.

    Input:  bp["size"] = [0.04, 0.09, 0.03] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - collar = K.box(name, (w, l, h)); K.rotate(collar, x_deg=180); K.taper(collar, axis="Z", factor=0.8); K.rotate(collar, x_deg=180)
        (wider at the bottom, 0.8 of that at the top)
      - opening: cut = K.box(name, (0.027, 0.077, h * 1.5)); K.boolean(collar, cut)
      - K.bevel_edges(collar, 0.002, segments=1)
    """
    raise NotImplementedError("mag_well")
```
Blueprint entry: {"id": "mag_well", "size": [0.04, 0.09, 0.03], "desc": "Flared magazine well collar under the receiver: rectangular ring around the magazine opening, flaring wider toward the bottom.", "material": "polymer_olive", "max_tris": 200}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.