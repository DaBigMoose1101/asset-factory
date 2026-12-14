Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `mag_well`. Implement `build_mag_well` in build.py, in place, between `# FACTORY:BEGIN mag_well` and `# FACTORY:END mag_well`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_mag_well(bp: PartSpec) -> Object:
    """Flared magazine well collar: rectangular ring around the magazine, wider at the bottom, with a small release button on the left (+X) side.

    Input:  bp["size"] = [0.045, 0.1, 0.025] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - collar = K.box(name, (w - 0.004, l, h)); K.rotate(collar, x_deg=180); K.taper(collar, axis="Z", factor=0.85); K.rotate(collar, x_deg=180)   (wider at the bottom)
      - opening: cut = K.box(name, (0.037, 0.092, h * 1.5)); K.boolean(collar, cut)
      - release button on the +X side: K.box(name, (0.004, 0.015, 0.01)) moved to (w / 2 - 0.002, 0.03, 0.0); UNION   (reaches x = +w/2)
    """
    raise NotImplementedError("mag_well")
```
Blueprint entry: {"id": "mag_well", "size": [0.045, 0.1, 0.025], "desc": "Flared magazine well collar: rectangular ring around the magazine, wider at the bottom, with a small release button on the left (+X) side.", "material": "body_grey", "max_tris": 200}
Neighbours:
- this part sits against receiver_block (size [0.09, 0.5, 0.16])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.