Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `shin_left`. Implement `build_shin_left` in build.py, in place, between `# FACTORY:BEGIN shin_left` and `# FACTORY:END shin_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_shin_left(bp: PartSpec) -> Object:
    """Shin segment built upright along Z (the blueprint tilts it back): strut with a shin guard plate on its front (-Y) face and a piston down its back (+Y) face.

    Input:  bp["size"] = [0.2, 0.24, 0.62] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: knee end at +Z, ankle end at -Z)
      - strut = K.box(name, (0.14, 0.14, h), bevel=0.012, bevel_segments=1)
      - shin guard = K.box(name, (w, 0.05, h * 0.75), bevel=0.015, bevel_segments=1); K.move(it, y=-l / 2 + 0.025, z=0.04); UNION   (front at -l/2)
      - piston down the back: rod = K.cylinder(name, radius=0.02, depth=h * 0.7, segments=8, axis="Z"); K.move(rod, y=l / 2 - 0.03);
        sleeve = K.cylinder(name, radius=0.03, depth=h * 0.35, segments=8, axis="Z"); K.move(sleeve, y=l / 2 - 0.03, z=h * 0.15); UNION both
      - two brackets tie the piston to the strut: K.box(name, (0.05, 0.06, 0.04)) at (0, l / 2 - 0.05, +/- h * 0.3); UNION
    """
    raise NotImplementedError("shin_left")
```
Blueprint entry: {"id": "shin_left", "size": [0.2, 0.24, 0.62], "desc": "Shin segment built upright along Z (the blueprint tilts it back): strut with a shin guard plate on its front (-Y) face and a piston down its back (+Y) face.", "material": "armor_grey", "max_tris": 450, "rotation": [35, 0, 0]}
Neighbours:
- this part sits against knee_joint_left (size [0.28, 0.26, 0.26])
- ankle_joint_left (size [0.22, 0.2, 0.2]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.