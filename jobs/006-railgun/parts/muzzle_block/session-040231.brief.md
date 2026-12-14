Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `muzzle_block`. Implement `build_muzzle_block` in build.py, in place, between `# FACTORY:BEGIN muzzle_block` and `# FACTORY:END muzzle_block`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_muzzle_block(bp: PartSpec) -> Object:
    """Muzzle frame on the rail ends: bevelled block with a square bore opening through it along Y and two small vent slots on its front (-Y) face.

    Input:  bp["size"] = [0.1, 0.06, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, l, h), bevel=0.008, bevel_segments=1)
      - square bore: cut = K.box(name, (0.032, l * 1.5, 0.032)); K.boolean(block, cut)
      - front vent slots: for x in (-0.032, 0.032): K.box(name, (0.012, 0.02, 0.06)) moved to (x, -l / 2, 0); DIFFERENCE   (0.01 m deep)
    """
    raise NotImplementedError("muzzle_block")
```
Blueprint entry: {"id": "muzzle_block", "size": [0.1, 0.06, 0.12], "desc": "Muzzle frame on the rail ends: bevelled block with a square bore opening through it along Y and two small vent slots on its front (-Y) face.", "material": "body_grey", "max_tris": 300}
Neighbours:
- this part sits against rail_assembly (size [0.08, 0.5, 0.1])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.