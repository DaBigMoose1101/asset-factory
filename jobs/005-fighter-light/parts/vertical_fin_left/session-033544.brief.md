Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `vertical_fin_left`. Implement `build_vertical_fin_left` in build.py, in place, between `# FACTORY:BEGIN vertical_fin_left` and `# FACTORY:END vertical_fin_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_vertical_fin_left(bp: PartSpec) -> Object:
    """Swept tail fin built upright (the blueprint cants it outward): thin plate with a swept leading edge and a small tip light.

    Input:  bp["size"] = [0.2, 2, 1.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2   (built upright; the blueprint cants it)
      - side outline (y, z): (-hy, -hz), (hy, -hz), (hy, hz), (hy - 0.7, hz)   (swept leading edge)
        -> fin = K.profile(name, points, depth=w * 0.6, axis="X")
      - K.bevel_edges(fin, 0.02, segments=1)
      - root fairing = K.box(name, (w, l * 0.9, 0.12)); K.move(it, z=-hz + 0.06); UNION   (full width at the root)
      - tip light = K.box(name, (0.08, 0.15, 0.06)); K.move(it, y=hy - 0.2, z=hz - 0.03); UNION
    """
    raise NotImplementedError("vertical_fin_left")
```
Blueprint entry: {"id": "vertical_fin_left", "size": [0.2, 2.0, 1.6], "desc": "Swept tail fin built upright (the blueprint cants it outward): thin plate with a swept leading edge and a small tip light.", "material": "accent_red", "max_tris": 300, "rotation": [0, 15, 0]}
Neighbours:
- this part sits against engine_left (size [1.3, 3.7, 1.3])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.