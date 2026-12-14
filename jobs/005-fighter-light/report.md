# Report: fighter_light (005-fighter-light)

Category: spaceship. Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| fuselage_front | visual | qwen | pass | 1 |
| fuselage_mid | visual | qwen | pass | 1 |
| tail_section | visual | qwen | pass | 1 |
| canopy | visual | qwen | pass | 1 |
| dorsal_spine | visual | qwen | pass | 1 |
| rcs_block | visual | qwen | pass | 1 |
| engine_left | visual | qwen | pass | 1 |
| engine_nozzle_left | visual | qwen | pass | 1 |
| vertical_fin_left | visual | qwen | pass | 1 |
| wing_left | visual | qwen | pass | 1 |
| wingtip_cannon_left | visual | claude-fallback | pass | 1 |
| missile_pylon_left | visual | qwen | pass | 1 |
| chin_turret | visual | qwen | pass | 1 |
| chin_guns | visual | qwen | pass | 1 |
| pilot | component | auto | pass | 0 |
| reactor | component | auto | pass | 0 |
| ammo_bay | component | auto | pass | 0 |
| engine_core_left | component | auto | pass | 0 |

## Qwen sessions

- part fuselage_front: pass, 4 tool rounds, 13926 tokens, 5.0 min. Implemented fuselage_front: chiselled nose section built from side+plan profile INTERSECT boolean with panel groove cutouts and edge beveling. 272 tris, all che
- part fuselage_mid: pass, 6 tool rounds, 18446 tokens, 7.2 min. Implemented fuselage_mid: hexagonal cross-section profile extruded along Y, tapered at the rear (factor 0.85), with 8 panel grooves (top/bottom/sides at y=-1.0 
- part tail_section: pass, 4 tool rounds, 7307 tokens, 2.6 min. Implemented tail_section: tapered body via K.profile + K.taper (factor=0.7), rear vent slot via K.boolean with a box cutter, K.bevel_edges for polish. Passes al
- part canopy: pass, 4 tool rounds, 3717 tokens, 1.4 min. Implemented build_canopy as an INTERSECT of a side profile (sloped windscreen/flat top/sloped rear) and a front arch profile, producing a faceted canopy mesh at
- part dorsal_spine: pass, 4 tool rounds, 7485 tokens, 2.7 min. Implemented dorsal_spine as a wedge-profile fairing (K.profile) with boolean-unioned sensor dome (sphere), antenna blade (box), and base flange (box). 176 tris,
- part rcs_block: pass, 4 tool rounds, 3683 tokens, 1.3 min. rcs_block: bevelled cube (0.25³ m) with three 0.05-radius cylindrical nozzle recesses cut into +X, +Z, and -Y faces via boolean DIFFERENCE. 164 tris, all checks
- part engine_left: pass, 4 tool rounds, 6501 tokens, 2.3 min. engine_left: cylindrical nacelle with intake recess, cone spike, two raised bands, and inner mounting pylon — 676 tris, all checks pass.
- part engine_nozzle_left: pass, 6 tool rounds, 16096 tokens, 5.9 min. Implemented engine_nozzle_left as a hollow flared cone (cone boolean), with 8 external ribs via ring_array and an internal exhaust plate. Adjusted rib ring radi
- part vertical_fin_left: pass, 4 tool rounds, 8764 tokens, 3.1 min. Implemented vertical_fin_left: trapezoidal swept fin profile extruded along X with bevel edges, boolean-unioned root fairing at the base and tip light at the up
- part wing_left: pass, 4 tool rounds, 13515 tokens, 5.2 min. Implemented build_wing_left: forward-swept wing using K.profile for the plan outline and thickness wedge, K.boolean INTERSECT to combine them, and K.boolean DIF
- part wingtip_cannon_left: out_of_steps, 14 tool rounds, 19283 tokens, 7.8 min. stopped after 14 tool rounds
- part missile_pylon_left: pass, 4 tool rounds, 10136 tokens, 3.6 min. Implemented build_missile_pylon_left: missile body (cylinder), nose cone (cone rotated 180°), cross fins (two perpendicular boxes at rear), and pylon blade (thi
- part chin_turret: pass, 4 tool rounds, 6518 tokens, 2.3 min. chin_turret: ball sphere (r=0.35) cut flat on top via boolean, mounting ring added (UNION), embrasure slot cut into front (-Y). 280 tris, all checks pass.
- part chin_guns: pass, 4 tool rounds, 4581 tokens, 1.6 min. Implemented build_chin_guns: receiver box at rear, two 10-segment barrels side-by-side, and two muzzle sleeves at the front, all merged via boolean UNION into a

## Export

- LOD tris: {'LOD0': 5150, 'LOD1': 2574, 'LOD2': 1282} (budget 15000)
- hull: 1324 tris, [3.32, 13.25, 2.983] m, pivot [0, 0, 0], materials ['hull_light', 'hull_grey', 'canopy_glass', 'accent_red']
- engine_l: 1088 tris, [1.33, 4.35, 1.26] m, pivot [1.4, 4.55, -0.1], materials ['hull_grey', 'engine_dark']
- engine_r: 1088 tris, [1.33, 4.35, 1.26] m, pivot [-1.4, 4.55, -0.1], materials ['hull_grey', 'engine_dark']
- wing_l: 579 tris, [4.375, 4.403, 0.8] m, pivot [1.2, 0.8, 0.3], materials ['hull_light', 'hull_grey']
- wing_r: 579 tris, [4.375, 4.403, 0.8] m, pivot [-1.2, 0.8, 0.3], materials ['hull_light', 'hull_grey']
- turret_chin: 492 tris, [0.7, 1.75, 0.5] m, pivot [0, -4.8, -0.55], materials ['hull_grey', 'engine_dark']
- collision hulls 6, sockets ['SOCKET_exhaust_l', 'SOCKET_exhaust_r', 'SOCKET_hardpoint_l', 'SOCKET_hardpoint_r', 'SOCKET_cannon_muzzle_l', 'SOCKET_cannon_muzzle_r', 'SOCKET_chin_gun_muzzle', 'SOCKET_cockpit_cam'], components 5
- files: SM_fighter_light.fbx (217.8 KB), CMP_fighter_light.fbx (23.8 KB), SM_fighter_light_LOD1.fbx (131.9 KB), SM_fighter_light_LOD2.fbx (84.0 KB), fighter_light.glb (260.3 KB), fighter_light.blend (222.9 KB)

## Local model totals

- 14 sessions, 70 tool rounds, 139958 output tokens, 52.1 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
