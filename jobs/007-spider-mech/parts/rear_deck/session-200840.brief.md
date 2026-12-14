Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `rear_deck`. Implement `build_rear_deck` in build.py, in place, between `# FACTORY:BEGIN rear_deck` and `# FACTORY:END rear_deck`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_rear_deck(bp: PartSpec) -> Object:
    """Power-pack housing at the back of the body: bevelled box, a row of seven vertical cooling fins on its back (+Y) face, two short exhaust pipes on top.

    Input:  bp["size"] = [0.8, 0.35, 0.45] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w, l - 0.04, h - 0.1), bevel=0.02); K.move(body, y=-0.02, z=-0.05)   (bottom at -h/2)
      - fins = K.box(name, (0.02, 0.04, h - 0.25)); K.array(fins, 7, (0.07, 0, 0)); K.move(fins, x=-0.21, y=l / 2 - 0.02, z=-0.05)   (back at +l/2)
      - exhausts: for x in (-0.2, 0.2): p = K.cylinder(name, radius=0.04, depth=0.12, segments=12, axis="Z"); K.move(p, x=x, y=0.05, z=h / 2 - 0.06)   (top at +h/2)
      - return K.join(name, [body, fins, pipes...])
    """
    raise NotImplementedError("rear_deck")
```
Blueprint entry: {"id": "rear_deck", "size": [0.8, 0.35, 0.45], "desc": "Power-pack housing at the back of the body: bevelled box, a row of seven vertical cooling fins on its back (+Y) face, two short exhaust pipes on top.", "features": ["w, l, h = bp[\"size\"]", "body = K.box(name, (w, l - 0.04, h - 0.1), bevel=0.02); K.move(body, y=-0.02, z=-0.05)   (bottom at -h/2)", "fins = K.box(name, (0.02, 0.04, h - 0.25)); K.array(fins, 7, (0.07, 0, 0)); K.move(fins, x=-0.21, y=l / 2 - 0.02, z=-0.05)   (back at +l/2)", "exhausts: for x in (-0.2, 0.2): p = K.cylinder(name, radius=0.04, depth=0.12, segments=12, axis=\"Z\"); K.move(p, x=x, y=0.05, z=h / 2 - 0.06)   (top at +h/2)", "return K.join(name, [body, fins, pipes...])"], "material": "frame_dark", "max_tris": 600}
Neighbours:
- this part sits against carapace (size [1.3, 1.9, 0.6])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.