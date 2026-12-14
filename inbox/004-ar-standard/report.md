# Report: ar_standard (004-ar-standard)

Category: small_arms. Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| receiver_body | visual | qwen | pass | 1 |
| handguard | visual | qwen | pass | 1 |
| barrel | visual | qwen | pass | 1 |
| top_rail | visual | qwen | pass | 1 |
| front_sight | visual | qwen | pass | 1 |
| rear_sight | visual | qwen | pass | 1 |
| pistol_grip | visual | qwen | pass | 1 |
| trigger_guard | visual | claude-fallback | pass | 1 |
| magazine | visual | qwen | pass | 1 |
| mag_well | visual | qwen | pass | 1 |
| charging_handle | visual | qwen | pass | 1 |
| butt_pad | visual | qwen | pass | 1 |

## Qwen sessions

- part receiver_body: pass, 4 tool rounds, 3030 tokens, 1.1 min. Built receiver_body: bullpup receiver shell with side-profile extrusion, magazine opening cut, top edge chamfers, ejection port, rear grip grooves, and selector
- part handguard: pass, 13 tool rounds, 22201 tokens, 8.9 min. Implemented handguard as a beveled box with a barrel channel cylinder cut, 10 vent slot booleans (5 per side) inset from the barrel channel, and 3 accessory slo
- part barrel: pass, 7 tool rounds, 7618 tokens, 3.5 min. Implemented build_barrel: a main barrel tube (radius 0.011, depth 0.05) unioned with a wider flash hider (radius 0.016, depth 0.05) at the -Y front end, with cr
- part top_rail: pass, 5 tool rounds, 14640 tokens, 5.5 min. Implemented build_top_rail: a Picatinny rail along Y with a dovetail profile (narrow base flaring to wide bevelled top) created via K.profile, with 25 evenly sp
- part front_sight: pass, 4 tool rounds, 1820 tokens, 0.7 min. Implemented front_sight: folding front iron sight with rail clamp base (beveled), two protective ears on sides, and thin center post — all UNIONed via boolean. 
- part rear_sight: pass, 6 tool rounds, 8160 tokens, 2.9 min. Implemented rear_sight: rail clamp base (beveled box), upright aperture plate, round peep hole (cylinder boolean), and two side guards — all joined into one clo
- part pistol_grip: pass, 4 tool rounds, 4285 tokens, 1.6 min. Implemented pistol_grip with K.profile for the main grip body (finger grooves + palm swell), K.box for the base cap with UNION boolean, K.bevel_edges for edge r
- part trigger_guard: stalled, 6 tool rounds, 52765 tokens, 20.5 min. no tool call (length)
- part magazine: pass, 4 tool rounds, 13546 tokens, 4.9 min. Implemented build_magazine: a straight box magazine with a bevelled body, 4 side ribs (2 per side), 4 witness holes on the +X side via boolean DIFFERENCE, and a
- part mag_well: pass, 6 tool rounds, 4563 tokens, 1.7 min. Implemented mag_well as a tapered rectangular ring collar with a boolean-cut magazine opening; wider at bottom for easier insertion, 96 tris, all checks pass.
- part charging_handle: pass, 6 tool rounds, 16674 tokens, 6.7 min. Implemented build_charging_handle: stem box on -X side, bevelled knob box on +X side, unioned together, with three groove cutouts on the knob's outer face for k
- part butt_pad: pass, 4 tool rounds, 2947 tokens, 1.1 min. butt_pad: rounded-rectangle rubber plate (bevel 0.008) with three horizontal grip ridges (UNION) on the rear face; 180 tris, closed mesh, outward normals, bbox 
- assembly *: stalled, 4 tool rounds, 37369 tokens, 14.6 min. no tool call (length)

## Assembly hand-off

- stalled: no tool call (length)

## Export

- LOD tris: {'LOD0': 2892, 'LOD1': 1446, 'LOD2': 720} (budget 7000)
- receiver: 2462 tris, [0.063, 0.823, 0.289] m, pivot [0, 0, 0], materials ['polymer_olive', 'polymer_black', 'metal_dark', 'rubber']
- magazine: 308 tris, [0.025, 0.075, 0.17] m, pivot [0, 0.11, 0.0], materials ['polymer_black']
- charging_handle: 108 tris, [0.03, 0.04, 0.02] m, pivot [0.045, -0.2, 0.075], materials ['metal_dark']
- collision hulls 3, sockets ['SOCKET_muzzle', 'SOCKET_grip_r', 'SOCKET_grip_l', 'SOCKET_sight', 'SOCKET_mag_attach', 'SOCKET_eject_port'], components 0
- files: SM_ar_standard.fbx (125.5 KB), SM_ar_standard_LOD1.fbx (74.5 KB), SM_ar_standard_LOD2.fbx (51.4 KB), ar_standard.glb (167.0 KB), ar_standard.blend (169.6 KB)

## Local model totals

- 13 sessions, 73 tool rounds, 189618 output tokens, 73.6 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
