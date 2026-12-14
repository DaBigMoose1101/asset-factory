Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `thigh_left`. Implement `build_thigh_left` in build.py, in place, between `# FACTORY:BEGIN thigh_left` and `# FACTORY:END thigh_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_thigh_left(bp: PartSpec) -> Object:
    """Thigh segment built upright along Z (the blueprint tilts it): tapered box strut wider at the hip (+Z) end, a bevelled armour plate on its front (-Y) face, a piston down its back (+Y) face.

    Input:  bp["size"] = [0.24, 0.28, 0.66] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: hip end at +Z, knee end at -Z; the blueprint rotation tilts it)
      - strut = K.box(name, (0.2, 0.2, h), bevel=0.015, bevel_segments=1); K.taper(strut, axis="Z", factor=1.2)
        (knee end 0.2 x 0.2, hip end 0.24 x 0.24)
      - front plate = K.box(name, (0.2, 0.04, h * 0.7), bevel=0.01, bevel_segments=1); K.move(it, y=-l / 2 + 0.02, z=0.04); UNION   (front at -l/2)
      - piston down the back: rod = K.cylinder(name, radius=0.02, depth=h * 0.8, segments=8, axis="Z"); K.move(rod, y=l / 2 - 0.025, z=-0.02);
        sleeve = K.cylinder(name, radius=0.025, depth=h * 0.4, segments=8, axis="Z"); K.move(sleeve, y=l / 2 - 0.025, z=h * 0.15); UNION both
        (back at +l/2; the sleeve sinks into the strut)
    """
    raise NotImplementedError("thigh_left")
```
Blueprint entry: {"id": "thigh_left", "size": [0.24, 0.28, 0.66], "desc": "Thigh segment built upright along Z (the blueprint tilts it): tapered box strut wider at the hip (+Z) end, a bevelled armour plate on its front (-Y) face, a piston down its back (+Y) face.", "material": "armor_grey", "max_tris": 500, "rotation": [-28, 0, 0]}
Neighbours:
- this part sits against hip_joint_left (size [0.2, 0.3, 0.3])
- knee_joint_left (size [0.28, 0.26, 0.26]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.