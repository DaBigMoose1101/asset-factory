Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `scope_mount`. Implement `build_scope_mount` in build.py, in place, between `# FACTORY:BEGIN scope_mount` and `# FACTORY:END scope_mount`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_scope_mount(bp: PartSpec) -> Object:
    """Scope mount: rail clamp base along Y with two ring saddles rising from it, each a short half-ring cradle open at the top.

    Input:  bp["size"] = [0.04, 0.18, 0.04] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - clamp base = K.box(name, (w, l, 0.012), bevel=0.002, bevel_segments=1); K.move(base, z=-h / 2 + 0.006)
      - two saddles: for y in (-0.06, 0.06): s = K.box(name, (w, 0.025, h - 0.012)); K.move(s, y=y, z=0.006)
        cradle cut: K.cylinder(name, radius=0.022, depth=0.04, segments=16, axis="Y") at (0, y, h / 2 + 0.006); DIFFERENCE from s   (a half-ring seat for the scope tube)
        UNION each saddle into the base
    """
    raise NotImplementedError("scope_mount")
```
Blueprint entry: {"id": "scope_mount", "size": [0.04, 0.18, 0.04], "desc": "Scope mount: rail clamp base along Y with two ring saddles rising from it, each a short half-ring cradle open at the top.", "material": "body_grey", "max_tris": 400}
Neighbours:
- this part sits against top_rail (size [0.025, 0.4, 0.015])
- scope (size [0.07, 0.32, 0.065]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.