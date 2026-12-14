Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `shoulder_left`. Implement `build_shoulder_left` in build.py, in place, between `# FACTORY:BEGIN shoulder_left` and `# FACTORY:END shoulder_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_shoulder_left(bp: PartSpec) -> Object:
    """Shoulder pauldron: bevelled armour shell sloping down toward the outer (+X) side, a joint drum underneath turning about X.

    Input:  bp["size"] = [0.32, 0.42, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2, h / 2
      - shell outline (x, z), front view: (-hx, -0.02), (-hx, hz - 0.06), (-hx + 0.08, hz), (hx - 0.1, hz - 0.04), (hx, hz - 0.14), (hx, -0.04)
        -> K.profile(name, points, depth=l, axis="Y")   (slopes down toward the outer +X side)
      - K.bevel_edges(shell, 0.015, segments=1)
      - joint drum = K.cylinder(name, radius=0.1, depth=0.2, segments=16, axis="X"); K.move(it, x=-0.02, z=-hz + 0.1); UNION   (bottom at -h/2)
      - edge lip = K.box(name, (0.04, l, 0.05)) at (hx - 0.02, 0, -0.065); UNION   (a thicker rim along the outer lower edge)
    """
    raise NotImplementedError("shoulder_left")
```
Blueprint entry: {"id": "shoulder_left", "size": [0.32, 0.42, 0.3], "desc": "Shoulder pauldron: bevelled armour shell sloping down toward the outer (+X) side, a joint drum underneath turning about X.", "material": "armor_grey", "max_tris": 400}
Neighbours:
- this part sits against torso_frame (size [0.8, 0.45, 0.85])
- upper_arm_left (size [0.18, 0.2, 0.5]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.