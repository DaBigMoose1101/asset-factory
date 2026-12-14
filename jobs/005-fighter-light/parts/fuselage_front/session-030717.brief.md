Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `fuselage_front`. Implement `build_fuselage_front` in build.py, in place, between `# FACTORY:BEGIN fuselage_front` and `# FACTORY:END fuselage_front`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_fuselage_front(bp: PartSpec) -> Object:
    """Chiselled nose section: the intersection of a side profile (nose point low, top rising to the cockpit, chin sloping down) and a plan profile (pointed nose widening to the full width), with panel grooves.

    Input:  bp["size"] = [1.8, 5.5, 1.5] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - side outline (y, z): (-hy, -0.25), (-hy + 2.2, hz), (hy, hz), (hy, -hz), (-hy + 2.5, -hz)
        -> side = K.profile(name, points, depth=w * 1.2, axis="X")   (nose point low, chin slope underneath)
      - plan outline (x, y): (0, -hy), (0.6 * hx, -hy + 2.0), (hx, -hy + 3.5), (hx, hy), (-hx, hy), (-hx, -hy + 3.5), (-0.6 * hx, -hy + 2.0)
        -> plan = K.profile(name, points, depth=h * 1.2, axis="Z")
      - K.boolean(side, plan, op="INTERSECT")   (chiselled faceted nose)
      - panel grooves (0.03 m wide, 0.01 m deep) around the body at y in (0.6, 2.2):
        top strip K.box(name, (w * 1.3, 0.03, 0.02)) at (0, y, hz); side strips K.box(name, (0.02, 0.03, h * 1.3)) at (+/- hx, y, 0); DIFFERENCE each
      - K.bevel_edges(side, 0.02, segments=1)
    """
    raise NotImplementedError("fuselage_front")
```
Blueprint entry: {"id": "fuselage_front", "size": [1.8, 5.5, 1.5], "desc": "Chiselled nose section: the intersection of a side profile (nose point low, top rising to the cockpit, chin sloping down) and a plan profile (pointed nose widening to the full width), with panel grooves.", "material": "hull_light", "max_tris": 900}
Neighbours:
- fuselage_mid (size [2.4, 5.0, 1.8]) attaches to this part and is built separately
- canopy (size [0.9, 2.2, 0.6]) attaches to this part and is built separately
- chin_turret (size [0.7, 0.7, 0.5]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.