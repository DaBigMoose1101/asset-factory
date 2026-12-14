Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `seat`. Implement `build_seat` in build.py, in place, between `# FACTORY:BEGIN seat` and `# FACTORY:END seat`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_seat(bp: PartSpec) -> Object:
    """Pilot seat: seat pan, tall backrest against the frame, headrest, two side bolsters.

    Input:  bp["size"] = [0.5, 0.5, 0.8] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 300 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - pan = K.box(name, (0.44, l, 0.1), bevel=0.02, bevel_segments=1); K.move(pan, z=-h / 2 + 0.05)   (bottom at -h/2)
      - backrest = K.box(name, (0.44, 0.08, 0.5), bevel=0.02, bevel_segments=1); K.move(it, y=l / 2 - 0.04, z=-h / 2 + 0.1 + 0.25); UNION
      - headrest = K.box(name, (0.24, 0.08, 0.14), bevel=0.02, bevel_segments=1); K.move(it, y=l / 2 - 0.04, z=h / 2 - 0.07); UNION   (top at +h/2)
      - headrest stem = K.box(name, (0.06, 0.04, 0.12)); K.move(it, y=l / 2 - 0.04, z=h / 2 - 0.17); UNION
      - side bolsters: for sx in (-1, 1): K.box(name, (0.03, l * 0.7, 0.12)) moved to (sx * (w / 2 - 0.015), -l * 0.1, -h / 2 + 0.16); UNION
    """
    raise NotImplementedError("seat")
```
Blueprint entry: {"id": "seat", "size": [0.5, 0.5, 0.8], "desc": "Pilot seat: seat pan, tall backrest against the frame, headrest, two side bolsters.", "material": "frame_dark", "max_tris": 300}
Neighbours:
- this part sits against torso_frame (size [0.8, 0.45, 0.85])
- pilot (size [0.5, 0.65, 1.15]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.