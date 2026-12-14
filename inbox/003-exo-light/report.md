# Report: exo_light (003-exo-light)

Category: mech. Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| pelvis_block | visual | qwen | pass | 2 |
| hip_joint_left | visual | qwen | pass | 1 |
| thigh_left | visual | qwen | pass | 1 |
| knee_joint_left | visual | qwen | pass | 1 |
| shin_left | visual | qwen | pass | 1 |
| ankle_joint_left | visual | qwen | pass | 1 |
| metatarsal_left | visual | qwen | pass | 1 |
| foot_left | visual | claude-fallback | pass | 1 |
| torso_frame | visual | qwen | pass | 1 |
| power_pack | visual | qwen | pass | 1 |
| cockpit_cage | visual | qwen | pass | 1 |
| seat | visual | qwen | pass | 1 |
| pilot | visual | qwen | pass | 1 |
| control_bar | visual | qwen | pass | 1 |
| sensor_head | visual | qwen | pass | 1 |
| shoulder_left | visual | qwen | pass | 1 |
| upper_arm_left | visual | qwen | pass | 1 |
| elbow_joint_left | visual | qwen | pass | 1 |
| forearm_left | visual | qwen | pass | 1 |
| hand_left | visual | qwen | pass | 1 |
| launcher_mount | visual | qwen | pass | 1 |
| launcher_pod | visual | qwen | pass | 1 |
| power_cell | component | auto | pass | 0 |
| launcher_ammo | component | auto | pass | 0 |

## Qwen sessions

- part pelvis_block: pass, 8 tool rounds, 9606 tokens, 4.8 min. Built pelvis_block: profile body (narrower at bottom), front bolted armour plate with 4 hex bolts, and two side axle bosses. 236 tris, all checks pass.
- part hip_joint_left: pass, 4 tool rounds, 3021 tokens, 1.1 min. Implemented hip_joint_left as a drum cylinder (radius 0.15, along X) with a smaller raised cap and 6 bolts in a ring on the +X face, unioned into one closed mes
- part thigh_left: pass, 4 tool rounds, 12619 tokens, 4.5 min. Implemented build_thigh_left: tapered box strut (factor 1.2 along Z), front bevelled armour plate, and back piston rod+sleeve — all UNION'd into a single closed
- part knee_joint_left: pass, 11 tool rounds, 9399 tokens, 3.4 min. knee_joint_left: cylindrical drum with bevelled knee cap plate on front (-Y), top/bottom housings, 4 bolts, and actuator rib — 188 tris, all checks pass.
- part shin_left: pass, 4 tool rounds, 5212 tokens, 1.9 min. Implemented shin_left: central bevelled strut with a front shin guard plate, rear piston rod+sleeve assembly, and two connecting brackets. 280 tris, bbox matche
- part ankle_joint_left: pass, 4 tool rounds, 6761 tokens, 2.4 min. Implemented ankle_joint_left: main drum cylinder (r=0.1, depth=0.18) shifted to x=-0.02, unioned with a smaller cap cylinder (r=0.07, depth=0.04) at x=0.09, and
- part metatarsal_left: pass, 5 tool rounds, 12010 tokens, 4.5 min. Implemented build_metatarsal_left as a bevelled box strut with a front armour plate, damper rod, and three spring coil tubes on the back face. Checks pass: 244 
- part foot_left: out_of_steps, 14 tool rounds, 39198 tokens, 15.5 min. stopped after 14 tool rounds
- part torso_frame: pass, 4 tool rounds, 13449 tokens, 5.2 min. Implemented torso_frame with back plate, two vertical side rails with lightening holes, and a shoulder yoke. Lint clean, checks pass at 496 tris.
- part power_pack: pass, 4 tool rounds, 13418 tokens, 4.8 min. Implemented power_pack: a box with bevelled rear edges, two vent grilles with slats on the rear face, and two exhaust stacks on top. Lint clean, checks pass at 
- part cockpit_cage: pass, 4 tool rounds, 2028 tokens, 0.8 min. cockpit_cage built as an open tubular roll cage with floor plate, footrest, four corner posts, roof frame (X and Y bars), top spine bar, and waist rails — 332 t
- part seat: pass, 4 tool rounds, 2251 tokens, 0.9 min. Built the mech pilot seat with seat pan, tall backrest, headrest with stem, and two side bolsters — 184 tris, all checks pass.
- part pilot: pass, 6 tool rounds, 19379 tokens, 7.7 min. Implemented build_pilot: seated pilot figure with helmet (sphere), visor, torso, neck, pelvis, upper arms (rotated cylinders), forearms, hands, thighs, shins, a
- part control_bar: pass, 4 tool rounds, 5851 tokens, 2.1 min. Implemented control_bar with a horizontal round bar, two side brackets, two upright grip cylinders, and grip buttons — all united via boolean UNION. 196 tris, c
- part sensor_head: pass, 14 tool rounds, 15046 tokens, 5.8 min. Implemented sensor_head: bevelled box body with two lens recesses (cut via boolean DIFFERENCE with cylinders), bezel rings (solid disc UNION + inner cut DIFFERE
- part shoulder_left: pass, 7 tool rounds, 2642 tokens, 1.6 min. shoulder_left: Armour shell built from K.profile with the specified sloping outline, bevelled edges, joint drum cylinder underneath (UNION), and edge lip box (U
- part upper_arm_left: pass, 11 tool rounds, 2378 tokens, 2.7 min. Implemented build_upper_arm_left: box strut (0.12×0.14×0.5m) with bolted armour plate on +X face (4 bolts) and inner cable conduit on -X face. 240 tris, checks 
- part elbow_joint_left: pass, 4 tool rounds, 1650 tokens, 0.6 min. Implemented build_elbow_joint_left: a main drum cylinder (radius=0.09, depth=0.20) with two bolted cap cylinders (radius=0.06, depth=0.02) at each end, unioned 
- part forearm_left: pass, 4 tool rounds, 2931 tokens, 1.1 min. forearm_left implemented: tapered armored body with wrist cuff, outer plate on +X face, and inner piston assembly on -X face. 156 tris, all checks pass.
- part hand_left: pass, 6 tool rounds, 7384 tokens, 2.6 min. Implemented hand_left as a three-fingered mechanical claw with rounded wrist cuff, palm block, two jointed fingers (with curled tips), and opposed thumb. Used K
- part launcher_mount: pass, 4 tool rounds, 3014 tokens, 1.1 min. Implemented launcher_mount as a bevelled rectangular base (0.2×0.25×0.05) with a cylindrical turntable (r=0.09, depth=0.075) on top, joined into a single closed
- part launcher_pod: pass, 4 tool rounds, 2597 tokens, 1.0 min. Implemented launcher_pod: bevelled box body with 2×3 grid of tube openings on front face, side rail on -X face, and two exhaust ports on rear face. 450 tris, al
- assembly *: stalled, 3 tool rounds, 36334 tokens, 14.4 min. no tool call (length)

## Assembly hand-off

- stalled: no tool call (length)

## Export

- LOD tris: {'LOD0': 7898, 'LOD1': 3948, 'LOD2': 1968} (budget 15000)
- pelvis: 236 tris, [0.7, 0.4, 0.3] m, pivot [0, 0.1, 1.45], materials ['frame_dark']
- thigh_l: 444 tris, [0.239, 0.537, 0.766] m, pivot [0.42, 0.1, 1.42], materials ['frame_dark', 'armor_grey']
- thigh_r: 444 tris, [0.239, 0.537, 0.766] m, pivot [-0.42, 0.1, 1.42], materials ['frame_dark', 'armor_grey']
- shin_l: 468 tris, [0.28, 0.533, 0.667] m, pivot [0.42, -0.2, 0.85], materials ['frame_dark', 'armor_grey']
- shin_r: 468 tris, [0.28, 0.533, 0.667] m, pivot [-0.42, -0.2, 0.85], materials ['frame_dark', 'armor_grey']
- foot_l: 448 tris, [0.339, 0.733, 0.45] m, pivot [0.42, 0.15, 0.35], materials ['frame_dark', 'armor_grey']
- foot_r: 448 tris, [0.339, 0.733, 0.45] m, pivot [-0.42, 0.15, 0.35], materials ['frame_dark', 'armor_grey']
- torso: 2012 tris, [0.95, 1.625, 1.342] m, pivot [0, 0.25, 1.55], materials ['frame_dark', 'armor_grey', 'accent_orange']
- pilot: 632 tris, [0.52, 0.645, 1.15] m, pivot [0, -0.35, 1.6], materials ['pilot_suit']
- upper_arm_l: 360 tris, [0.32, 0.42, 0.748] m, pivot [0.5, 0.25, 2.2], materials ['armor_grey', 'frame_dark']
- upper_arm_r: 360 tris, [0.32, 0.42, 0.748] m, pivot [-0.5, 0.25, 2.2], materials ['armor_grey', 'frame_dark']
- forearm_l: 512 tris, [0.24, 0.765, 0.42] m, pivot [0.58, 0.25, 1.6], materials ['frame_dark', 'armor_grey']
- forearm_r: 512 tris, [0.24, 0.765, 0.42] m, pivot [-0.58, 0.25, 1.6], materials ['frame_dark', 'armor_grey']
- launcher: 554 tris, [0.38, 0.7, 0.34] m, pivot [-0.55, 0.3, 2.3], materials ['frame_dark', 'accent_orange']
- collision hulls 14, sockets ['SOCKET_launcher_muzzle', 'SOCKET_pilot_eye', 'SOCKET_hand_l', 'SOCKET_hand_r', 'SOCKET_exhaust_l', 'SOCKET_exhaust_r'], components 2
- files: SM_exo_light.fbx (346.1 KB), CMP_exo_light.fbx (16.9 KB), SM_exo_light_LOD1.fbx (207.2 KB), SM_exo_light_LOD2.fbx (134.9 KB), exo_light.glb (472.6 KB), exo_light.blend (288.5 KB)

## Local model totals

- 23 sessions, 137 tool rounds, 228178 output tokens, 90.5 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
