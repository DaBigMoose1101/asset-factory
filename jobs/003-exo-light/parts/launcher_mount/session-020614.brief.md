Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `launcher_mount`. Implement `build_launcher_mount` in build.py, in place, between `# FACTORY:BEGIN launcher_mount` and `# FACTORY:END launcher_mount`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_launcher_mount(bp: PartSpec) -> Object:
    """Launcher swivel mount: short round turntable on a small base block.

    Input:  bp["size"] = [0.2, 0.25, 0.12] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 150 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - base = K.box(name, (w, l, 0.05), bevel=0.008, bevel_segments=1); K.move(base, z=-h / 2 + 0.025)
      - turntable = K.cylinder(name, radius=0.09, depth=0.075, segments=16, axis="Z"); K.move(it, z=h / 2 - 0.0375); UNION   (top at +h/2)
    """
    raise NotImplementedError("launcher_mount")
```
Blueprint entry: {"id": "launcher_mount", "size": [0.2, 0.25, 0.12], "desc": "Launcher swivel mount: short round turntable on a small base block.", "material": "frame_dark", "max_tris": 150}
Neighbours:
- this part sits against torso_frame (size [0.8, 0.45, 0.85])
- launcher_pod (size [0.36, 0.7, 0.3]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.