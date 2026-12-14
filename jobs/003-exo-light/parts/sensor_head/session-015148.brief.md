Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `sensor_head`. Implement `build_sensor_head` in build.py, in place, between `# FACTORY:BEGIN sensor_head` and `# FACTORY:END sensor_head`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_sensor_head(bp: PartSpec) -> Object:
    """Sensor head on the cage roof: bevelled box with two round lens recesses on its front (-Y) face and a mounting foot.

    Input:  bp["size"] = [0.3, 0.2, 0.14] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.02, h - 0.04), bevel=0.015, bevel_segments=1); K.move(body, y=0.01, z=0.02)
      - lens recesses: for x in (-0.07, 0.07): cut = K.cylinder(name, radius=0.035, depth=0.04, segments=12, axis="Y"); K.move(cut, x=x, y=-l / 2 + 0.02, z=0.02); K.boolean(body, cut)
      - bezels: for x in (-0.07, 0.07): K.tube(name, radius_outer=0.045, radius_inner=0.035, depth=0.02, segments=12, axis="Y") moved to (x, -l / 2 + 0.01, 0.02); UNION   (front at -l/2)
      - foot = K.box(name, (0.1, 0.1, 0.04)); K.move(foot, z=-h / 2 + 0.02); UNION   (bottom at -h/2)
    """
    raise NotImplementedError("sensor_head")
```
Blueprint entry: {"id": "sensor_head", "size": [0.3, 0.2, 0.14], "desc": "Sensor head on the cage roof: bevelled box with two round lens recesses on its front (-Y) face and a mounting foot.", "material": "accent_orange", "max_tris": 300}
Neighbours:
- this part sits against cockpit_cage (size [0.95, 0.95, 1.2])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.