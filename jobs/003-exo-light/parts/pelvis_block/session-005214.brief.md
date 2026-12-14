Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `pelvis_block`. Implement `build_pelvis_block` in build.py, in place, between `# FACTORY:BEGIN pelvis_block` and `# FACTORY:END pelvis_block`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_pelvis_block(bp: PartSpec) -> Object:
    """Central hip block: bevelled box narrower at the bottom, a bolted armour plate on its front (-Y) face, round axle bosses on both side faces.

    Input:  bp["size"] = [0.7, 0.4, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hz = w / 2 - 0.03, h / 2   (body half width; the bosses reach the full width)
      - front outline (x, z): (-0.75*hx, -hz), (0.75*hx, -hz), (hx, -hz + 0.1), (hx, hz), (-hx, hz), (-hx, -hz + 0.1)
        -> body = K.profile(name, points, depth=l - 0.04, axis="Y"); K.move(body, y=0.02)   (narrower at the bottom)
      - front plate = K.box(name, (w * 0.55, 0.04, h * 0.75), bevel=0.01, bevel_segments=1); K.move(it, y=-l / 2 + 0.03); UNION
      - plate bolts: for (x, z) in ((-0.13, -0.07), (0.13, -0.07), (-0.13, 0.07), (0.13, 0.07)):
        K.cylinder(name, radius=0.015, depth=0.02, segments=6, axis="Y") moved to (x, -l / 2 + 0.01, z); UNION   (front at -l/2)
      - axle bosses: for sx in (-1, 1): K.cylinder(name, radius=0.1, depth=0.05, segments=12, axis="X") moved to x = sx * (w / 2 - 0.025); UNION
      - K.bevel_edges(body, 0.01, segments=1) last, only if the tri budget allows
    """
    raise NotImplementedError("pelvis_block")
```
Blueprint entry: {"id": "pelvis_block", "size": [0.7, 0.4, 0.3], "desc": "Central hip block: bevelled box narrower at the bottom, a bolted armour plate on its front (-Y) face, round axle bosses on both side faces.", "material": "frame_dark", "max_tris": 400}
Neighbours:
- hip_joint_left (size [0.2, 0.3, 0.3]) attaches to this part and is built separately
- torso_frame (size [0.8, 0.45, 0.85]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.