Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `control_bar`. Implement `build_control_bar` in build.py, in place, between `# FACTORY:BEGIN control_bar` and `# FACTORY:END control_bar`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_control_bar(bp: PartSpec) -> Object:
    """Control bar across the cage front at hand height: round bar between the cage sides with two upright grips.

    Input:  bp["size"] = [0.85, 0.2, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 320 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - bar = K.cylinder(name, radius=0.025, depth=w - 0.06, segments=8, axis="X"); K.move(bar, z=-0.06)
      - side brackets: for sx in (-1, 1): K.box(name, (0.04, l, 0.12)) moved to (sx * (w / 2 - 0.02), 0, -h / 2 + 0.06); UNION
      - grips: for sx in (-1, 1): K.cylinder(name, radius=0.022, depth=0.17, segments=8, axis="Z") moved to (sx * 0.24, 0, h / 2 - 0.085); UNION   (tops at +h/2)
      - grip buttons: for sx in (-1, 1): K.box(name, (0.03, 0.03, 0.02)) moved to (sx * 0.24, -0.025, h / 2 - 0.03); UNION
    """
    raise NotImplementedError("control_bar")
```
Blueprint entry: {"id": "control_bar", "size": [0.85, 0.2, 0.25], "desc": "Control bar across the cage front at hand height: round bar between the cage sides with two upright grips.", "material": "frame_dark", "max_tris": 320}
Neighbours:
- this part sits against cockpit_cage (size [0.95, 0.95, 1.2])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.