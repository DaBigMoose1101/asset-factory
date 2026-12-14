Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `butt_pad`. Implement `build_butt_pad` in build.py, in place, between `# FACTORY:BEGIN butt_pad` and `# FACTORY:END butt_pad`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_butt_pad(bp: PartSpec) -> Object:
    """Rubber butt pad on the rear (+Y) end of the stock: rounded-rectangle plate with three horizontal grip ridges on its rear face.

    Input:  bp["size"] = [0.06, 0.02, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 260 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (w, l, h), bevel=0.008, bevel_segments=2)
      - grip ridges on the rear (+Y) face: for z in (-0.035, 0.0, 0.035): g = K.box(name, (w * 1.2, 0.006, 0.006)); K.move(g, y=l / 2, z=z); DIFFERENCE
    """
    raise NotImplementedError("butt_pad")
```
Blueprint entry: {"id": "butt_pad", "size": [0.06, 0.02, 0.13], "desc": "Rubber butt pad on the rear (+Y) end of the stock: rounded-rectangle plate with three horizontal grip ridges on its rear face.", "material": "rubber", "max_tris": 260}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.