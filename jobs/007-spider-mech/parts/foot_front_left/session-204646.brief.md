Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `foot_front_left`. Implement `build_foot_front_left` in build.py, in place, between `# FACTORY:BEGIN foot_front_left` and `# FACTORY:END foot_front_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_foot_front_left(bp: PartSpec) -> Object:
    """Foot of the front (-Y) leg: a turned, domed ground pad (round in plan, rounded rim, low dome on top), an ankle hinge drum along X held by two cheek plates, a curved hooked claw at the front (-Y, which points outward once placed) and two small spurs at the back.

    Input:  bp["size"] = [0.38, 0.46, 0.38] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 850 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hh = h / 2; r = w / 2
      - pad = K.revolve(name, [(0, -hh), (r - 0.02, -hh), (r, -hh + 0.03), (r, -hh + 0.07), (r - 0.05, -hh + 0.12), (0.08, -hh + 0.15), (0, -hh + 0.15)], segments=24, axis="Z")   ((radius, z) profile; bottom on -h/2 = ground)
      - ankle = K.cylinder(name, radius=0.09, depth=0.3, segments=16, axis="X"); K.move(ankle, z=hh - 0.09)   (top at +h/2)
      - cheeks: for sx in (1, -1): c = K.box(name, (0.04, 0.2, 0.24), bevel=0.008); K.move(c, x=sx * (r - 0.02), z=hh - 0.17)
      - claw = K.profile(name, K.outline_smooth([(-l / 2, -hh, True), (-l / 2 + 0.06, -hh + 0.18), (-0.08, -hh + 0.2, True), (-0.08, -hh + 0.06, True)], 4), 0.08, axis="X")   ((y, z) points: hooked tip on the ground at -l/2)
      - spurs: for sx in (1, -1): s = K.box(name, (0.05, 0.1, 0.06), bevel=0.01); K.move(s, x=sx * 0.1, y=l / 2 - 0.05, z=-hh + 0.05)   (back at +l/2)
      - return K.join(name, [pad, ankle, cheeks..., claw, spurs...])
    """
    raise NotImplementedError("foot_front_left")
```
Blueprint entry: {"id": "foot_front_left", "size": [0.38, 0.46, 0.38], "desc": "Foot of the front (-Y) leg: a turned, domed ground pad (round in plan, rounded rim, low dome on top), an ankle hinge drum along X held by two cheek plates, a curved hooked claw at the front (-Y, which points outward once placed) and two small spurs at the back.", "features": ["w, l, h = bp[\"size\"]; hh = h / 2; r = w / 2", "pad = K.revolve(name, [(0, -hh), (r - 0.02, -hh), (r, -hh + 0.03), (r, -hh + 0.07), (r - 0.05, -hh + 0.12), (0.08, -hh + 0.15), (0, -hh + 0.15)], segments=24, axis=\"Z\")   ((radius, z) profile; bottom on -h/2 = ground)", "ankle = K.cylinder(name, radius=0.09, depth=0.3, segments=16, axis=\"X\"); K.move(ankle, z=hh - 0.09)   (top at +h/2)", "cheeks: for sx in (1, -1): c = K.box(name, (0.04, 0.2, 0.24), bevel=0.008); K.move(c, x=sx * (r - 0.02), z=hh - 0.17)", "claw = K.profile(name, K.outline_smooth([(-l / 2, -hh, True), (-l / 2 + 0.06, -hh + 0.18), (-0.08, -hh + 0.2, True), (-0.08, -hh + 0.06, True)], 4), 0.08, axis=\"X\")   ((y, z) points: hooked tip on the ground at -l/2)", "spurs: for sx in (1, -1): s = K.box(name, (0.05, 0.1, 0.06), bevel=0.01); K.move(s, x=sx * 0.1, y=l / 2 - 0.05, z=-hh + 0.05)   (back at +l/2)", "return K.join(name, [pad, ankle, cheeks..., claw, spurs...])"], "material": "frame_dark", "max_tris": 850, "rotation": [0, 0, 50.0]}
Neighbours:
- this part sits against lower_leg_front_left (size [0.2, 0.24, 2.2])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.