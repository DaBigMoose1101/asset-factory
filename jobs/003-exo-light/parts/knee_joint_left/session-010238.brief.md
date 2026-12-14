Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `knee_joint_left`. Implement `build_knee_joint_left` in build.py, in place, between `# FACTORY:BEGIN knee_joint_left` and `# FACTORY:END knee_joint_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_knee_joint_left(bp: PartSpec) -> Object:
    """Knee joint turning about X: cylinder with a curved knee cap plate on its front (-Y) side.

    Input:  bp["size"] = [0.28, 0.26, 0.26] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 250 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=w, segments=16, axis="X")
      - knee cap = K.box(name, (w - 0.06, 0.05, 0.16), bevel=0.015, bevel_segments=1); K.move(it, y=-l / 2 + 0.025); UNION   (front at -l/2)
    """
    raise NotImplementedError("knee_joint_left")
```
Blueprint entry: {"id": "knee_joint_left", "size": [0.28, 0.26, 0.26], "desc": "Knee joint turning about X: cylinder with a curved knee cap plate on its front (-Y) side.", "material": "frame_dark", "max_tris": 250}
Neighbours:
- this part sits against thigh_left (size [0.24, 0.28, 0.66])
- shin_left (size [0.2, 0.24, 0.62]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.