Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `pilot`. Implement `build_pilot` in build.py, in place, between `# FACTORY:BEGIN pilot` and `# FACTORY:END pilot`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_pilot(bp: PartSpec) -> Object:
    """Seated pilot figure made of simple primitives: helmeted head, torso, arms reaching forward, thighs forward, shins down to the footrest.

    Input:  bp["size"] = [0.5, 0.65, 1.15] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zs = -h / 2 + 0.3 (seat surface); build every piece, then K.join(name, pieces) (no booleans needed)
      - pelvis = K.box(name, (0.34, 0.26, 0.16), bevel=0.03, bevel_segments=1) at (0, 0.19, zs + 0.08)
      - torso = K.box(name, (0.38, 0.22, 0.48), bevel=0.04, bevel_segments=1) at (0, 0.2, zs + 0.16 + 0.24)
      - neck = K.cylinder(name, radius=0.05, depth=0.06, segments=8, axis="Z") at (0, 0.2, zs + 0.67)
      - helmet = K.sphere(name, radius=0.12, segments=12, rings=8) at (0, 0.19, h / 2 - 0.12)   (top at +h/2)
      - visor = K.box(name, (0.16, 0.04, 0.06)) at (0, 0.08, h / 2 - 0.12)
      - upper arms: for sx in (-1, 1): K.cylinder(name, radius=0.045, depth=0.28, segments=8, axis="Z"); K.rotate(it, x_deg=-32) at (sx * 0.23, 0.125, zs + 0.5)
      - forearms: for sx in (-1, 1): K.cylinder(name, radius=0.04, depth=0.3, segments=8, axis="Y") at (sx * 0.24, -0.08, zs + 0.37)
      - hands: for sx in (-1, 1): K.box(name, (0.08, 0.1, 0.08)) at (sx * 0.24, -0.26, zs + 0.37)
      - thighs: for sx in (-1, 1): K.cylinder(name, radius=0.07, depth=0.42, segments=8, axis="Y") at (sx * 0.1, 0.0, zs + 0.07)
      - shins: for sx in (-1, 1): K.cylinder(name, radius=0.055, depth=0.24, segments=8, axis="Z") at (sx * 0.1, -0.2, -h / 2 + 0.2)
      - boots: for sx in (-1, 1): K.box(name, (0.1, 0.2, 0.08), bevel=0.02, bevel_segments=1) at (sx * 0.1, -0.225, -h / 2 + 0.04)   (soles at -h/2)
      - check K.dims against bp["size"]; nudge arm/hand/boot positions so the figure fills the bbox within 5 %
    """
    raise NotImplementedError("pilot")
```
Blueprint entry: {"id": "pilot", "size": [0.5, 0.65, 1.15], "desc": "Seated pilot figure made of simple primitives: helmeted head, torso, arms reaching forward, thighs forward, shins down to the footrest.", "material": "pilot_suit", "max_tris": 900}
Neighbours:
- this part sits against seat (size [0.5, 0.5, 0.8])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.