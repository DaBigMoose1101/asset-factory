Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `receiver_block`. Implement `build_receiver_block` in build.py, in place, between `# FACTORY:BEGIN receiver_block` and `# FACTORY:END receiver_block`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_receiver_block(bp: PartSpec) -> Object:
    """Blocky rectangular receiver: box with chamfered long edges, two panel seam grooves around it, a grid of heat vent slots on the right (-X) side, a magazine opening underneath, a thin indicator strip recess along the left (+X) side.

    Input:  bp["size"] = [0.09, 0.5, 0.16] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2   (the receiver is centred at world y 0, so local y = world y)
      - body = K.box(name, (w, l, h))
      - long edge chamfers: for sx in (-1, 1) and sz in (-1, 1): c = K.box(name, (0.016, l * 1.2, 0.016)); K.rotate(c, y_deg=45); K.move(c, x=sx * hx, z=sz * hz); K.boolean(body, c)
      - panel seams around the body at y in (-0.1, 0.12): strips K.box(name, (w * 1.2, 0.004, 0.004)) at (0, y, +/- hz) and K.box(name, (0.004, 0.004, h * 1.2)) at (+/- hx, y, 0); DIFFERENCE each
      - heat vents on the right (-X) side: v = K.box(name, (0.01, 0.03, 0.008)); K.move(v, x=-hx, y=-0.04, z=0.02); K.array(v, 4, (0, 0.04, 0));
        copy it for z = 0.045 and z = 0.07; DIFFERENCE all   (a 4 x 3 grid of slots 0.005 m deep)
      - magazine opening: cut = K.box(name, (0.037, 0.092, 0.06)); K.move(cut, y=-0.14, z=-hz); K.boolean(body, cut)
      - indicator strip recess on the left (+X) side: s = K.box(name, (0.006, 0.3, 0.008)); K.move(s, x=hx, y=-0.05, z=0.05); K.boolean(body, s)
    """
    raise NotImplementedError("receiver_block")
```
Blueprint entry: {"id": "receiver_block", "size": [0.09, 0.5, 0.16], "desc": "Blocky rectangular receiver: box with chamfered long edges, two panel seam grooves around it, a grid of heat vent slots on the right (-X) side, a magazine opening underneath, a thin indicator strip recess along the left (+X) side.", "material": "body_grey", "max_tris": 1200}
Neighbours:
- rail_assembly (size [0.08, 0.5, 0.1]) attaches to this part and is built separately
- top_rail (size [0.025, 0.4, 0.015]) attaches to this part and is built separately
- stock (size [0.06, 0.28, 0.14]) attaches to this part and is built separately
- pistol_grip (size [0.032, 0.055, 0.13]) attaches to this part and is built separately
- trigger_guard (size [0.02, 0.07, 0.04]) attaches to this part and is built separately
- magazine (size [0.035, 0.09, 0.15]) attaches to this part and is built separately
- mag_well (size [0.045, 0.1, 0.025]) attaches to this part and is built separately
- power_cell (size [0.03, 0.16, 0.06]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.