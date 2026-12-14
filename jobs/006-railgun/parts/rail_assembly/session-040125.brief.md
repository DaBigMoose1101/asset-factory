Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `rail_assembly`. Implement `build_rail_assembly` in build.py, in place, between `# FACTORY:BEGIN rail_assembly` and `# FACTORY:END rail_assembly`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_rail_assembly(bp: PartSpec) -> Object:
    """Twin exposed rails along Y: a top and a bottom rail bar with a square gap between them, held by four insulator plates on each side with lightening slots.

    Input:  bp["size"] = [0.08, 0.5, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; gap = 0.03 (square bore between the rails)
      - rails: for sz in (-1, 1): r = K.box(name, (0.04, l, (h - gap) / 2 - 0.01), bevel=0.003, bevel_segments=1); K.move(r, z=sz * (gap / 2 + ((h - gap) / 2 - 0.01) / 2)); join them
      - insulator plates on both sides: for sx in (-1, 1) and i in range(4): p = K.box(name, (0.02, 0.08, h)); K.move(p, x=sx * (w / 2 - 0.01), y=-l / 2 + 0.06 + i * (l - 0.12) / 3)
        slot: K.box(name, (0.04, 0.04, 0.03)) at the same (x, y), z=0; DIFFERENCE from the plate; UNION the plate into the rails
        (plates reach x = +/- w/2 and z = +/- h/2; they leave the bore gap open)
    """
    raise NotImplementedError("rail_assembly")
```
Blueprint entry: {"id": "rail_assembly", "size": [0.08, 0.5, 0.1], "desc": "Twin exposed rails along Y: a top and a bottom rail bar with a square gap between them, held by four insulator plates on each side with lightening slots.", "material": "rail_copper", "max_tris": 900}
Neighbours:
- this part sits against receiver_block (size [0.09, 0.5, 0.16])
- muzzle_block (size [0.1, 0.06, 0.12]) attaches to this part and is built separately
- capacitor_bank (size [0.08, 0.44, 0.06]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.