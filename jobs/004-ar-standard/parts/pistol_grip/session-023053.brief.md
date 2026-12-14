Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

Your part: `pistol_grip`. Implement `build_pistol_grip` in build.py, in place, between `# FACTORY:BEGIN pistol_grip` and `# FACTORY:END pistol_grip`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_pistol_grip(bp: PartSpec) -> Object:
    """Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat base cap.

    Input:  bp["size"] = [0.03, 0.05, 0.13] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]   (built upright: receiver end at +Z)
      - side outline (y, z), finger grooves on the front (-Y) edge, palm swell at the back:
        (-0.02, 0.065), (-0.025, 0.03), (-0.018, 0.015), (-0.025, 0.0), (-0.018, -0.015), (-0.025, -0.03), (-0.02, -0.057),
        (0.025, -0.057), (0.025, -0.03), (0.022, 0.03), (0.015, 0.065)
        -> grip = K.profile(name, points, depth=w - 0.004, axis="X"); K.bevel_edges(grip, 0.004, segments=1)
      - base cap = K.box(name, (w, l, 0.008), bevel=0.002, bevel_segments=1); K.move(it, z=-h / 2 + 0.004); UNION   (bottom at -h/2, full width)
    """
    raise NotImplementedError("pistol_grip")
```
Blueprint entry: {"id": "pistol_grip", "size": [0.03, 0.05, 0.13], "desc": "Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat base cap.", "material": "polymer_black", "max_tris": 400, "rotation": [15, 0, 0]}
Neighbours:
- this part sits against receiver_body (size [0.065, 0.62, 0.14])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.