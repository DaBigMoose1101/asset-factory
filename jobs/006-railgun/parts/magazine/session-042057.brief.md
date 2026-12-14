Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `magazine`. Implement `build_magazine` in build.py, in place, between `# FACTORY:BEGIN magazine` and `# FACTORY:END magazine`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_magazine(bp: PartSpec) -> Object:
    """Detachable slug magazine: straight blocky box with chamfered vertical edges, a long window slot on the left (+X) side, two grip ribs on the front, a wider base plate.

    Input:  bp["size"] = [0.035, 0.09, 0.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.004, l - 0.006, h - 0.012)); K.move(body, z=0.006)
      - vertical edge chamfers: for sx in (-1, 1) and sy in (-1, 1): c = K.box(name, (0.008, 0.008, h * 1.2)); K.rotate(c, z_deg=45);
        K.move(c, x=sx * (w - 0.004) / 2, y=sy * (l - 0.006) / 2); K.boolean(body, c)
      - window slot on the +X side: K.box(name, (0.006, 0.012, h * 0.6)) at (w / 2 - 0.002, 0, 0.01); DIFFERENCE
      - front grip ribs: for z in (-0.03, 0.0): K.box(name, (w - 0.01, 0.003, 0.008)) at (0, -l / 2 + 0.0015, z); UNION   (front at -l/2)
      - base plate = K.box(name, (w, l, 0.012), bevel=0.003, bevel_segments=1); K.move(it, z=-h / 2 + 0.006); UNION
    """
    raise NotImplementedError("magazine")
```
Blueprint entry: {"id": "magazine", "size": [0.035, 0.09, 0.15], "desc": "Detachable slug magazine: straight blocky box with chamfered vertical edges, a long window slot on the left (+X) side, two grip ribs on the front, a wider base plate.", "material": "body_grey", "max_tris": 400}
Neighbours:
- this part sits against receiver_block (size [0.09, 0.5, 0.16])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.