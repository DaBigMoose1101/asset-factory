Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `hand_left`. Implement `build_hand_left` in build.py, in place, between `# FACTORY:BEGIN hand_left` and `# FACTORY:END hand_left`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_hand_left(bp: PartSpec) -> Object:
    """Three-finger claw pointing forward (-Y): palm block, two jointed fingers on top and an opposed thumb below, all angled slightly inward.

    Input:  bp["size"] = [0.2, 0.25, 0.22] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - cuff = K.box(name, (w, 0.04, h), bevel=0.02, bevel_segments=1); K.move(cuff, y=l / 2 - 0.02)   (rounded square wrist cuff, back at +l/2)
      - palm = K.box(name, (0.14, 0.1, 0.12), bevel=0.01, bevel_segments=1); K.move(palm, y=l / 2 - 0.09); UNION
      - two fingers on top: for x in (-0.04, 0.04): seg1 = K.box(name, (0.035, 0.08, 0.04)) at (x, 0.0, 0.05);
        seg2 = K.box(name, (0.03, 0.07, 0.035)); K.rotate(seg2, x_deg=20) (tip curls down); K.move(seg2, x=x, y=-0.07, z=0.035); UNION both
      - thumb below: t = K.box(name, (0.04, 0.12, 0.04)); K.rotate(t, x_deg=-15) (tip curls up); K.move(t, y=-0.03, z=-0.06); UNION
      - check K.dims: the fingertip must reach y = -l/2; shift the finger segments along y if short
    """
    raise NotImplementedError("hand_left")
```
Blueprint entry: {"id": "hand_left", "size": [0.2, 0.25, 0.22], "desc": "Three-finger claw pointing forward (-Y): palm block, two jointed fingers on top and an opposed thumb below, all angled slightly inward.", "material": "frame_dark", "max_tris": 400}
Neighbours:
- this part sits against forearm_left (size [0.2, 0.22, 0.48])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.