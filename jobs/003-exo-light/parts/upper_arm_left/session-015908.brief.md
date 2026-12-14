Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `upper_arm_left`. Implement `build_upper_arm_left` in build.py, in place, between `# FACTORY:BEGIN upper_arm_left` and `# FACTORY:END upper_arm_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_upper_arm_left(bp: PartSpec) -> Object:
    """Upper arm strut hanging down: box strut with a bolted armour plate on its outer (+X) face.

    Input:  bp["size"] = [0.18, 0.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - strut = K.box(name, (0.12, 0.14, h), bevel=0.01, bevel_segments=1)
      - outer plate = K.box(name, (0.03, l, h * 0.65), bevel=0.008, bevel_segments=1); K.move(it, x=w / 2 - 0.025); UNION
      - plate bolts: for (y, z) in ((-0.06, 0.12), (0.06, 0.12), (-0.06, -0.12), (0.06, -0.12)): K.cylinder(name, radius=0.012, depth=0.015, segments=6, axis="X")
        moved to (w / 2 - 0.0075, y, z); UNION   (heads end at x = +w/2)
      - inner cable conduit = K.cylinder(name, radius=0.02, depth=h * 0.7, segments=8, axis="Z"); K.move(it, x=-w / 2 + 0.02); UNION
    """
    raise NotImplementedError("upper_arm_left")
```
Blueprint entry: {"id": "upper_arm_left", "size": [0.18, 0.2, 0.5], "desc": "Upper arm strut hanging down: box strut with a bolted armour plate on its outer (+X) face.", "material": "frame_dark", "max_tris": 300}
Neighbours:
- this part sits against shoulder_left (size [0.32, 0.42, 0.3])
- elbow_joint_left (size [0.24, 0.18, 0.18]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.