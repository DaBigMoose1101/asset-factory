Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

Your part: `rcs_block`. Implement `build_rcs_block` in build.py, in place, between `# FACTORY:BEGIN rcs_block` and `# FACTORY:END rcs_block`.
The planner wrote this typed contract; keep the signature and docstring:
```python
def build_rcs_block(bp: PartSpec) -> Object:
    """Reaction-control thruster block: bevelled cube with a small round nozzle recess on its outer (+X) face, its top and its front (-Y) face.

    Input:  bp["size"] = [0.25, 0.25, 0.25] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 260 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - w, l, h = bp["size"]
      - block = K.box(name, (w, l, h), bevel=0.02, bevel_segments=1)
      - nozzle recesses: K.cylinder(name, radius=0.05, depth=0.06, segments=10, axis="X") at x=+w/2; axis="Z" at z=+h/2; axis="Y" at y=-l/2; DIFFERENCE each
    """
    raise NotImplementedError("rcs_block")
```
Blueprint entry: {"id": "rcs_block", "size": [0.25, 0.25, 0.25], "desc": "Reaction-control thruster block: bevelled cube with a small round nozzle recess on its outer (+X) face, its top and its front (-Y) face.", "material": "hull_grey", "max_tris": 260}
Neighbours:
- this part sits against fuselage_mid (size [2.4, 5.0, 1.8])

Work loop: write the function (replace_function or edit_file) -> read the lint result -> run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. Call give_up only if the contract itself is impossible.