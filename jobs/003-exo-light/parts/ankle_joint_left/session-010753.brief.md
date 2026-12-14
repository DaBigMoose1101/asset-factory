Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `ankle_joint_left`. Implement `build_ankle_joint_left` in build.py, in place, between `# FACTORY:BEGIN ankle_joint_left` and `# FACTORY:END ankle_joint_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_ankle_joint_left(bp: PartSpec) -> Object:
    """Ankle joint turning about X: cylinder with a bolted cap on its outer (+X) face.

    Input:  bp["size"] = [0.22, 0.2, 0.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2
      - drum = K.cylinder(name, radius=r, depth=0.18, segments=16, axis="X"); K.move(drum, x=-0.02)
      - cap = K.cylinder(name, radius=0.07, depth=0.04, segments=12, axis="X"); K.move(cap, x=w / 2 - 0.02); UNION   (outer face at +w/2)
      - bolts = K.ring_array(K.cylinder(name, radius=0.01, depth=0.01, segments=6, axis="X"), 4, 0.045, axis="X"); K.move(bolts, x=w / 2 - 0.005); UNION
    """
    raise NotImplementedError("ankle_joint_left")
```
Blueprint entry: {"id": "ankle_joint_left", "size": [0.22, 0.2, 0.2], "desc": "Ankle joint turning about X: cylinder with a bolted cap on its outer (+X) face.", "material": "frame_dark", "max_tris": 300}
Neighbours:
- this part sits against shin_left (size [0.2, 0.24, 0.62])
- metatarsal_left (size [0.16, 0.18, 0.42]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.