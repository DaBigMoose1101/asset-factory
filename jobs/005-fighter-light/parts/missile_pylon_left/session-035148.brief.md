Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `missile_pylon_left`. Implement `build_missile_pylon_left` in build.py, in place, between `# FACTORY:BEGIN missile_pylon_left` and `# FACTORY:END missile_pylon_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_missile_pylon_left(bp: PartSpec) -> Object:
    """Underwing pylon with one missile along Y: thin pylon blade on top, round missile body with a pointed nose toward -Y and four cross fins at the rear.

    Input:  bp["size"] = [0.3, 2.2, 0.55] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; zm = -h / 2 + 0.15 (missile axis)
      - body = K.cylinder(name, radius=0.12, depth=l - 0.3, segments=12, axis="Y"); K.move(body, y=0.15, z=zm)
      - nose = K.cone(name, radius_bottom=0.12, radius_top=0.0, depth=0.3, segments=12, axis="Y"); K.rotate(nose, z_deg=180) (tip toward -Y);
        K.move(nose, y=-l / 2 + 0.15, z=zm); UNION
      - fins: a = K.box(name, (w, 0.3, 0.02)); b = K.box(name, (0.02, 0.3, 0.3)); move both to (0, l / 2 - 0.15, zm); UNION both
      - pylon blade from just inside the missile top up to +h/2: hb = h / 2 - (zm + 0.1); K.box(name, (0.08, 1.4, hb)) moved to z = h / 2 - hb / 2; UNION
    """
    raise NotImplementedError("missile_pylon_left")
```
Blueprint entry: {"id": "missile_pylon_left", "size": [0.3, 2.2, 0.55], "desc": "Underwing pylon with one missile along Y: thin pylon blade on top, round missile body with a pointed nose toward -Y and four cross fins at the rear.", "material": "hull_grey", "max_tris": 600}
Neighbours:
- this part sits against wing_left (size [4.2, 3.6, 0.25])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.