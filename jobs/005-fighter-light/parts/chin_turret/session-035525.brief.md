Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `chin_turret`. Implement `build_chin_turret` in build.py, in place, between `# FACTORY:BEGIN chin_turret` and `# FACTORY:END chin_turret`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_chin_turret(bp: PartSpec) -> Object:
    """Ball chin turret: sphere cut flat on top with a mounting ring, a gun embrasure slot on its front (-Y).

    Input:  bp["size"] = [0.7, 0.7, 0.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = w / 2
      - ball = K.sphere(name, radius=r, segments=16, rings=8); K.move(ball, z=0.1)   (spans -0.25..0.45)
      - flat top: cut = K.box(name, (w * 1.5, l * 1.5, 0.4)); K.move(cut, z=h / 2 + 0.2); K.boolean(ball, cut)   (top at +h/2)
      - mounting ring = K.cylinder(name, radius=r - 0.05, depth=0.06, segments=16, axis="Z"); K.move(it, z=h / 2 - 0.03); UNION
      - embrasure: cut = K.box(name, (0.3, 0.2, 0.1)); K.move(cut, y=-r, z=-0.05); K.boolean(ball, cut)
    """
    raise NotImplementedError("chin_turret")
```
Blueprint entry: {"id": "chin_turret", "size": [0.7, 0.7, 0.5], "desc": "Ball chin turret: sphere cut flat on top with a mounting ring, a gun embrasure slot on its front (-Y).", "material": "hull_grey", "max_tris": 500}
Neighbours:
- this part sits against fuselage_front (size [1.8, 5.5, 1.5])
- chin_guns (size [0.4, 1.2, 0.2]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.