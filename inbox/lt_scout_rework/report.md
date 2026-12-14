# Report: lt_scout (lt_scout_rework)

Category: ground_vehicle. Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| hull_lower | visual | qwen | pass | 1 |
| hull_upper | visual | qwen | pass | 1 |
| engine_grille | visual | qwen | pass | 1 |
| exhaust_left | visual | qwen | pass | 1 |
| tow_hook | visual | qwen | pass | 1 |
| side_skirt_left | visual | qwen | pass | 1 |
| headlight_left | visual | claude-fallback | pass | 1 |
| toolbox_left | visual | qwen | pass | 1 |
| driver_hatch | visual | qwen | pass | 1 |
| track_left | visual | qwen | pass | 2 |
| road_wheel_left | visual | qwen | pass | 1 |
| drive_sprocket_left | visual | qwen | pass | 1 |
| idler_wheel_left | visual | qwen | pass | 1 |
| turret | visual | qwen | pass | 1 |
| commander_cupola | visual | qwen | pass | 1 |
| gunner_sight | visual | qwen | pass | 1 |
| smoke_launcher_left | visual | claude-fallback | pass | 1 |
| stowage_bin | visual | qwen | pass | 1 |
| antenna | visual | qwen | pass | 1 |
| gun_mantlet | visual | qwen | pass | 1 |
| gun_barrel | visual | qwen | pass | 1 |
| engine | component | auto | pass | 0 |
| ammo_rack | component | auto | pass | 0 |
| driver_seat | component | auto | pass | 0 |
| crew_commander | component | auto | pass | 0 |
| crew_gunner | component | auto | pass | 0 |

## Qwen sessions

- part hull_lower: pass, 4 tool rounds, 1477 tokens, 0.7 min. Built hull_lower as a side-profile extrusion (axis='X') with trapezoidal (y,z) outline creating a military-style lower hull tub with steeper front slope and gen
- part hull_upper: pass, 4 tool rounds, 13155 tokens, 5.1 min. Implemented build_hull_upper: a K.profile-based hull deck with a 5-point y-z side outline creating the glacis slope, two 45° rotated box boolean cutters for cha
- part engine_grille: pass, 6 tool rounds, 13067 tokens, 5.3 min. Engine grille built: base plate (1.4×1.3×0.02m), 4 raised rim bars (0.04m wide, 0.06m tall, inset 0.02m), and 10 tilted louvre slats (30° rotation, arrayed alon
- part exhaust_left: pass, 4 tool rounds, 1569 tokens, 0.6 min. Implemented exhaust_left as a beveled box (0.4×0.2×0.25m) with three horizontal slot cutouts on the rear (+Y) face using boolean difference operations. 92 tris,
- part tow_hook: pass, 4 tool rounds, 3566 tokens, 1.3 min. tow_hook: mounting plate (0.12×0.04×0.16) on +Y side with a pierced lug (0.05×0.11×0.12) extending toward -Y, hole drilled through lug via X-axis cylinder boole
- part side_skirt_left: pass, 8 tool rounds, 5623 tokens, 2.0 min. side_skirt_left: Top mounting rail + 4 armor panels with gaps, chamfered front lower corner via boolean cut. 194 tris, all checks pass.
- part headlight_left: out_of_steps, 14 tool rounds, 26062 tokens, 10.9 min. stopped after 14 tool rounds
- part toolbox_left: pass, 4 tool rounds, 2086 tokens, 0.9 min. toolbox_left: deck toolbox with body box, overhanging bevelled lid, and two +X face latches — 88 tris, all checks pass.
- part driver_hatch: pass, 4 tool rounds, 10439 tokens, 4.6 min. Implemented driver_hatch with base plate (bevelled box), cylindrical hatch lid, and two wedge periscopes at the front edge. All union booleans into a single clo
- part track_left: pass, 13 tool rounds, 32700 tokens, 14.0 min. Built the left track loop as a stadium-shaped belt with through hole and grouser bars. Used cylinders + box union for the outer stadium body, boolean difference
- part road_wheel_left: pass, 7 tool rounds, 16744 tokens, 8.3 min. Implemented build_road_wheel_left: disc cylinder (r=0.28, depth=0.30) with dish cutout (0.03m deep via boolean), central hub (r=0.08, depth=0.36) via union, and
- part drive_sprocket_left: pass, 6 tool rounds, 8600 tokens, 3.2 min. Implemented drive_sprocket_left: X-axis cylinder disc (r=0.30, depth=0.24) with 12 ring-arrayed box teeth (radius 0.325), central hub (r=0.1, depth=0.36), and 5
- part idler_wheel_left: pass, 4 tool rounds, 1804 tokens, 0.7 min. Built idler_wheel_left as a disc with 5 ring-arranged lightening holes (boolean), a rim lip on the outer face, and a central hub — all checks pass at 500 tris.
- part turret: pass, 6 tool rounds, 3874 tokens, 2.8 min. Implemented build_turret: K.profile from the specified plan outline extruded along Z, tapered with factor 0.75, beveled edges at 0.015m, returned as single clos
- part commander_cupola: pass, 7 tool rounds, 28910 tokens, 12.4 min. Implemented commander_cupola with a cylindrical base ring, 6 vision blocks via ring_array, a hatch lid cylinder, a hinge plate, and a handle bar — all unioned i
- part gunner_sight: pass, 4 tool rounds, 5406 tokens, 2.0 min. gunner_sight: box with sloped top-front edge (via 5-point profile extruded along X) and recessed window (via boolean cut), beveled edges — 116 tris, all checks 
- part smoke_launcher_left: stalled, 0 tool rounds, 29282 tokens, 11.1 min. no tool call (length)
- part stowage_bin: pass, 4 tool rounds, 4874 tokens, 1.8 min. Implemented build_stowage_bin: open-top basket created via boolean subtraction (0.03m walls/floor, open top), three vertical ribs on the rear face, and a rolled
- part antenna: pass, 6 tool rounds, 7135 tokens, 4.1 min. Implemented build_antenna: a round base cylinder (radius 0.04, depth 0.1), a spring section cylinder (radius 0.02, depth 0.09), and a tapering whip cone (bottom
- part gun_mantlet: pass, 4 tool rounds, 2924 tokens, 1.1 min. Implemented gun_mantlet as a compact bevelled body block with a barrel collar cylinder (UNION) and a coaxial gun port hole (DIFFERENCE boolean). All checks pass
- part gun_barrel: pass, 4 tool rounds, 6777 tokens, 2.4 min. Implemented gun_barrel with tube, fume extractor bulge, 3 thermal sleeve bands, boxy muzzle brake with 2 ports, and hollow bore - all checks pass at 820 tris.
- assembly *: pass, 7 tool rounds, 11372 tokens, 6.8 min. Assembled the lt_scout light scout tank. All 21 parts plus 5 auto-generated hitbox components pass their individual checks and all assembly checks (parts_attach

## Export

- LOD tris: {'LOD0': 11360, 'LOD1': 5678, 'LOD2': 2836} (budget 18000)
- hull: 9022 tris, [2.92, 6.14, 1.75] m, pivot [0, 0, 0], materials ['armor_olive', 'armor_dark', 'gun_steel', 'track_steel']
- turret: 1294 tris, [1.88, 2.443, 1.7] m, pivot [0, 0.4, 1.55], materials ['armor_olive', 'gun_steel', 'armor_dark']
- gun: 1028 tris, [0.5, 4.05, 0.35] m, pivot [0, -0.75, 1.8], materials ['gun_steel']
- collision hulls 3, sockets ['SOCKET_muzzle', 'SOCKET_commander_view', 'SOCKET_exhaust_left', 'SOCKET_exhaust_right'], components 5
- files: SM_lt_scout.fbx (330.0 KB), CMP_lt_scout.fbx (23.7 KB), SM_lt_scout_LOD1.fbx (217.5 KB), SM_lt_scout_LOD2.fbx (126.7 KB), lt_scout.glb (573.1 KB), lt_scout.blend (366.6 KB)

## Local model totals

- 22 sessions, 124 tool rounds, 237446 output tokens, 102.2 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
