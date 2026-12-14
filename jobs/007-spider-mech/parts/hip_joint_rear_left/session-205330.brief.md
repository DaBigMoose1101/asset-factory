Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `hip_joint_rear_left`. Implement `build_hip_joint_rear_left` in build.py, in place, between `# FACTORY:BEGIN hip_joint_rear_left` and `# FACTORY:END hip_joint_rear_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hip_joint_rear_left(bp: PartSpec) -> Object:
    """Hip joint of the rear (+Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt ring on the +X cap.

    Input:  bp["size"] = [0.36, 0.34, 0.34] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - turntable = K.cylinder(name, radius=l / 2, depth=0.1, segments=20, axis="Z"); K.move(turntable, z=-h / 2 + 0.05)   (bottom at -h/2)
      - drum = K.cylinder(name, radius=0.13, depth=w - 0.04, segments=20, axis="X"); K.move(drum, z=0.04)   (top at +h/2)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=0.09, depth=0.02, segments=16, axis="X"); K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01, z=0.04)
      - return K.join(name, [turntable, drum, caps..., bolts])
    """
    raise NotImplementedError("hip_joint_rear_left")
```
Blueprint entry: {"id": "hip_joint_rear_left", "size": [0.36, 0.34, 0.34], "desc": "Hip joint of the rear (+Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt ring on the +X cap.", "features": ["w, l, h = bp[\"size\"]", "turntable = K.cylinder(name, radius=l / 2, depth=0.1, segments=20, axis=\"Z\"); K.move(turntable, z=-h / 2 + 0.05)   (bottom at -h/2)", "drum = K.cylinder(name, radius=0.13, depth=w - 0.04, segments=20, axis=\"X\"); K.move(drum, z=0.04)   (top at +h/2)", "caps: for sx in (1, -1): c = K.cylinder(name, radius=0.09, depth=0.02, segments=16, axis=\"X\"); K.move(c, x=sx * (w / 2 - 0.01), z=0.04)", "bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis=\"X\"); bolts = K.ring_array(bolt, 6, radius=0.06, axis=\"X\"); K.move(bolts, x=w / 2 - 0.01, z=0.04)", "return K.join(name, [turntable, drum, caps..., bolts])"], "material": "frame_dark", "max_tris": 450, "rotation": [0, 0, 130.0]}
Neighbours:
- this part sits against chassis_frame (size [1.0, 1.8, 0.4])
- upper_leg_rear_left (size [0.22, 0.26, 1.5]) attaches to this part and is built separately

`hip_joint_front_left` has the same contract and already passes. Its code is below: reuse it, renaming the function to `build_hip_joint_rear_left` and keeping your own docstring, then run_checks.
```python
def build_hip_joint_front_left(bp: PartSpec) -> Object:
    """Hip joint of the front (-Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt ring on the +X cap.

    Input:  bp["size"] = [0.36, 0.34, 0.34] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - turntable = K.cylinder(name, radius=l / 2, depth=0.1, segments=20, axis="Z"); K.move(turntable, z=-h / 2 + 0.05)   (bottom at -h/2)
      - drum = K.cylinder(name, radius=0.13, depth=w - 0.04, segments=20, axis="X"); K.move(drum, z=0.04)   (top at +h/2)
      - caps: for sx in (1, -1): c = K.cylinder(name, radius=0.09, depth=0.02, segments=16, axis="X"); K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
      - bolt = K.cylinder(name, radius=0.012, depth=0.02, segments=6, axis="X"); bolts = K.ring_array(bolt, 6, radius=0.06, axis="X"); K.move(bolts, x=w / 2 - 0.01, z=0.04)
      - return K.join(name, [turntable, drum, caps..., bolts])
    """
    w, l, h = bp["size"]

    # Yaw turntable base (flat cylinder on Z)
    turntable = K.cylinder("hip_tt", radius=l / 2, depth=0.1, segments=20, axis="Z")
    K.move(turntable, z=-h / 2 + 0.05)

    # Hinge drum (cylinder along X)
    drum = K.cylinder("hip_drum", radius=0.13, depth=w - 0.04, segments=20, axis="X")
    K.move(drum, z=0.04)

    # End caps on both sides of the drum
    caps = []
    for i, sx in enumerate((1, -1)):
        c = K.cylinder(f"hip_cap_{i}", radius=0.09, depth=0.02, segments=16, axis="X")
        K.move(c, x=sx * (w / 2 - 0.01), z=0.04)
        caps.append(c)

    # Bolt ring on the +X cap face
    bolt = K.cylinder("hip_bolt", radius=0.012, depth=0.02, segments=6, axis="X")
    bolts = K.ring_array(bolt, 6, radius=0.06, axis="X")
    K.move(bolts, x=w / 2 - 0.01, z=0.04)

    return K.join("hip_joint_front_left", [turntable, drum] + caps + [bolts])
```

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.