Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

Your part: `cockpit_cage`. Implement `build_cockpit_cage` in build.py, in place, between `# FACTORY:BEGIN cockpit_cage` and `# FACTORY:END cockpit_cage`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_cockpit_cage(bp: PartSpec) -> Object:
    """Open tubular roll cage around the seated pilot: floor plate with a footrest, four corner posts, two roof hoops and a top spine bar, open on all sides.

    Input:  bp["size"] = [0.95, 0.95, 1.2] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1400 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]; r = 0.03 (tube radius); every tube K.cylinder(..., segments=8)
      - floor = K.box(name, (w, l, 0.04)); K.move(floor, z=-h / 2 + 0.02)
      - footrest = K.box(name, (w * 0.6, 0.12, 0.08)); K.move(it, y=-l / 2 + 0.15, z=-h / 2 + 0.08); UNION
      - four corner posts: for x in (+/-(w / 2 - r)) and y in (+/-(l / 2 - r)): K.cylinder(name, radius=r, depth=h - 0.05, axis="Z") at z=0.015; UNION
        (posts end 0.01 m below the roof so caps never sit on a tube's tangent)
      - roof frame: two bars along X K.cylinder(radius=r, depth=w - 0.02, axis="X") at y=+/-(l / 2 - r), z=h / 2 - r;
        two bars along Y K.cylinder(radius=r, depth=l - 0.02, axis="Y") at x=+/-(w / 2 - r), z=h / 2 - r; UNION all
      - top spine bar along Y at x=0, z=h / 2 - r (depth l - 0.02); UNION
      - waist rails: bars along Y at x=+/-(w / 2 - r), z=-0.1 (depth l - 0.02); UNION   (open front, back and sides otherwise)
    """
    raise NotImplementedError("cockpit_cage")
```
Blueprint entry: {"id": "cockpit_cage", "size": [0.95, 0.95, 1.2], "desc": "Open tubular roll cage around the seated pilot: floor plate with a footrest, four corner posts, two roof hoops and a top spine bar, open on all sides.", "material": "frame_dark", "max_tris": 1400}
Neighbours:
- this part sits against torso_frame (size [0.8, 0.45, 0.85])
- control_bar (size [0.85, 0.2, 0.25]) attaches to this part and is built separately
- sensor_head (size [0.3, 0.2, 0.14]) attaches to this part and is built separately

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.