Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `elbow_joint_left`. Implement `build_elbow_joint_left` in build.py, in place, between `# FACTORY:BEGIN elbow_joint_left` and `# FACTORY:END elbow_joint_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_elbow_joint_left(bp: PartSpec) -> Object:
    """Elbow joint turning about X: cylinder with bolted caps on both ends.

    Input:  bp["size"] = [0.24, 0.18, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.04, segments=16, axis="X")
      - caps: for sx in (-1, 1): K.cylinder(name, radius=0.06, depth=0.02, segments=12, axis="X") moved to x = sx * (w / 2 - 0.01); UNION   (ends at +/- w/2)
    """
    raise NotImplementedError("elbow_joint_left")
```
Blueprint entry: {"id": "elbow_joint_left", "size": [0.24, 0.18, 0.18], "desc": "Elbow joint turning about X: cylinder with bolted caps on both ends.", "material": "frame_dark", "max_tris": 200}
Neighbours:
- this part sits against upper_arm_left (size [0.18, 0.2, 0.5])
- forearm_left (size [0.2, 0.22, 0.48]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.