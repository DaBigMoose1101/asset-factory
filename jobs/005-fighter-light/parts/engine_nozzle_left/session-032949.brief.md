Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `engine_nozzle_left`. Implement `build_engine_nozzle_left` in build.py, in place, between `# FACTORY:BEGIN engine_nozzle_left` and `# FACTORY:END engine_nozzle_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_engine_nozzle_left(bp: PartSpec) -> Object:
    """Flared exhaust nozzle along Y: hollow cone widening toward the rear (+Y), eight ribs around the outside, an exhaust plate inside.

    Input:  bp["size"] = [1.1, 0.7, 1.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - shell = K.cone(name, radius_bottom=0.45, radius_top=w / 2 - 0.03, depth=l, segments=20, axis="Y")   (widens toward +Y)
      - hollow: cut = K.cone(name, radius_bottom=0.37, radius_top=w / 2 - 0.1, depth=l * 1.02, segments=20, axis="Y"); K.boolean(shell, cut)
      - ribs: r = K.box(name, (0.06, l * 0.9, 0.06)); ribs = K.ring_array(r, 8, w / 2 - 0.06, axis="Y"); UNION   (X is radial for axis "Y"; ribs reach radius w/2)
      - exhaust plate = K.cylinder(name, radius=0.4, depth=0.06, segments=16, axis="Y"); K.move(it, y=-l / 2 + 0.12); UNION
    """
    raise NotImplementedError("engine_nozzle_left")
```
Blueprint entry: {"id": "engine_nozzle_left", "size": [1.1, 0.7, 1.1], "desc": "Flared exhaust nozzle along Y: hollow cone widening toward the rear (+Y), eight ribs around the outside, an exhaust plate inside.", "material": "engine_dark", "max_tris": 600}
Neighbours:
- this part sits against engine_left (size [1.3, 3.7, 1.3])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.