Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

Your part: `smoke_launcher_left`. Implement `build_smoke_launcher_left` in build.py, in place, between `# FACTORY:BEGIN smoke_launcher_left` and `# FACTORY:END smoke_launcher_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_smoke_launcher_left(bp: PartSpec) -> Object:
    """Smoke grenade launcher: three short open tubes side by side, pointing forward (-Y) and up 30 degrees, on a mounting block.

    Input:  bp["size"] = [0.24, 0.3, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - mount = K.box(name, (w, 0.12, 0.08), bevel=0.008, bevel_segments=1); K.move(mount, y=l / 2 - 0.06, z=-h / 2 + 0.04)
      - tubes: for x in (-0.075, 0.0, 0.075): t = K.tube(name, radius_outer=0.04, radius_inner=0.03, depth=0.22, segments=10, axis="Y");
        K.rotate(t, x_deg=-30)   (front -Y end rises); K.move(t, x=x, y=-0.03, z=0.03); UNION each into mount
      - the tube backs must sink into the mount; check K.dims against bp["size"] and shift the tube y/z offsets if the bbox is off
    """
    raise NotImplementedError("smoke_launcher_left")
```
Blueprint entry: {"id": "smoke_launcher_left", "size": [0.24, 0.3, 0.25], "desc": "Smoke grenade launcher: three short open tubes side by side, pointing forward (-Y) and up 30 degrees, on a mounting block.", "material": "gun_steel", "max_tris": 300}
Neighbours:
- this part sits against turret (size [1.7, 2.2, 0.5])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.