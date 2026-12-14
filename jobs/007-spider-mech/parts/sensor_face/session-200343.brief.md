Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `sensor_face`. Implement `build_sensor_face` in build.py, in place, between `# FACTORY:BEGIN sensor_face` and `# FACTORY:END sensor_face`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_sensor_face(bp: PartSpec) -> Object:
    """Dark sensor face under the shell's nose: a block whose front (-Y) face leans back toward the top, three horizontal grille slats on the front, and a round sensor socket ring on the left of the front face.

    Input:  bp["size"] = [0.7, 0.3, 0.4] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.profile(name, points=[(-l / 2 + 0.04, -h / 2), (-l / 2 + 0.1, h / 2), (l / 2, h / 2), (l / 2, -h / 2)], depth=w, axis="X")   (points are (y, z))
      - K.bevel_edges(block, 0.015, segments=2)
      - front face y at height z: yf(z) = -l / 2 + 0.04 + 0.06 * (z + h / 2) / h
      - slats: for z in (-0.13, -0.08, -0.03): s = K.box(name, (0.3, 0.04, 0.025)); K.move(s, x=-0.1, y=yf(z) - 0.01, z=z)
      - socket = K.tube(name, radius_outer=0.07, radius_inner=0.05, depth=0.06, segments=16, axis="Y"); K.move(socket, x=0.16, y=-l / 2 + 0.03, z=0.02)   (front at -l/2)
      - return K.join(name, [block, slats..., socket])
    """
    raise NotImplementedError("sensor_face")
```
Blueprint entry: {"id": "sensor_face", "size": [0.7, 0.3, 0.4], "desc": "Dark sensor face under the shell's nose: a block whose front (-Y) face leans back toward the top, three horizontal grille slats on the front, and a round sensor socket ring on the left of the front face.", "features": ["w, l, h = bp[\"size\"]", "block = K.profile(name, points=[(-l / 2 + 0.04, -h / 2), (-l / 2 + 0.1, h / 2), (l / 2, h / 2), (l / 2, -h / 2)], depth=w, axis=\"X\")   (points are (y, z))", "K.bevel_edges(block, 0.015, segments=2)", "front face y at height z: yf(z) = -l / 2 + 0.04 + 0.06 * (z + h / 2) / h", "slats: for z in (-0.13, -0.08, -0.03): s = K.box(name, (0.3, 0.04, 0.025)); K.move(s, x=-0.1, y=yf(z) - 0.01, z=z)", "socket = K.tube(name, radius_outer=0.07, radius_inner=0.05, depth=0.06, segments=16, axis=\"Y\"); K.move(socket, x=0.16, y=-l / 2 + 0.03, z=0.02)   (front at -l/2)", "return K.join(name, [block, slats..., socket])"], "material": "frame_dark", "max_tris": 500}
Neighbours:
- this part sits against chassis_frame (size [1.0, 1.8, 0.4])
- sensor_eye (size [0.1, 0.06, 0.1]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.