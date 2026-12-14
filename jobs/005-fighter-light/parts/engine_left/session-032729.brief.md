Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `engine_left`. Implement `build_engine_left` in build.py, in place, between `# FACTORY:BEGIN engine_left` and `# FACTORY:END engine_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_engine_left(bp: PartSpec) -> Object:
    """Engine nacelle along Y: round body with a recessed intake and intake spike at the front (-Y), two raised bands, and a mounting pylon on its inner (-X) side.

    Input:  bp["size"] = [1.3, 3.7, 1.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy = l / 2   (the fuselage is on the -X side)
      - body = K.cylinder(name, radius=0.6, depth=l, segments=20, axis="Y"); K.move(body, x=0.05)
      - intake recess: cut = K.cylinder(name, radius=0.45, depth=0.6, segments=20, axis="Y"); K.move(cut, x=0.05, y=-hy); K.boolean(body, cut)
      - intake spike: s = K.cone(name, radius_bottom=0.28, radius_top=0.0, depth=0.5, segments=16, axis="Y"); K.rotate(s, z_deg=180) (tip toward -Y);
        K.move(s, x=0.05, y=-hy + 0.3); UNION
      - raised bands: for y in (-hy + 0.08, 0.6): K.cylinder(name, radius=0.6 + 0.03, depth=0.08, segments=20, axis="Y") moved to (0.05, y, 0); UNION
      - pylon on the inner side: p = K.box(name, (0.3, l * 0.7, 0.3), bevel=0.02, bevel_segments=1); K.move(p, x=-w / 2 + 0.15, z=0.2); UNION
      - check K.dims: x must span w (pylon at -w/2, bands at +0.68)
    """
    raise NotImplementedError("engine_left")
```
Blueprint entry: {"id": "engine_left", "size": [1.3, 3.7, 1.3], "desc": "Engine nacelle along Y: round body with a recessed intake and intake spike at the front (-Y), two raised bands, and a mounting pylon on its inner (-X) side.", "material": "hull_grey", "max_tris": 1200}
Neighbours:
- this part sits against fuselage_mid (size [2.4, 5.0, 1.8])
- engine_nozzle_left (size [1.1, 0.7, 1.1]) attaches to this part and is built separately
- vertical_fin_left (size [0.2, 2.0, 1.6]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.