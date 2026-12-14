Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `turret`. Implement `build_turret` in build.py, in place, between `# FACTORY:BEGIN turret` and `# FACTORY:END turret`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_turret(bp: PartSpec) -> Object:
    """Small flat faceted turret, wider at the base than the roof, pointed wedge front, narrower rear bustle.

    Input:  bp["size"] = [1.7, 2.2, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy = w / 2, l / 2
      - plan outline (x, y), front is -Y:
        (-0.5*hx, -hy), (0.5*hx, -hy), (hx, -hy + 0.6), (hx, hy - 0.4), (0.8*hx, hy - 0.4), (0.8*hx, hy),
        (-0.8*hx, hy), (-0.8*hx, hy - 0.4), (-hx, hy - 0.4), (-hx, -hy + 0.6)
        -> K.profile(name, points, depth=h, axis="Z")
      - K.taper(ob, axis="Z", factor=0.75)   (roof 0.75 of the base: faceted sloped sides; the base keeps the full size)
      - K.bevel_edges(ob, 0.015, segments=1)
      - do not call K.fit
    """
    raise NotImplementedError("turret")
```
Blueprint entry: {"id": "turret", "size": [1.7, 2.2, 0.5], "desc": "Small flat faceted turret, wider at the base than the roof, pointed wedge front, narrower rear bustle.", "material": "armor_olive", "max_tris": 500}
Neighbours:
- this part sits against hull_upper (size [2.8, 5.8, 0.4])
- commander_cupola (size [0.6, 0.6, 0.22]) attaches to this part and is built separately
- gunner_sight (size [0.25, 0.3, 0.2]) attaches to this part and is built separately
- smoke_launcher_left (size [0.24, 0.3, 0.25]) attaches to this part and is built separately
- stowage_bin (size [1.2, 0.45, 0.3]) attaches to this part and is built separately
- antenna (size [0.08, 0.08, 1.2]) attaches to this part and is built separately
- gun_mantlet (size [0.5, 0.3, 0.35]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.