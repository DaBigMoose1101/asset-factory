Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `commander_cupola`. Implement `build_commander_cupola` in build.py, in place, between `# FACTORY:BEGIN commander_cupola` and `# FACTORY:END commander_cupola`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_commander_cupola(bp: PartSpec) -> Object:
    """Commander cupola: round ring with eight vision blocks around it, round hatch lid with a hinge and handle on top.

    Input:  bp["size"] = [0.8, 0.8, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 550 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.16, segments=16, axis="Z"); K.move(ring, z=zb + 0.08)
      - vision blocks: vbs = K.ring_array(K.box(name, (0.07, 0.12, 0.07)), 8, w / 2 - 0.035, axis="Z"); K.move(vbs, z=zb + 0.1); UNION
        (X is radial for ring_array axis "Z"; outer faces at radius w/2)
      - lid = K.cylinder(name, radius=0.3, depth=0.06, segments=16, axis="Z"); K.move(lid, z=zb + 0.16 + 0.03); UNION
      - hinge = K.box(name, (0.1, 0.2, 0.05)); K.move(hinge, x=-0.28, z=zb + 0.2); UNION
      - handle = K.box(name, (0.2, 0.03, 0.05)); K.move(handle, z=h / 2 - 0.025); UNION   (top of the part at +h/2)
    """
    raise NotImplementedError("commander_cupola")
```
Blueprint entry: {"id": "commander_cupola", "size": [0.8, 0.8, 0.3], "desc": "Commander cupola: round ring with eight vision blocks around it, round hatch lid with a hinge and handle on top.", "material": "armor_sand", "max_tris": 550}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.