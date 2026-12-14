Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `sensor_eye`. Implement `build_sensor_eye` in build.py, in place, between `# FACTORY:BEGIN sensor_eye` and `# FACTORY:END sensor_eye`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_sensor_eye(bp: PartSpec) -> Object:
    """Red optical lens sitting in the sensor socket: short cylinder along Y with a flattened dome on its front (-Y).

    Input:  bp["size"] = [0.1, 0.06, 0.1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = w / 2
      - barrel = K.cylinder(name, radius=r, depth=l * 0.6, segments=16, axis="Y"); K.move(barrel, y=l * 0.2)   (back at +l/2)
      - dome = K.sphere(name, radius=r * 0.8, segments=16, rings=8); K.scale(dome, y=0.5); K.move(dome, y=-l / 2 + r * 0.4)   (front at -l/2)
      - return K.join(name, [barrel, dome])
    """
    raise NotImplementedError("sensor_eye")
```
Blueprint entry: {"id": "sensor_eye", "size": [0.1, 0.06, 0.1], "desc": "Red optical lens sitting in the sensor socket: short cylinder along Y with a flattened dome on its front (-Y).", "features": ["w, l, h = bp[\"size\"]; r = w / 2", "barrel = K.cylinder(name, radius=r, depth=l * 0.6, segments=16, axis=\"Y\"); K.move(barrel, y=l * 0.2)   (back at +l/2)", "dome = K.sphere(name, radius=r * 0.8, segments=16, rings=8); K.scale(dome, y=0.5); K.move(dome, y=-l / 2 + r * 0.4)   (front at -l/2)", "return K.join(name, [barrel, dome])"], "material": "sensor_red", "max_tris": 300}
Neighbours:
- this part sits against sensor_face (size [0.7, 0.3, 0.4])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.