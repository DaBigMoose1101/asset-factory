Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `front_blade_left`. Implement `build_front_blade_left` in build.py, in place, between `# FACTORY:BEGIN front_blade_left` and `# FACTORY:END front_blade_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_front_blade_left(bp: PartSpec) -> Object:
    """Long forward ram blade under the nose, a flat plate seen from the side with a curved outline: sharp point at the front (-Y), a swept curving top edge with a step, a thicker mounting block at the rear (+Y) end with three bolts on each side.

    Input:  bp["size"] = [0.1, 1.7, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hl, hh = l / 2, h / 2
      - pts = K.outline_smooth([(-hl, -hh + 0.1, True), (-hl + 0.6, hh - 0.15), (-0.1, hh - 0.15), (0.05, hh), (hl, hh, True), (hl, -hh, True), (-0.2, -hh)], subdivisions=4)   ((y, z) points; True keeps the tip and rear corners sharp)
      - plate = K.profile(name, pts, w * 0.5, axis="X")
      - mount = K.box(name, (w - 0.02, 0.4, 0.3), bevel=0.01); K.move(mount, y=hl - 0.2, z=hh - 0.15)
      - bolts: for sx in (1, -1), for y in (hl - 0.32, hl - 0.2, hl - 0.08): b = K.cylinder(name, radius=0.02, depth=0.03, segments=8, axis="X"); K.move(b, x=sx * (w / 2 - 0.015), y=y, z=hh - 0.15)
      - return K.join(name, [plate, mount, bolts...])
    """
    raise NotImplementedError("front_blade_left")
```
Blueprint entry: {"id": "front_blade_left", "size": [0.1, 1.7, 0.55], "desc": "Long forward ram blade under the nose, a flat plate seen from the side with a curved outline: sharp point at the front (-Y), a swept curving top edge with a step, a thicker mounting block at the rear (+Y) end with three bolts on each side.", "features": ["w, l, h = bp[\"size\"]; hl, hh = l / 2, h / 2", "pts = K.outline_smooth([(-hl, -hh + 0.1, True), (-hl + 0.6, hh - 0.15), (-0.1, hh - 0.15), (0.05, hh), (hl, hh, True), (hl, -hh, True), (-0.2, -hh)], subdivisions=4)   ((y, z) points; True keeps the tip and rear corners sharp)", "plate = K.profile(name, pts, w * 0.5, axis=\"X\")", "mount = K.box(name, (w - 0.02, 0.4, 0.3), bevel=0.01); K.move(mount, y=hl - 0.2, z=hh - 0.15)", "bolts: for sx in (1, -1), for y in (hl - 0.32, hl - 0.2, hl - 0.08): b = K.cylinder(name, radius=0.02, depth=0.03, segments=8, axis=\"X\"); K.move(b, x=sx * (w / 2 - 0.015), y=y, z=hh - 0.15)", "return K.join(name, [plate, mount, bolts...])"], "material": "frame_dark", "max_tris": 500, "rotation": [0, 0, 6]}
Neighbours:
- this part sits against chassis_frame (size [1.0, 1.8, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.