# Report: railgun (006-railgun)

Category: small_arms. Style: grounded near-future energy weapon, blocky machined housings, exposed copper rails, mid-high poly detail

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| receiver_block | visual | qwen | pass | 1 |
| rail_assembly | visual | qwen | pass | 1 |
| muzzle_block | visual | qwen | pass | 1 |
| capacitor_bank | visual | qwen | pass | 1 |
| top_rail | visual | qwen | pass | 1 |
| scope_mount | visual | qwen | pass | 1 |
| scope | visual | qwen | pass | 1 |
| stock | visual | claude-fallback | pass | 1 |
| butt_pad | visual | qwen | pass | 1 |
| pistol_grip | visual | qwen | pass | 1 |
| trigger_guard | visual | qwen | pass | 1 |
| magazine | visual | qwen | pass | 1 |
| mag_well | visual | qwen | pass | 1 |
| power_cell | visual | qwen | pass | 1 |

## Qwen sessions

- part receiver_block: pass, 4 tool rounds, 5621 tokens, 2.0 min. receiver_block: blocky rectangular receiver with chamfered corners, panel seam grooves, 4x3 heat vent grid on -X side, magazine opening underneath, and indicato
- part rail_assembly: pass, 4 tool rounds, 2925 tokens, 1.1 min. rail_assembly: twin copper rails with square bore gap, 8 insulator plates (4 per side) with lightening slots cut by boolean difference, all joined into one clos
- part muzzle_block: pass, 4 tool rounds, 2279 tokens, 0.9 min. muzzle_block: bevelled block with square bore through Y-axis and two vent slots on the front face. 108 tris, all checks pass.
- part capacitor_bank: pass, 4 tool rounds, 2902 tokens, 1.1 min. Implemented capacitor_bank as an open-sided tray (floor + two end caps) holding three Y-axis capacitor cylinders with terminal bands, all joined into one closed
- part top_rail: pass, 4 tool rounds, 3829 tokens, 1.4 min. Built the top_rail Picatinny rail: extruded a 10-point cross-section profile along Y with narrow base and bevelled top, then used boolean with an arrayed slot c
- part scope_mount: pass, 4 tool rounds, 9165 tokens, 3.3 min. Implemented scope_mount: rail clamp base (0.04×0.18×0.012 box) with two ring saddles (0.04×0.025×0.028 boxes) at y=±0.06, each with a cylindrical cradle cut (ra
- part scope: pass, 7 tool rounds, 11388 tokens, 4.1 min. Built the rifle scope part with main tube, objective/eyepiece bells, turret block, elevation knob, side knobs, and lens recesses. Fixed inside-out normals with 
- part stock: out_of_steps, 14 tool rounds, 12832 tokens, 5.1 min. stopped after 14 tool rounds
- part butt_pad: pass, 4 tool rounds, 1763 tokens, 0.7 min. butt_pad: rounded-rectangle rubber plate with beveled edges and three horizontal grip grooves on the rear face, 180 tris, all checks pass.
- part pistol_grip: pass, 4 tool rounds, 2936 tokens, 1.1 min. Implemented build_pistol_grip using a K.profile side outline (with 3 finger grooves and palm swell) extruded along X, unioned with a base cap box, beveled edges
- part trigger_guard: pass, 4 tool rounds, 2469 tokens, 0.9 min. Implemented trigger_guard: squared U-loop with mounting tabs and trigger blade, 64 tris, all checks pass.
- part magazine: pass, 4 tool rounds, 2761 tokens, 1.0 min. Implemented build_magazine: blocky slug magazine with chamfered vertical edges (4 diagonal boolean cuts), window slot on +X side, two front grip ribs, and a wid
- part mag_well: pass, 4 tool rounds, 4592 tokens, 1.7 min. Implemented build_mag_well: flared rectangular ring collar with hollow magazine opening and small release button on the +X side. 62 tris, all checks pass.
- part power_cell: pass, 4 tool rounds, 3120 tokens, 1.2 min. Implemented build_power_cell: rounded box body with bevel, glow strip groove via boolean DIFFERENCE on +X face, and raised latch via boolean UNION at rear +Y en

## Export

- LOD tris: {'LOD0': 3130, 'LOD1': 1564, 'LOD2': 780} (budget 8000)
- receiver: 2802 tris, [0.1, 1.365, 0.413] m, pivot [0, 0, 0], materials ['body_grey', 'rail_copper', 'polymer_black']
- magazine: 148 tris, [0.035, 0.09, 0.15] m, pivot [0, -0.14, -0.03], materials ['body_grey']
- power_cell: 180 tris, [0.03, 0.16, 0.06] m, pivot [0.045, 0.1, 0.06], materials ['accent_cyan']
- collision hulls 3, sockets ['SOCKET_muzzle', 'SOCKET_grip_r', 'SOCKET_grip_l', 'SOCKET_sight', 'SOCKET_mag_attach', 'SOCKET_eject_port'], components 0
- files: SM_railgun.fbx (122.9 KB), SM_railgun_LOD1.fbx (76.5 KB), SM_railgun_LOD2.fbx (52.4 KB), railgun.glb (174.9 KB), railgun.blend (172.1 KB)

## Local model totals

- 14 sessions, 69 tool rounds, 68582 output tokens, 25.4 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
