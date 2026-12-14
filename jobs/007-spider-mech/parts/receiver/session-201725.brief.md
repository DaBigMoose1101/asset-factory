Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

Your part: `receiver`. Implement `build_receiver` in build.py, in place, between `# FACTORY:BEGIN receiver` and `# FACTORY:END receiver`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_receiver(bp: PartSpec) -> Object:
    """Cannon receiver / breech housing: long bevelled box, a stepped-down narrower nose at the front (-Y) where the barrel enters, trunnion bosses through both sides, a raised breech cover with a hinge bar on top, a recoil buffer block under the rear.

    Input:  bp["size"] = [0.5, 1.2, 0.54] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 900 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - body = K.box(name, (w - 0.08, l - 0.25, h - 0.12), bevel=0.02); K.move(body, y=0.125, z=-0.02)
      - nose = K.box(name, (w - 0.16, 0.25, h - 0.24), bevel=0.015); K.move(nose, y=-l / 2 + 0.125)   (front at -l/2)
      - trunnion = K.cylinder(name, radius=0.09, depth=w, segments=16, axis="X"); K.move(trunnion, y=-0.2)   (full width; the gun pivot)
      - cover = K.box(name, (w - 0.16, 0.6, 0.08), bevel=0.01); K.move(cover, y=0.2, z=h / 2 - 0.04)   (top at +h/2)
      - hinge = K.cylinder(name, radius=0.025, depth=w - 0.14, segments=10, axis="X"); K.move(hinge, y=0.52, z=h / 2 - 0.05)
      - buffer = K.box(name, (w - 0.2, 0.4, 0.08)); K.move(buffer, y=l / 2 - 0.3, z=-h / 2 + 0.04)   (bottom at -h/2)
      - return K.join(name, [body, nose, trunnion, cover, hinge, buffer])
    """
    raise NotImplementedError("receiver")
```
Blueprint entry: {"id": "receiver", "size": [0.5, 1.2, 0.54], "desc": "Cannon receiver / breech housing: long bevelled box, a stepped-down narrower nose at the front (-Y) where the barrel enters, trunnion bosses through both sides, a raised breech cover with a hinge bar on top, a recoil buffer block under the rear.", "features": ["w, l, h = bp[\"size\"]", "body = K.box(name, (w - 0.08, l - 0.25, h - 0.12), bevel=0.02); K.move(body, y=0.125, z=-0.02)", "nose = K.box(name, (w - 0.16, 0.25, h - 0.24), bevel=0.015); K.move(nose, y=-l / 2 + 0.125)   (front at -l/2)", "trunnion = K.cylinder(name, radius=0.09, depth=w, segments=16, axis=\"X\"); K.move(trunnion, y=-0.2)   (full width; the gun pivot)", "cover = K.box(name, (w - 0.16, 0.6, 0.08), bevel=0.01); K.move(cover, y=0.2, z=h / 2 - 0.04)   (top at +h/2)", "hinge = K.cylinder(name, radius=0.025, depth=w - 0.14, segments=10, axis=\"X\"); K.move(hinge, y=0.52, z=h / 2 - 0.05)", "buffer = K.box(name, (w - 0.2, 0.4, 0.08)); K.move(buffer, y=l / 2 - 0.3, z=-h / 2 + 0.04)   (bottom at -h/2)", "return K.join(name, [body, nose, trunnion, cover, hinge, buffer])"], "material": "gun_grey", "max_tris": 900}
Neighbours:
- this part sits against turret_ring (size [0.7, 0.7, 0.24])
- ammo_box (size [0.3, 0.8, 0.7]) attaches to this part and is built separately
- gun_barrel (size [0.2, 2.8, 0.2]) attaches to this part and is built separately
- coax_gun (size [0.1, 1.5, 0.1]) attaches to this part and is built separately
- gun_sight (size [0.14, 0.3, 0.18]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.