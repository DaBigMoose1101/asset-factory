Job folder: 001-lt-scout. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette

Your part: `track_left`. Implement `build_track_left` in build.py, in place, between `# FACTORY:BEGIN track_left` and `# FACTORY:END track_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_track_left(bp: PartSpec) -> Object:
    """One track run seen from the side: stadium-shaped belt with five road wheels on the outer (+X) face.

    Input:  bp["size"] = [0.6, 5.8, 0.95] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = h / 2; c = l / 2 - r   (centres of the two end arcs at y = -c and y = +c)
      - stadium outline (y, z): 12 segments per end; front arc points (-c - r*sin(t), r*cos(t)) for t in 0..pi,
        rear arc (c + r*sin(t), -r*cos(t)) for t in 0..pi   (13 points each, no duplicates)
      - belt = K.profile(name, points, depth=w - 0.05, axis="X"); K.move(belt, x=-0.025)   (outer face at x = w/2 - 0.05)
      - wheel = K.cylinder(name, radius=0.3, depth=0.1, segments=16, axis="X"), moved to (w/2 - 0.05, -2*s, -0.1)
        with s = 2 * c / 4; K.array(wheel, 5, (0, s, 0))   (five wheels from y = -c to y = +c, protruding 0.05 m)
      - K.boolean(belt, wheel, op="UNION")
    """
    raise NotImplementedError("track_left")
```
Blueprint entry: {"id": "track_left", "size": [0.6, 5.8, 0.95], "desc": "One track run seen from the side: stadium-shaped belt (drive sprocket front, idler rear) with five road wheels showing on the outer face.", "features": ["stadium side profile: straight top and bottom runs, semicircular ends of radius 0.475 m", "five road wheel discs on the outer (+X) face, radius 0.3 m, protruding 0.05 m, evenly spaced along Y", "track guards are not part of this"], "material": "track_steel", "max_tris": 1500}
Neighbours:
- this part sits against hull_lower (size [2.0, 5.6, 0.75])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.