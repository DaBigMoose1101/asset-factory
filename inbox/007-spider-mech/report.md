# Report: spider_mech (007-spider-mech)

Category: mech. Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| chassis_frame | visual | qwen | pass | 1 |
| carapace | visual | qwen | pass | 1 |
| sensor_face | visual | qwen | pass | 1 |
| sensor_eye | visual | qwen | pass | 1 |
| rear_deck | visual | qwen | pass | 1 |
| front_blade_left | visual | qwen | pass | 1 |
| turret_ring | visual | qwen | pass | 1 |
| receiver | visual | qwen | pass | 1 |
| ammo_box | visual | qwen | pass | 1 |
| gun_barrel | visual | qwen | pass | 1 |
| coax_gun | visual | qwen | pass | 1 |
| gun_sight | visual | qwen | pass | 2 |
| hip_joint_front_left | visual | qwen | pass | 1 |
| upper_leg_front_left | visual | qwen | pass | 1 |
| knee_joint_front_left | visual | qwen | pass | 1 |
| lower_leg_front_left | visual | qwen | pass | 1 |
| foot_front_left | visual | qwen | pass | 1 |
| hip_joint_rear_left | visual | qwen | pass | 1 |
| upper_leg_rear_left | visual | qwen | pass | 1 |
| knee_joint_rear_left | visual | qwen | pass | 1 |
| lower_leg_rear_left | visual | qwen | pass | 1 |
| foot_rear_left | visual | qwen | pass | 1 |
| cockpit | component | auto | pass | 0 |
| power_unit | component | auto | pass | 0 |
| ammo_store | component | auto | pass | 0 |

## Qwen sessions

- part chassis_frame: pass, 9 tool rounds, 5370 tokens, 3.0 min. Implemented chassis_frame: trapezoidal body profile with bevel edges, flat skid plate, four hip mount blocks on side faces, and two side rails. All geometry che
- part carapace: pass, 4 tool rounds, 2984 tokens, 1.1 min. Implemented build_carapace: profile-based shell with heavy bevel, raised centre spine, side armour plates, and bolt details. All checks pass (784 tris, closed m
- part sensor_face: pass, 7 tool rounds, 11077 tokens, 4.3 min. Implemented build_sensor_face: a block with a front face leaning back toward the top, three horizontal grille slats on the front, and a round sensor socket ring
- part sensor_eye: pass, 4 tool rounds, 1616 tokens, 0.6 min. sensor_eye: red optical lens built as a Y-axis cylinder barrel with a flattened dome on the front (-Y side), 284 tris, checks pass.
- part rear_deck: pass, 9 tool rounds, 4067 tokens, 1.7 min. Implemented build_rear_deck: a bevelled box body (0.8×0.31×0.35m) with seven vertical cooling fins arrayed on the +Y back face and two exhaust cylinders on top.
- part front_blade_left: pass, 8 tool rounds, 14596 tokens, 5.4 min. Implemented front_blade_left: a long forward ram blade profile extruded along X, with a bevelled edge, a mounting box at the rear, and 6 bolts (3 per side) on t
- part turret_ring: pass, 4 tool rounds, 4440 tokens, 1.6 min. Implemented turret_ring: two coaxial cylinders (wide base drum + narrower raised collar) with 8 bolt heads arranged in a ring array on top. 408 tris, all checks
- part receiver: pass, 8 tool rounds, 10659 tokens, 5.0 min. Implemented build_receiver: cannon receiver/breech housing with main bevelled body, stepped nose at front, trunnion boss through both sides, raised cover with h
- part ammo_box: pass, 4 tool rounds, 2511 tokens, 1.0 min. Implemented build_ammo_box: box magazine with bevelled body, 4 horizontal stiffening ribs on -X face, feed chute on +X face, carry handle on top, and latch bloc
- part gun_barrel: pass, 10 tool rounds, 4402 tokens, 2.4 min. Implemented gun_barrel as a series of overlapping Y-axis cylinders and a cone (sleeve, taper, tube, collar, brake, two flanges), joined into one closed mesh. 53
- part coax_gun: pass, 4 tool rounds, 1855 tokens, 0.7 min. Implemented build_coax_gun with receiver block (bevelled box), cooling jacket, thin barrel, and flash hider — all cylinders/box along Y-axis, joined into one cl
- part carapace: pass, 4 tool rounds, 4821 tokens, 1.9 min. Implemented build_carapace: smooth beetle-like carapace shell via K.loft with 7 superellipse stations, two raised armour bands, a centre spine box, and a rounde
- part front_blade_left: pass, 4 tool rounds, 2258 tokens, 0.9 min. Implemented front_blade_left: curved ram blade profile via K.outline_smooth + K.profile, mounting block box at rear, and 6 bolt cylinders (3 per side). Lint cle
- part gun_sight: pass, 4 tool rounds, 3703 tokens, 1.4 min. gun_sight: armoured sight head with chamfered top front edge, visor hood, and side wings — 88 tris, all checks pass, lint clean.
- part hip_joint_front_left: pass, 4 tool rounds, 6995 tokens, 2.5 min. Implemented hip_joint_front_left with turntable base, hinge drum, end caps, and bolt ring — 392 tris, all checks pass.
- part upper_leg_front_left: pass, 4 tool rounds, 9261 tokens, 3.3 min. Implemented build_upper_leg_front_left: a lofted body with superellipse cross-sections (rounded-square), a raised ridge on the +Y face, and hydraulic cylinder/r
- part knee_joint_front_left: pass, 8 tool rounds, 5455 tokens, 2.0 min. Implemented knee_joint_front_left with drum body, raised end caps, bolt ring on +X cap, knuckle plate on top, and skid plate on bottom. 396 tris, checks pass.
- part lower_leg_front_left: pass, 4 tool rounds, 2023 tokens, 0.8 min. Implemented build_lower_leg_front_left as a lofted superellipse body with a raised ridge loft, side rod cylinder, and ankle collar cylinder. Checks pass: 936 tr
- part foot_front_left: pass, 6 tool rounds, 17986 tokens, 6.6 min. Implemented build_foot_front_left with a revolved domed pad, X-axis ankle cylinder, two cheek plates, a hooked claw profile, and two spur boxes - all joined int
- part hip_joint_rear_left: pass, 9 tool rounds, 2806 tokens, 1.8 min. Implemented build_hip_joint_rear_left by reusing the same geometry as build_hip_joint_front_left (yaw turntable cylinder, hinge drum cylinder, two end caps, bol
- part upper_leg_rear_left: pass, 6 tool rounds, 1833 tokens, 1.4 min. Implemented build_upper_leg_rear_left using the same blueprint as upper_leg_front_left - a lofted bone-like armoured form with rounded-square cross-sections, a 
- part knee_joint_rear_left: pass, 11 tool rounds, 4520 tokens, 2.5 min. Implemented build_knee_joint_rear_left following the knee_joint_front_left pattern: main drum cylinder (segments=14), two raised end caps, bolt ring on +X cap, 
- part lower_leg_rear_left: pass, 8 tool rounds, 2405 tokens, 2.1 min. Implemented build_lower_leg_rear_left by reusing the proven build_lower_leg_front_left pattern, using bp["id"] for the object name. All checks pass: 936 tris, c
- part foot_rear_left: pass, 4 tool rounds, 1951 tokens, 0.8 min. Implemented build_foot_rear_left using the same geometry as foot_front_left (identical contracts). Passes all checks: 792 tris, closed manifold, correct boundin
- assembly *: pass, 9 tool rounds, 4005 tokens, 1.8 min. Assembly complete. All 25 parts pass individual checks and assembly checks (18700 tris). The spider mech has: low rounded carapace body, sensor face with eye, d
- part chassis_frame: pass, 12 tool rounds, 5187 tokens, 2.2 min. Implemented chassis_frame: trapezoidal body profile (wider at top), flat skid plate underneath, four hip mount blocks on side faces, and two side rails. Removed
- part carapace: pass, 5 tool rounds, 2524 tokens, 1.7 min. Implemented build_carapace: a beetle-like armour shell built from a superellipse-lofted body with two raised bands, a centre spine box, and a rounded hatch prof
- assembly *: pass, 2 tool rounds, 1412 tokens, 0.7 min. Assembled spider mech prototype completed successfully. 25 parts, 18,604 tris. All assembly checks passed. The render shows: blue carapace body with yellow sens

## Export

- LOD tris: {'LOD0': 18586, 'LOD1': 9292, 'LOD2': 4642} (budget 20000)
- body: 3440 tris, [1.27, 4.093, 1.425] m, pivot [0, 0, 1.1], materials ['frame_dark', 'armor_tan', 'sensor_red']
- turret: 408 tris, [0.7, 0.7, 0.24] m, pivot [0, 0.35, 1.59], materials ['frame_dark']
- gun: 1474 tris, [0.8, 3.95, 0.74] m, pivot [0, 0.35, 2.05], materials ['gun_grey', 'frame_dark']
- upper_leg_front_l: 1192 tris, [1.134, 1.001, 1.172] m, pivot [0.55, -0.72, 1.1], materials ['frame_dark', 'armor_tan']
- upper_leg_front_r: 1192 tris, [1.134, 1.001, 1.172] m, pivot [-0.55, -0.72, 1.1], materials ['frame_dark', 'armor_tan']
- lower_leg_front_l: 1332 tris, [1.257, 1.1, 1.905] m, pivot [1.3926, -1.4271, 2.0], materials ['frame_dark', 'armor_tan']
- lower_leg_front_r: 1332 tris, [1.257, 1.1, 1.905] m, pivot [-1.3926, -1.4271, 2.0], materials ['frame_dark', 'armor_tan']
- foot_front_l: 792 tris, [0.454, 0.446, 0.38] m, pivot [2.3885, -2.2627, 0.29], materials ['frame_dark']
- foot_front_r: 792 tris, [0.454, 0.446, 0.38] m, pivot [-2.3885, -2.2627, 0.29], materials ['frame_dark']
- upper_leg_rear_l: 1192 tris, [1.134, 1.001, 1.172] m, pivot [0.55, 0.72, 1.1], materials ['frame_dark', 'armor_tan']
- upper_leg_rear_r: 1192 tris, [1.134, 1.001, 1.172] m, pivot [-0.55, 0.72, 1.1], materials ['frame_dark', 'armor_tan']
- lower_leg_rear_l: 1332 tris, [1.257, 1.1, 1.905] m, pivot [1.3926, 1.4271, 2.0], materials ['frame_dark', 'armor_tan']
- lower_leg_rear_r: 1332 tris, [1.257, 1.1, 1.905] m, pivot [-1.3926, 1.4271, 2.0], materials ['frame_dark', 'armor_tan']
- foot_rear_l: 792 tris, [0.454, 0.446, 0.38] m, pivot [2.3885, 2.2627, 0.29], materials ['frame_dark']
- foot_rear_r: 792 tris, [0.454, 0.446, 0.38] m, pivot [-2.3885, 2.2627, 0.29], materials ['frame_dark']
- collision hulls 15, sockets ['SOCKET_muzzle', 'SOCKET_coax_muzzle', 'SOCKET_sight', 'SOCKET_sensor_eye'], components 3
- files: SM_spider_mech.fbx (785.7 KB), CMP_spider_mech.fbx (19.2 KB), SM_spider_mech_LOD1.fbx (399.6 KB), SM_spider_mech_LOD2.fbx (244.4 KB), spider_mech.glb (736.6 KB), spider_mech.blend (466.5 KB)

## Local model totals

- 28 sessions, 175 tool rounds, 142722 output tokens, 61.3 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
