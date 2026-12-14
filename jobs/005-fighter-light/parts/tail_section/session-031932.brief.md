Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `tail_section`. Implement `build_tail_section` in build.py, in place, between `# FACTORY:BEGIN tail_section` and `# FACTORY:END tail_section`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_tail_section(bp: PartSpec) -> Object:
    """Tail section between the engines: tapers in height and width toward the rear (+Y), with a slot vent in its rear face.

    Input:  bp["size"] = [1.2, 3, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; hy, hz = l / 2, h / 2
      - side outline (y, z): (-hy, -hz), (-hy, hz), (hy, hz - 0.3), (hy, -hz + 0.2)
        -> body = K.profile(name, points, depth=w, axis="X")
      - K.taper(body, axis="Y", factor=0.7)   (narrower at the rear)
      - rear vent: cut = K.box(name, (0.35, 0.1, 0.12)); K.move(cut, y=hy, z=0.0); K.boolean(body, cut)
      - K.bevel_edges(body, 0.02, segments=1)
    """
    raise NotImplementedError("tail_section")
```
Blueprint entry: {"id": "tail_section", "size": [1.2, 3.0, 1.0], "desc": "Tail section between the engines: tapers in height and width toward the rear (+Y), with a slot vent in its rear face.", "material": "hull_grey", "max_tris": 500}
Neighbours:
- this part sits against fuselage_mid (size [2.4, 5.0, 1.8])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.