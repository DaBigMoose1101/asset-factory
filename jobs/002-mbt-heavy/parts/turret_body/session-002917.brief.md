Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `turret_body`. Implement `build_turret_body` in build.py, in place, between `# FACTORY:BEGIN turret_body` and `# FACTORY:END turret_body`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_turret_body(bp: PartSpec) -> Object:
    """Main turret block: wide flat plan with chamfered front corners, sides leaning in, front face sloped back.

    Input:  bp["size"] = [3, 3, 0.7] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 700 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - plan outline (x, y): (-hx + 0.4, -hy), (hx - 0.4, -hy), (hx, -hy + 0.4), (hx, hy), (-hx, hy), (-hx, -hy + 0.4)
        -> K.profile(name, points, depth=h, axis="Z")   (front corners chamfered 0.4 m)
      - K.taper(ob, axis="Z", factor=0.85)   (sides lean in; the base keeps the full size)
      - front face slope: cutter K.box(name, (w * 1.2, 0.42, 0.42)); K.rotate(cutter, x_deg=45); K.move(cutter, y=-hy, z=hz); K.boolean(ob, cutter)
        (removes about 0.3 m from the top front edge)
      - K.bevel_edges(ob, 0.02, segments=1)
    """
    raise NotImplementedError("turret_body")
```
Blueprint entry: {"id": "turret_body", "size": [3.0, 3.0, 0.7], "desc": "Main turret block: wide flat plan with chamfered front corners, sides leaning in, front face sloped back.", "material": "armor_sand", "max_tris": 700}
Neighbours:
- this part sits against hull_upper (size [3.7, 7.6, 0.45])
- turret_cheek_left (size [0.7, 1.2, 0.6]) attaches to this part and is built separately
- turret_bustle (size [2.6, 1.3, 0.6]) attaches to this part and is built separately
- commander_cupola (size [0.8, 0.8, 0.3]) attaches to this part and is built separately
- commander_sight (size [0.35, 0.35, 0.5]) attaches to this part and is built separately
- gunner_sight (size [0.6, 0.6, 0.35]) attaches to this part and is built separately
- loader_hatch (size [0.7, 0.7, 0.1]) attaches to this part and is built separately
- smoke_launcher_left (size [0.35, 0.4, 0.3]) attaches to this part and is built separately
- stowage_box_left (size [0.35, 1.4, 0.45]) attaches to this part and is built separately
- gun_mantlet (size [0.8, 0.5, 0.6]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.