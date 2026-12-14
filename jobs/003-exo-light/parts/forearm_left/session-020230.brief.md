Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `forearm_left`. Implement `build_forearm_left` in build.py, in place, between `# FACTORY:BEGIN forearm_left` and `# FACTORY:END forearm_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_forearm_left(bp: PartSpec) -> Object:
    """Forearm built upright along Z (the blueprint tilts it forward): armoured box wider at the wrist end (-Z), a piston along its inner (-X) face.

    Input:  bp["size"] = [0.2, 0.22, 0.48] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: elbow end at +Z, wrist end at -Z)
      - body = K.box(name, (0.16, 0.18, h), bevel=0.015, bevel_segments=1); K.taper(body, axis="Z", factor=0.8)   (narrower at the elbow)
      - wrist cuff = K.box(name, (w, l, 0.06), bevel=0.01, bevel_segments=1); K.move(it, z=-h / 2 + 0.03); UNION   (fills the bbox in x and y)
      - outer plate = K.box(name, (0.02, 0.16, h * 0.55)); K.move(it, x=w / 2 - 0.01, z=-0.03); UNION
      - inner piston: rod = K.cylinder(name, radius=0.018, depth=h * 0.6, segments=8, axis="Z"); sleeve = K.cylinder(name, radius=0.025, depth=h * 0.3, segments=8, axis="Z");
        move both to x=-w / 2 + 0.025 (sleeve z=+h * 0.12); UNION both
    """
    raise NotImplementedError("forearm_left")
```
Blueprint entry: {"id": "forearm_left", "size": [0.2, 0.22, 0.48], "desc": "Forearm built upright along Z (the blueprint tilts it forward): armoured box wider at the wrist end (-Z), a piston along its inner (-X) face.", "material": "armor_grey", "max_tris": 400, "rotation": [-66, 0, 0]}
Neighbours:
- this part sits against elbow_joint_left (size [0.24, 0.18, 0.18])
- hand_left (size [0.2, 0.25, 0.22]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.