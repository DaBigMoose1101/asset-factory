Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `receiver_body`. Implement `build_receiver_body` in build.py, in place, between `# FACTORY:BEGIN receiver_body` and `# FACTORY:END receiver_body`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_receiver_body(bp: PartSpec) -> Object:
    """Bullpup receiver shell, a side-profile extrusion: slim front over the trigger, deeper stock section at the rear, ejection port on the right (-X) side behind the grip, selector on the left (+X) side, three shallow grooves along each rear side.

    Input:  bp["size"] = [0.065, 0.62, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2   (part frame: z = -0.04 is the underside ahead of the magazine)
      - side outline (y, z): (-hy, hz), (hy, hz), (hy, -hz), (0.19, -hz), (0.17, -0.04), (-hy + 0.06, -0.04), (-hy, -0.01)
        -> body = K.profile(name, points, depth=w - 0.004, axis="X")   (slim front, deeper stock section at the rear)
      - magazine opening: cut = K.box(name, (0.028, 0.078, 0.06)); K.move(cut, y=0.13, z=-0.04); K.boolean(body, cut)
      - top edge chamfers: for sx in (-1, 1): c = K.box(name, (0.014, l * 1.2, 0.014)); K.rotate(c, y_deg=45); K.move(c, x=sx * (w - 0.004) / 2, z=hz); K.boolean(body, c)
      - ejection port on the right (-X) side: cut = K.box(name, (0.02, 0.07, 0.025)); K.move(cut, x=-(w - 0.004) / 2, y=0.08, z=0.03); K.boolean(body, cut)
      - rear side grooves: for sx in (-1, 1) and z in (-0.045, -0.025, -0.005): g = K.box(name, (0.006, 0.12, 0.006)); K.move(g, x=sx * (w - 0.004) / 2, y=0.21, z=z); K.boolean(body, g)
      - selector lever on the left (+X) side: s = K.box(name, (0.004, 0.025, 0.008)); K.rotate(s, x_deg=20); K.move(s, x=w / 2 - 0.002, y=-0.03, z=0.0); UNION   (reaches x = +w/2)
      - K.bevel_edges(body, 0.003, segments=1)
    """
    raise NotImplementedError("receiver_body")
```
Blueprint entry: {"id": "receiver_body", "size": [0.065, 0.62, 0.14], "desc": "Bullpup receiver shell, a side-profile extrusion: slim front over the trigger, deeper stock section at the rear, ejection port on the right (-X) side behind the grip, selector on the left (+X) side, three shallow grooves along each rear side.", "material": "polymer_olive", "max_tris": 1500}
Neighbours:
- handguard (size [0.06, 0.18, 0.08]) attaches to this part and is built separately
- top_rail (size [0.025, 0.5, 0.015]) attaches to this part and is built separately
- pistol_grip (size [0.03, 0.05, 0.13]) attaches to this part and is built separately
- trigger_guard (size [0.02, 0.08, 0.04]) attaches to this part and is built separately
- magazine (size [0.025, 0.075, 0.17]) attaches to this part and is built separately
- mag_well (size [0.04, 0.09, 0.03]) attaches to this part and is built separately
- charging_handle (size [0.03, 0.04, 0.02]) attaches to this part and is built separately
- butt_pad (size [0.06, 0.02, 0.13]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.