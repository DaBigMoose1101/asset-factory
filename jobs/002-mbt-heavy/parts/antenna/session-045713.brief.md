Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `antenna`. Implement `build_antenna` in build.py, in place, between `# FACTORY:BEGIN antenna` and `# FACTORY:END antenna`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_antenna(bp: PartSpec) -> Object:
    """Radio antenna: round base, short spring section and a thin tapering whip.

    Input:  bp["size"] = [0.08, 0.08, 1] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 120 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, _, h = bp["size"]; zb = -h / 2
      - base = K.cylinder(name, radius=w / 2, depth=0.1, segments=10, axis="Z"); K.move(base, z=zb + 0.05)
      - spring = K.cylinder(name, radius=0.02, depth=0.09, segments=8, axis="Z"); K.move(spring, z=zb + 0.14); UNION
      - whip = K.cone(name, radius_bottom=0.012, radius_top=0.005, depth=h - 0.18, segments=6, axis="Z");
        K.move(whip, z=zb + 0.18 + (h - 0.18) / 2); UNION   (top at +h/2)
    """
    raise NotImplementedError("antenna")
```
Blueprint entry: {"id": "antenna", "size": [0.08, 0.08, 1.0], "desc": "Radio antenna: round base, short spring section and a thin tapering whip.", "material": "gun_steel", "max_tris": 120}
Neighbours:
- this part sits against turret_bustle (size [2.6, 1.3, 0.6])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.