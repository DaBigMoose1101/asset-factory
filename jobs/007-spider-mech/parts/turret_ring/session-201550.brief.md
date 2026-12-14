Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `turret_ring`. Implement `build_turret_ring` in build.py, in place, between `# FACTORY:BEGIN turret_ring` and `# FACTORY:END turret_ring`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_turret_ring(bp: PartSpec) -> Object:
    """Turret race on top of the shell: wide flat drum, a narrower raised collar on top, eight bolts around the top of the drum.

    Input:  bp["size"] = [0.7, 0.7, 0.24] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.cylinder(name, radius=w / 2, depth=h * 0.55, segments=24, axis="Z"); K.move(base, z=-h / 2 + h * 0.275)   (bottom at -h/2)
      - collar = K.cylinder(name, radius=w / 2 - 0.08, depth=h * 0.5, segments=24, axis="Z"); K.move(collar, z=h / 2 - h * 0.25)   (top at +h/2)
      - bolt = K.cylinder(name, radius=0.018, depth=0.03, segments=8, axis="Z"); bolts = K.ring_array(bolt, 8, radius=w / 2 - 0.04, axis="Z"); K.move(bolts, z=-h / 2 + h * 0.55 + 0.01)
      - return K.join(name, [base, collar, bolts])
    """
    raise NotImplementedError("turret_ring")
```
Blueprint entry: {"id": "turret_ring", "size": [0.7, 0.7, 0.24], "desc": "Turret race on top of the shell: wide flat drum, a narrower raised collar on top, eight bolts around the top of the drum.", "features": ["w, l, h = bp[\"size\"]", "base = K.cylinder(name, radius=w / 2, depth=h * 0.55, segments=24, axis=\"Z\"); K.move(base, z=-h / 2 + h * 0.275)   (bottom at -h/2)", "collar = K.cylinder(name, radius=w / 2 - 0.08, depth=h * 0.5, segments=24, axis=\"Z\"); K.move(collar, z=h / 2 - h * 0.25)   (top at +h/2)", "bolt = K.cylinder(name, radius=0.018, depth=0.03, segments=8, axis=\"Z\"); bolts = K.ring_array(bolt, 8, radius=w / 2 - 0.04, axis=\"Z\"); K.move(bolts, z=-h / 2 + h * 0.55 + 0.01)", "return K.join(name, [base, collar, bolts])"], "material": "frame_dark", "max_tris": 500}
Neighbours:
- this part sits against carapace (size [1.3, 1.9, 0.6])
- receiver (size [0.5, 1.2, 0.54]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.