Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `torso_frame`. Implement `build_torso_frame` in build.py, in place, between `# FACTORY:BEGIN torso_frame` and `# FACTORY:END torso_frame`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_torso_frame(bp: PartSpec) -> Object:
    """Spine frame behind the pilot: back plate, two vertical side rails, a shoulder yoke across the top.

    Input:  bp["size"] = [0.8, 0.45, 0.85] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - back plate = K.box(name, (w * 0.8, 0.08, h * 0.9), bevel=0.01, bevel_segments=1); K.move(it, z=-h * 0.05)
      - side rails: for sx in (-1, 1): rail = K.box(name, (0.08, l, h), bevel=0.01, bevel_segments=1); K.move(rail, x=sx * (w / 2 - 0.04))
        lightening holes: for z in (-0.25, 0.0, 0.22): K.cylinder(name, radius=0.06, depth=0.12, segments=10, axis="X") at (sx * (w / 2 - 0.04), 0, z); DIFFERENCE from the rail
        UNION each rail into the back plate
      - shoulder yoke = K.box(name, (w, 0.2, 0.12), bevel=0.02, bevel_segments=1); K.move(it, z=h / 2 - 0.06); UNION
    """
    raise NotImplementedError("torso_frame")
```
Blueprint entry: {"id": "torso_frame", "size": [0.8, 0.45, 0.85], "desc": "Spine frame behind the pilot: back plate, two vertical side rails, a shoulder yoke across the top.", "material": "frame_dark", "max_tris": 600}
Neighbours:
- this part sits against pelvis_block (size [0.7, 0.4, 0.3])
- power_pack (size [0.75, 0.4, 0.7]) attaches to this part and is built separately
- cockpit_cage (size [0.95, 0.95, 1.2]) attaches to this part and is built separately
- seat (size [0.5, 0.5, 0.8]) attaches to this part and is built separately
- shoulder_left (size [0.32, 0.42, 0.3]) attaches to this part and is built separately
- launcher_mount (size [0.2, 0.25, 0.12]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.