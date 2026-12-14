Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `launcher_pod`. Implement `build_launcher_pod` in build.py, in place, between `# FACTORY:BEGIN launcher_pod` and `# FACTORY:END launcher_pod`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_launcher_pod(bp: PartSpec) -> Object:
    """Missile pod on the right shoulder: bevelled box with a 2x3 grid of round tube openings on its front (-Y) face, a side rail on its outer (-X) face and two exhaust ports on its rear (+Y) face.

    Input:  bp["size"] = [0.36, 0.7, 0.3] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 600 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; cx = 0.015 (centre of the box body in x)
      - body = K.box(name, (w - 0.03, l, h), bevel=0.02, bevel_segments=1); K.move(body, x=cx)   (rail side is -X)
      - tube openings on the front (-Y) face: for x in (cx - 0.1, cx, cx + 0.1) and z in (-0.065, 0.065):
        cut = K.cylinder(name, radius=0.045, depth=0.2, segments=12, axis="Y"); K.move(cut, x=x, y=-l / 2, z=z); K.boolean(body, cut)   (0.1 m deep)
      - side rail on the outer (-X) face: K.box(name, (0.03, l * 0.8, 0.05)) moved to (-w / 2 + 0.015, 0, 0); UNION
      - rear exhaust ports: for x in (cx - 0.08, cx + 0.08): K.cylinder(name, radius=0.04, depth=0.06, segments=12, axis="Y") at (x, l / 2, 0); DIFFERENCE
    """
    raise NotImplementedError("launcher_pod")
```
Blueprint entry: {"id": "launcher_pod", "size": [0.36, 0.7, 0.3], "desc": "Missile pod on the right shoulder: bevelled box with a 2x3 grid of round tube openings on its front (-Y) face, a side rail on its outer (-X) face and two exhaust ports on its rear (+Y) face.", "material": "accent_orange", "max_tris": 600}
Neighbours:
- this part sits against launcher_mount (size [0.2, 0.25, 0.12])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.