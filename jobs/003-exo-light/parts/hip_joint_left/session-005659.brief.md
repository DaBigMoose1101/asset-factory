Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `hip_joint_left`. Implement `build_hip_joint_left` in build.py, in place, between `# FACTORY:BEGIN hip_joint_left` and `# FACTORY:END hip_joint_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hip_joint_left(bp: PartSpec) -> Object:
    """Hip joint drum turning about X: cylinder with a raised cap and six bolts on its outer (+X) face.

    Input:  bp["size"] = [0.2, 0.3, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 350 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=0.16, segments=16, axis="X"); K.move(drum, x=-0.02)   (spans x -0.1..0.06)
      - cap = K.cylinder(name, radius=0.1, depth=0.03, segments=16, axis="X"); K.move(cap, x=0.075); UNION   (x 0.06..0.09)
      - bolts = K.ring_array(K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"), 6, 0.07, axis="X");
        K.move(bolts, x=w / 2 - 0.01); UNION   (bolt heads end at x = +w/2)
    """
    raise NotImplementedError("hip_joint_left")
```
Blueprint entry: {"id": "hip_joint_left", "size": [0.2, 0.3, 0.3], "desc": "Hip joint drum turning about X: cylinder with a raised cap and six bolts on its outer (+X) face.", "material": "frame_dark", "max_tris": 350}
Neighbours:
- this part sits against pelvis_block (size [0.7, 0.4, 0.3])
- thigh_left (size [0.24, 0.28, 0.66]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.