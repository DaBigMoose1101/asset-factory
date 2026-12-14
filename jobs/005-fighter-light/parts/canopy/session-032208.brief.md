Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `canopy`. Implement `build_canopy` in build.py, in place, between `# FACTORY:BEGIN canopy` and `# FACTORY:END canopy`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_canopy(bp: PartSpec) -> Object:
    """Faceted canopy: intersection of a side profile (sloped windscreen, flat top, sloped rear) and a front arch profile.

    Input:  bp["size"] = [0.9, 2.2, 0.6] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hx, hy, hz = w / 2, l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy + 0.9, hz), (hy - 0.6, hz), (hy, -hz) -> side = K.profile(name, points, depth=w * 1.2, axis="X")
      - front arch (x, z): (-hx, -hz), (hx, -hz), (0.8 * hx, 0.0), (0.45 * hx, hz), (-0.45 * hx, hz), (-0.8 * hx, 0.0)
        -> arch = K.profile(name, points, depth=l * 1.2, axis="Y")
      - K.boolean(side, arch, op="INTERSECT")   (faceted glass canopy)
    """
    raise NotImplementedError("canopy")
```
Blueprint entry: {"id": "canopy", "size": [0.9, 2.2, 0.6], "desc": "Faceted canopy: intersection of a side profile (sloped windscreen, flat top, sloped rear) and a front arch profile.", "material": "canopy_glass", "max_tris": 400}
Neighbours:
- this part sits against fuselage_front (size [1.8, 5.5, 1.5])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.