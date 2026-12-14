Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `metatarsal_left`. Implement `build_metatarsal_left` in build.py, in place, between `# FACTORY:BEGIN metatarsal_left` and `# FACTORY:END metatarsal_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_metatarsal_left(bp: PartSpec) -> Object:
    """Long metatarsal strut built upright along Z (the blueprint tilts it forward): box strut with a coil-spring damper on its back (+Y) face.

    Input:  bp["size"] = [0.16, 0.18, 0.42] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: ankle end at +Z, toe end at -Z)
      - strut = K.box(name, (0.12, 0.12, h), bevel=0.01, bevel_segments=1)
      - front plate = K.box(name, (w, 0.03, h * 0.6), bevel=0.008, bevel_segments=1); K.move(it, y=-l / 2 + 0.015); UNION   (front at -l/2)
      - damper rod = K.cylinder(name, radius=0.015, depth=h * 0.7, segments=8, axis="Z"); K.move(it, y=l / 2 - 0.035); UNION
      - spring coils: for z in (-0.08, 0.0, 0.08): K.tube(name, radius_outer=0.035, radius_inner=0.025, depth=0.02, segments=8, axis="Z")
        moved to (0, l / 2 - 0.035, z); UNION   (back at +l/2)
    """
    raise NotImplementedError("metatarsal_left")
```
Blueprint entry: {"id": "metatarsal_left", "size": [0.16, 0.18, 0.42], "desc": "Long metatarsal strut built upright along Z (the blueprint tilts it forward): box strut with a coil-spring damper on its back (+Y) face.", "material": "armor_grey", "max_tris": 400, "rotation": [-48, 0, 0]}
Neighbours:
- this part sits against ankle_joint_left (size [0.22, 0.2, 0.2])
- foot_left (size [0.34, 0.6, 0.12]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.