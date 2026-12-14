Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `foot_left`. Implement `build_foot_left` in build.py, in place, between `# FACTORY:BEGIN foot_left` and `# FACTORY:END foot_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_foot_left(bp: PartSpec) -> Object:
    """Three-toed foot: central pad, three wedge toes splayed forward (-Y), a rear heel spur toward +Y.

    Input:  bp["size"] = [0.34, 0.6, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pad = K.box(name, (0.2, 0.25, h * 0.8), bevel=0.015, bevel_segments=1); K.move(pad, z=-h * 0.1)
      - toe outline (x, y): (-0.045, 0.0), (0.045, 0.0), (0.02, -0.28), (-0.02, -0.28) -> K.profile(name, points, depth=h * 0.7, axis="Z")
        three toes: for a in (-35, 0, 35): copy, K.rotate(toe, z_deg=a), K.move(toe, y=-0.05, z=-h * 0.15); UNION   (splayed forward)
      - heel spur outline (x, y): (-0.04, 0.0), (0.04, 0.0), (0.0, 0.15) -> K.profile(name, points, depth=h * 0.6, axis="Z"); K.move(it, y=0.125, z=-h * 0.2); UNION
      - ankle boss = K.box(name, (0.12, 0.12, h * 0.25)); K.move(it, z=h / 2 - h * 0.125); UNION   (top at +h/2)
      - check K.dims: tune the outer toe angle (30-40 deg) so the width matches w
    """
    raise NotImplementedError("foot_left")
```
Blueprint entry: {"id": "foot_left", "size": [0.34, 0.6, 0.12], "desc": "Three-toed foot: central pad, three wedge toes splayed forward (-Y), a rear heel spur toward +Y.", "material": "frame_dark", "max_tris": 400}
Neighbours:
- this part sits against metatarsal_left (size [0.16, 0.18, 0.42])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.