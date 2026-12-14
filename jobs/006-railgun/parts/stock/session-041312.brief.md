Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `stock`. Implement `build_stock` in build.py, in place, between `# FACTORY:BEGIN stock` and `# FACTORY:END stock`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_stock(bp: PartSpec) -> Object:
    """Skeleton stock: side-profile frame with a large cut-out window in the middle, a raised cheek riser on top, bevelled edges.

    Input:  bp["size"] = [0.06, 0.28, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, hz), (hy - 0.04, hz), (hy, hz - 0.02), (hy, -hz), (-hy + 0.08, -hz), (-hy, -hz + 0.07)
        -> frame = K.profile(name, points, depth=w - 0.012, axis="X")
      - window: cut = K.box(name, (w, 0.15, 0.06), bevel=0.01, bevel_segments=1); K.move(cut, y=0.01, z=-0.01); K.boolean(frame, cut)
      - cheek riser = K.box(name, (w, 0.12, 0.025), bevel=0.006, bevel_segments=1); K.move(it, y=-0.02, z=hz - 0.0125); K.boolean(frame, it, op="UNION")   (full width, top at +h/2)
      - K.bevel_edges(frame, 0.004, segments=1)
    """
    raise NotImplementedError("stock")
```
Blueprint entry: {"id": "stock", "size": [0.06, 0.28, 0.14], "desc": "Skeleton stock: side-profile frame with a large cut-out window in the middle, a raised cheek riser on top, bevelled edges.", "material": "polymer_black", "max_tris": 700}
Neighbours:
- this part sits against receiver_block (size [0.09, 0.5, 0.16])
- butt_pad (size [0.065, 0.025, 0.15]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.