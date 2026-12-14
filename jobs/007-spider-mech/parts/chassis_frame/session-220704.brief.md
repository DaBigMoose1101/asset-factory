Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `chassis_frame`. Implement `build_chassis_frame` in build.py, in place, between `# FACTORY:BEGIN chassis_frame` and `# FACTORY:END chassis_frame`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_chassis_frame(bp: PartSpec) -> Object:
    """Belly chassis under the armour shell: long frame block, wider at the top than the bottom, a flat skid plate underneath, four hip mount blocks on its side faces.

    Input:  bp["size"] = [1, 2.16, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.profile(name, points=[(-w / 2, h / 2), (w / 2, h / 2), (w / 2 - 0.12, -h / 2 + 0.08), (-w / 2 + 0.12, -h / 2 + 0.08)], depth=l, axis="Y")   (points are (x, z): a trapezoid, full width at the top)
      - K.bevel_edges(body, 0.02, segments=2)
      - skid = K.box(name, (w - 0.34, l - 0.3, 0.08), bevel=0.01); K.move(skid, z=-h / 2 + 0.04)   (bottom at -h/2)
      - hip mounts: for (sx, y) in ((1, -0.82), (1, 0.62), (-1, -0.82), (-1, 0.62)): m = K.box(name, (0.1, 0.32, 0.26), bevel=0.01); K.move(m, x=sx * (w / 2 - 0.05), y=y, z=h / 2 - 0.13)
      - side rails: for sx in (1, -1): rail = K.box(name, (0.03, l - 0.5, 0.05)); K.move(rail, x=sx * (w / 2 - 0.1), z=-0.02)
      - return K.join(name, [body, skid, mounts..., rails...])   (no booleans in this part)
    """
    raise NotImplementedError("chassis_frame")
```
Blueprint entry: {"id": "chassis_frame", "size": [1.0, 2.16, 0.4], "desc": "Belly chassis under the armour shell: long frame block, wider at the top than the bottom, a flat skid plate underneath, four hip mount blocks on its side faces.", "features": ["w, l, h = bp[\"size\"]", "body = K.profile(name, points=[(-w / 2, h / 2), (w / 2, h / 2), (w / 2 - 0.12, -h / 2 + 0.08), (-w / 2 + 0.12, -h / 2 + 0.08)], depth=l, axis=\"Y\")   (points are (x, z): a trapezoid, full width at the top)", "K.bevel_edges(body, 0.02, segments=2)", "skid = K.box(name, (w - 0.34, l - 0.3, 0.08), bevel=0.01); K.move(skid, z=-h / 2 + 0.04)   (bottom at -h/2)", "hip mounts: for (sx, y) in ((1, -0.82), (1, 0.62), (-1, -0.82), (-1, 0.62)): m = K.box(name, (0.1, 0.32, 0.26), bevel=0.01); K.move(m, x=sx * (w / 2 - 0.05), y=y, z=h / 2 - 0.13)", "side rails: for sx in (1, -1): rail = K.box(name, (0.03, l - 0.5, 0.05)); K.move(rail, x=sx * (w / 2 - 0.1), z=-0.02)", "return K.join(name, [body, skid, mounts..., rails...])   (no booleans in this part)"], "material": "frame_dark", "max_tris": 600}
Neighbours:
- carapace (size [1.3, 2.28, 0.6]) attaches to this part and is built separately
- sensor_face (size [0.7, 0.3, 0.4]) attaches to this part and is built separately
- front_blade_left (size [0.1, 1.7, 0.55]) attaches to this part and is built separately
- hip_joint_front_left (size [0.36, 0.34, 0.34]) attaches to this part and is built separately
- hip_joint_rear_left (size [0.36, 0.34, 0.34]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.