Job folder: 002-mbt-heavy. Asset: mbt_heavy (ground_vehicle). Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

Your part: `smoke_launcher_left`. Implement `build_smoke_launcher_left` in build.py, in place, between `# FACTORY:BEGIN smoke_launcher_left` and `# FACTORY:END smoke_launcher_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_smoke_launcher_left(bp: PartSpec) -> Object:
    """Smoke grenade launcher: six short open tubes in two rows of three, pointing forward (-Y) and up 30 degrees, on a mounting block.

    Input:  bp["size"] = [0.35, 0.4, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 450 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - mount = K.box(name, (w, 0.14, 0.1), bevel=0.008, bevel_segments=1); K.move(mount, y=l / 2 - 0.07, z=-h / 2 + 0.05)
      - six tubes: for x in (-0.11, 0.0, 0.11) and dz in (0.0, 0.09):
        t = K.tube(name, radius_outer=0.045, radius_inner=0.035, depth=0.25, segments=10, axis="Y"); K.rotate(t, x_deg=-30)   (front -Y end rises);
        K.move(t, x=x, y=-0.04, z=-0.03 + dz); UNION each into mount
      - the tube backs must sink into the mount; check K.dims against bp["size"] and shift the tube y/z offsets if the bbox is off
    """
    raise NotImplementedError("smoke_launcher_left")
```
Blueprint entry: {"id": "smoke_launcher_left", "size": [0.35, 0.4, 0.3], "desc": "Smoke grenade launcher: six short open tubes in two rows of three, pointing forward (-Y) and up 30 degrees, on a mounting block.", "material": "gun_steel", "max_tris": 450}
Neighbours:
- this part sits against turret_body (size [3.0, 3.0, 0.7])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.