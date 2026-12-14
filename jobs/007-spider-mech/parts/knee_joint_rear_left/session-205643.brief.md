Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `knee_joint_rear_left`. Implement `build_knee_joint_rear_left` in build.py, in place, between `# FACTORY:BEGIN knee_joint_rear_left` and `# FACTORY:END knee_joint_rear_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_knee_joint_rear_left(bp: PartSpec) -> Object:
    """Knee hinge of the rear (+Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.

    Input:  bp["size"] = [0.36, 0.28, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.06, segments=20, axis="X")   (y extent = l)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=r - 0.03, depth=0.03, segments=20, axis="X"); K.move(c, x=sx * (w / 2 - 0.015))   (x extent = w)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01)
      - knuckle = K.box(name, (w - 0.1, l * 0.7, 0.05), bevel=0.01); K.move(knuckle, z=h / 2 - 0.025)   (top at +h/2; the drum alone is only l tall)
      - skid = K.box(name, (w - 0.16, l * 0.5, 0.03)); K.move(skid, z=-h / 2 + 0.015)   (bottom at -h/2)
      - return K.join(name, [drum, caps..., bolts, knuckle, skid])
    """
    raise NotImplementedError("knee_joint_rear_left")
```
Blueprint entry: {"id": "knee_joint_rear_left", "size": [0.36, 0.28, 0.3], "desc": "Knee hinge of the rear (+Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.", "features": ["w, l, h = bp[\"size\"]; r = l / 2", "drum = K.cylinder(name, radius=r, depth=w - 0.06, segments=20, axis=\"X\")   (y extent = l)", "caps: for sx in (1, -1): c = K.cylinder(name, radius=r - 0.03, depth=0.03, segments=20, axis=\"X\"); K.move(c, x=sx * (w / 2 - 0.015))   (x extent = w)", "bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis=\"X\"); bolts = K.ring_array(bolt, 6, radius=0.06, axis=\"X\"); K.move(bolts, x=w / 2 - 0.01)", "knuckle = K.box(name, (w - 0.1, l * 0.7, 0.05), bevel=0.01); K.move(knuckle, z=h / 2 - 0.025)   (top at +h/2; the drum alone is only l tall)", "skid = K.box(name, (w - 0.16, l * 0.5, 0.03)); K.move(skid, z=-h / 2 + 0.015)   (bottom at -h/2)", "return K.join(name, [drum, caps..., bolts, knuckle, skid])"], "material": "frame_dark", "max_tris": 400, "rotation": [0, 0, 130.0]}
Neighbours:
- this part sits against upper_leg_rear_left (size [0.22, 0.26, 1.5])
- lower_leg_rear_left (size [0.2, 0.24, 2.2]) attaches to this part and is built separately

`knee_joint_front_left` has the same contract and already passes. Its code is below: reuse it, renaming the function to `build_knee_joint_rear_left` and keeping your own docstring, then run_checks.
```python
def build_knee_joint_front_left(bp: PartSpec) -> Object:
    """Knee hinge of the front (-Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.

    Input:  bp["size"] = [0.36, 0.28, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = l / 2
      - drum = K.cylinder(name, radius=r, depth=w - 0.06, segments=20, axis="X")   (y extent = l)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=r - 0.03, depth=0.03, segments=20, axis="X"); K.move(c, x=sx * (w / 2 - 0.015))   (x extent = w)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01)
      - knuckle = K.box(name, (w - 0.1, l * 0.7, 0.05), bevel=0.01); K.move(knuckle, z=h / 2 - 0.025)   (top at +h/2; the drum alone is only l tall)
      - skid = K.box(name, (w - 0.16, l * 0.5, 0.03)); K.move(skid, z=-h / 2 + 0.015)   (bottom at -h/2)
      - return K.join(name, [drum, caps..., bolts, knuckle, skid])
    """
    w, l, h = bp["size"]
    r = l / 2.0

    # Main drum body - cylinder along X
    drum = K.cylinder("drum", radius=r, depth=w - 0.06, segments=14, axis="X")

    # Raised end caps on both ends
    caps = []
    for sx in (1, -1):
        c = K.cylinder("cap", radius=r - 0.03, depth=0.03, segments=14, axis="X")
        K.move(c, x=sx * (w / 2.0 - 0.015))
        caps.append(c)

    # Bolt ring on the +X cap
    bolt = K.cylinder("bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2.0 - 0.01)

    # Knuckle plate across the top
    knuckle = K.box("knuckle", (w - 0.1, l * 0.7, 0.05), bevel=0.01)
    K.move(knuckle, z=h / 2.0 - 0.025)

    # Skid plate on the bottom
    skid = K.box("skid", (w - 0.16, l * 0.5, 0.03))
    K.move(skid, z=-h / 2.0 + 0.015)

    # Join everything into one object
    return K.join("knee_joint_front_left", [drum] + caps + [bolts, knuckle, skid])
```

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.