Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `turret_bustle`. Implement `build_turret_bustle` in build.py, in place, between `# FACTORY:BEGIN turret_bustle` and `# FACTORY:END turret_bustle`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_turret_bustle(bp: PartSpec) -> Object:
    """Rear turret bustle (ammo rack): box with a chamfered rear-lower edge, sides leaning in, three blow-out panels recessed into the roof.

    Input:  bp["size"] = [2.6, 1.3, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (hy - 0.35, -hz), (hy, -hz + 0.25), (hy, hz), (-hy, hz)
        -> K.profile(name, points, depth=w, axis="X")   (rear-lower edge chamfered)
      - K.taper(ob, axis="Z", factor=0.92)
      - blow-out panels: for x in (-0.8, 0.0, 0.8): cut = K.box(name, (0.65, 0.8, 0.04)); K.move(cut, x=x, z=hz); K.boolean(ob, cut)   (0.02 m deep recesses)
      - K.bevel_edges(ob, 0.015, segments=1)
    """
    raise NotImplementedError("turret_bustle")
```
Blueprint entry: {"id": "turret_bustle", "size": [2.6, 1.3, 0.6], "desc": "Rear turret bustle (ammo rack): box with a chamfered rear-lower edge, sides leaning in, three blow-out panels recessed into the roof.", "material": "armor_sand", "max_tris": 450}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])
- sensor_mast (size [0.1, 0.1, 0.6]) attaches to this part and is built separately
- antenna (size [0.08, 0.08, 1.0]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.