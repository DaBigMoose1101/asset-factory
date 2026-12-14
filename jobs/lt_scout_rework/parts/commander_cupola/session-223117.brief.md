Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `commander_cupola`. Implement `build_commander_cupola` in build.py, in place, between `# FACTORY:BEGIN commander_cupola` and `# FACTORY:END commander_cupola`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_commander_cupola(bp: PartSpec) -> Object:
    """Commander cupola: short round ring with six vision blocks around it, round hatch lid with a handle on top.

    Input:  bp["size"] = [0.6, 0.6, 0.22] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 500 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - ring = K.cylinder(name, radius=w / 2 - 0.03, depth=0.14, segments=16, axis="Z"); K.move(ring, z=zb + 0.07)
      - vision blocks: vb = K.box(name, (0.07, 0.1, 0.06))   (X is radial for ring_array axis "Z")
        vbs = K.ring_array(vb, 6, w / 2 - 0.035, axis="Z"); K.move(vbs, z=zb + 0.09); UNION   (outer faces at radius w/2)
      - lid = K.cylinder(name, radius=0.22, depth=0.05, segments=16, axis="Z"); K.move(lid, z=zb + 0.14 + 0.02); UNION
      - hinge = K.box(name, (0.08, 0.16, 0.05)); K.move(hinge, x=-0.2, z=zb + 0.16); UNION
      - handle = K.box(name, (0.16, 0.03, 0.04)); K.move(handle, z=h / 2 - 0.02); UNION   (top of the part at +h/2)
    """
    raise NotImplementedError("commander_cupola")
```
Blueprint entry: {"id": "commander_cupola", "size": [0.6, 0.6, 0.22], "desc": "Commander cupola: short round ring with six vision blocks around it, round hatch lid with a handle on top.", "material": "armor_olive", "max_tris": 500}
Neighbours:
- this part sits against turret (size [1.7, 2.2, 0.5])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.