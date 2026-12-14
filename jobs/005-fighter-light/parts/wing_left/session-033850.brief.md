Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `wing_left`. Implement `build_wing_left` in build.py, in place, between `# FACTORY:BEGIN wing_left` and `# FACTORY:END wing_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_wing_left(bp: PartSpec) -> Object:
    """Forward-swept wing: plan outline with the tip chord ahead of the root chord, thickness tapering from root to tip, a control-surface groove along the trailing edge.

    Input:  bp["size"] = [4.2, 3.6, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2   (the fuselage is on the -X side, root at -X)
      - plan outline (x, y): (-hx, -1.2), (hx, -hy), (hx, -0.6), (-hx, hy)   (root chord -1.2..1.8 m, tip chord -1.8..-0.6 m: forward swept)
        -> plan = K.profile(name, points, depth=h * 1.2, axis="Z")
      - thickness wedge, front view (x, z): (-hx * 1.1, -hz), (hx * 1.1, -0.05), (hx * 1.1, 0.05), (-hx * 1.1, hz)
        -> wedge = K.profile(name, points, depth=l * 1.2, axis="Y"); K.boolean(plan, wedge, op="INTERSECT")   (0.25 m at the root, 0.1 m at the tip)
      - control-surface groove: g = K.box(name, (w * 1.2, 0.03, h * 1.2)); K.rotate(g, z_deg=-29.7); K.move(g, x=0.0, y=0.3 - 0.5); K.boolean(plan, g)
        (parallel to the trailing edge, 0.5 m ahead of it)
    """
    raise NotImplementedError("wing_left")
```
Blueprint entry: {"id": "wing_left", "size": [4.2, 3.6, 0.25], "desc": "Forward-swept wing: plan outline with the tip chord ahead of the root chord, thickness tapering from root to tip, a control-surface groove along the trailing edge.", "material": "hull_light", "max_tris": 500}
Neighbours:
- this part sits against fuselage_mid (size [2.4, 5.0, 1.8])
- wingtip_cannon_left (size [0.25, 1.6, 0.25]) attaches to this part and is built separately
- missile_pylon_left (size [0.3, 2.2, 0.55]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.