Job folder: 006-railgun. Asset: railgun (small_arms). Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

Your part: `scope`. Implement `build_scope` in build.py, in place, between `# FACTORY:BEGIN scope` and `# FACTORY:END scope`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_scope(bp: PartSpec) -> Object:
    """Magnified rifle scope along Y, objective toward -Y: main tube, wider objective bell at the front with a recessed lens, eyepiece bell at the rear with a recessed lens, turret block in the middle with an elevation knob on top and side knobs on both sides.

    Input:  bp["size"] = [0.07, 0.32, 0.065] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zc = h / 2 - 0.035 (tube axis, so the elevation knob reaches the top); r = 0.022
      - tube = K.cylinder(name, radius=r, depth=l - 0.02, segments=16, axis="Y"); K.move(tube, z=zc)
      - objective bell = K.cone(name, radius_bottom=0.03, radius_top=r, depth=0.09, segments=16, axis="Y"); K.move(it, y=-l / 2 + 0.045, z=zc); UNION   (front at -l/2)
      - eyepiece bell = K.cone(name, radius_bottom=r, radius_top=0.028, depth=0.07, segments=16, axis="Y"); K.move(it, y=l / 2 - 0.035, z=zc); UNION   (rear at +l/2)
      - lens recesses: K.cylinder(name, radius=0.024, depth=0.02, segments=16, axis="Y") at (0, -l / 2, zc) and radius 0.022 at (0, l / 2, zc); DIFFERENCE both
      - turret block = K.box(name, (0.04, 0.05, 0.04), bevel=0.004, bevel_segments=1); K.move(it, y=0.0, z=zc); UNION
      - elevation knob = K.cylinder(name, radius=0.012, depth=0.015, segments=12, axis="Z"); K.move(it, z=h / 2 - 0.0075); UNION   (top at +h/2)
      - side knobs: for sx in (-1, 1): K.cylinder(name, radius=0.012, depth=0.015, segments=12, axis="X") moved to (sx * (w / 2 - 0.0075), 0.0, zc); UNION   (reach x = +/- w/2)
    """
    raise NotImplementedError("scope")
```
Blueprint entry: {"id": "scope", "size": [0.07, 0.32, 0.065], "desc": "Magnified rifle scope along Y, objective toward -Y: main tube, wider objective bell at the front with a recessed lens, eyepiece bell at the rear with a recessed lens, turret block in the middle with an elevation knob on top and side knobs on both sides.", "material": "polymer_black", "max_tris": 900}
Neighbours:
- this part sits against scope_mount (size [0.04, 0.18, 0.04])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.