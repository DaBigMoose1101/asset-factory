Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `gun_sight`. Implement `build_gun_sight` in build.py, in place, between `# FACTORY:BEGIN gun_sight` and `# FACTORY:END gun_sight`.
Current code (it already exists; improve it rather than starting over unless it is hopeless):
```python
def build_gun_sight(bp: PartSpec) -> Object:
    """Gunner's sight head on top of the receiver: armoured box with a chamfered top front (-Y) edge, a visor hood over the front, thin protective wings on both sides.

    Input:  bp["size"] = [0.14, 0.3, 0.18] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - head = K.profile(name, points=[(-l / 2, -h / 2), (-l / 2, h / 2 - 0.06), (-l / 2 + 0.08, h / 2 - 0.02), (l / 2, h / 2 - 0.02), (l / 2, -h / 2)], depth=w - 0.02, axis="X")   (points are (y, z))
      - K.bevel_edges(head, 0.008, segments=1)
      - hood = K.box(name, (w - 0.02, 0.12, 0.02)); K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)   (top at +h/2)
      - wings: for sx in (1, -1): wg = K.box(name, (0.01, l * 0.5, h * 0.6)); K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)
      - return K.join(name, [head, hood, wings...])
    """
    w, l, h = bp["size"]

    # Main head profile — side silhouette extruded along X
    head = K.profile(
        "gun_sight_head",
        points=[
            (-l / 2, -h / 2),
            (-l / 2, h / 2 - 0.06),
            (-l / 2 + 0.08, h / 2 - 0.02),
            (l / 2, h / 2 - 0.02),
            (l / 2, -h / 2),
        ],
        depth=w - 0.02,
        axis="X",
    )
    K.bevel_edges(head, 0.008, segments=1)

    # Visor hood at the front-top edge
    hood = K.box("gun_sight_hood", (w - 0.02, 0.12, 0.02))
    K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)

    # Thin protective wings on both sides
    wings: list[Object] = []
    for sx in (1, -1):
        wg = K.box(f"gun_sight_wing_{sx}", (0.01, l * 0.5, h * 0.6))
        K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)
        wings.append(wg)

    return K.join("gun_sight", [head, hood] + wings)
```
Blueprint entry: {"id": "gun_sight", "size": [0.14, 0.3, 0.18], "desc": "Gunner's sight head on top of the receiver: armoured box with a chamfered top front (-Y) edge, a visor hood over the front, thin protective wings on both sides.", "features": ["w, l, h = bp[\"size\"]", "head = K.profile(name, points=[(-l / 2, -h / 2), (-l / 2, h / 2 - 0.06), (-l / 2 + 0.08, h / 2 - 0.02), (l / 2, h / 2 - 0.02), (l / 2, -h / 2)], depth=w - 0.02, axis=\"X\")   (points are (y, z))", "K.bevel_edges(head, 0.008, segments=1)", "hood = K.box(name, (w - 0.02, 0.12, 0.02)); K.move(hood, y=-l / 2 + 0.1, z=h / 2 - 0.01)   (top at +h/2)", "wings: for sx in (1, -1): wg = K.box(name, (0.01, l * 0.5, h * 0.6)); K.move(wg, x=sx * (w / 2 - 0.005), y=-l / 4)", "return K.join(name, [head, hood, wings...])"], "material": "frame_dark", "max_tris": 300}
Neighbours:
- this part sits against receiver (size [0.5, 1.2, 0.54])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.