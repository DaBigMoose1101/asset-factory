# Report: mbt_heavy (002-mbt-heavy)

Category: ground_vehicle. Style: grounded near-future military, heavy angular composite armour, readable silhouette, mid-high poly detail

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| hull_lower | visual | qwen | pass | 1 |
| hull_upper | visual | claude-fallback | pass | 1 |
| engine_grille | visual | qwen | pass | 1 |
| rear_exhaust | visual | qwen | pass | 1 |
| tow_hook | visual | qwen | pass | 1 |
| headlight_left | visual | qwen | pass | 1 |
| driver_hatch | visual | qwen | pass | 1 |
| side_skirt_left | visual | qwen | pass | 1 |
| toolbox_left | visual | qwen | pass | 1 |
| track_left | visual | claude-fallback | pass | 1 |
| road_wheel_left | visual | claude-fallback | pass | 1 |
| drive_sprocket_left | visual | claude-fallback | pass | 1 |
| idler_wheel_left | visual | qwen | pass | 1 |
| turret_body | visual | qwen | pass | 1 |
| turret_cheek_left | visual | qwen | pass | 1 |
| turret_bustle | visual | qwen | pass | 1 |
| commander_cupola | visual | qwen | pass | 1 |
| commander_sight | visual | qwen | pass | 1 |
| gunner_sight | visual | qwen | pass | 2 |
| loader_hatch | visual | qwen | pass | 1 |
| roof_mg | visual | qwen | pass | 1 |
| smoke_launcher_left | visual | claude-fallback | pass | 1 |
| stowage_box_left | visual | qwen | pass | 1 |
| sensor_mast | visual | qwen | pass | 1 |
| antenna | visual | qwen | pass | 1 |
| gun_mantlet | visual | qwen | pass | 1 |
| gun_barrel | visual | qwen | pass | 1 |
| engine | component | auto | pass | 0 |
| fuel_tank_left | component | auto | pass | 0 |
| driver_seat | component | auto | pass | 0 |
| ammo_rack | component | auto | pass | 0 |
| crew_gunner | component | auto | pass | 0 |
| crew_commander | component | auto | pass | 0 |
| crew_loader | component | auto | pass | 0 |

## Qwen sessions

- part hull_lower: pass, 4 tool rounds, 1547 tokens, 0.6 min. Implemented hull_lower as a K.profile side-extrusion with the specified trapezoidal outline (wider at top, narrower at bottom, steeper front slope), plus K.beve
- part hull_upper: out_of_steps, 14 tool rounds, 23548 tokens, 9.6 min. stopped after 14 tool rounds
- part engine_grille: pass, 8 tool rounds, 19537 tokens, 7.6 min. Implemented engine_grille with a thin base plate, raised rim bars (non-overlapping to avoid degenerate faces), and 8 tilted louvre slats via K.join — 156 tris, 
- part rear_exhaust: pass, 4 tool rounds, 13596 tokens, 5.2 min. Implemented rear_exhaust as a wide exhaust grille: a bevelled frame box with a recessed pocket on the rear (+Y) face, filled with 6 tilted horizontal louvres un
- part tow_hook: pass, 4 tool rounds, 3657 tokens, 1.3 min. Implemented tow_hook as a mounting plate (bevelled box on +Y) unioned with a pierced lug (box with X-axis cylindrical hole toward -Y). Checks pass: 112 tris, cl
- part headlight_left: pass, 4 tool rounds, 3304 tokens, 1.2 min. headlight_left: box housing with cylindrical lens recess and two guard bars above/below — 132 tris, all checks pass.
- part driver_hatch: pass, 4 tool rounds, 11660 tokens, 4.2 min. Driver hatch built with base plate (bevelled box), round hatch lid (cylinder), and three wedge periscopes (profiles) unioned together. 174 tris, closed manifold
- part side_skirt_left: pass, 4 tool rounds, 14146 tokens, 5.1 min. Implemented side_skirt_left: six bevel-edged armour panels with 0.03m gaps, top mounting rail, front-lower corner chamfer via boolean difference, and 12 bolt he
- part toolbox_left: pass, 8 tool rounds, 3892 tokens, 1.5 min. Implemented toolbox_left as a deck toolbox with body, overhanging bevelled lid, and two latches on the +X face. 92 tris (under 200 budget), lint clean, checks p
- part track_left: out_of_steps, 14 tool rounds, 41096 tokens, 18.2 min. stopped after 14 tool rounds
- part road_wheel_left: out_of_steps, 14 tool rounds, 27274 tokens, 10.6 min. stopped after 14 tool rounds
- part drive_sprocket_left: out_of_steps, 14 tool rounds, 18776 tokens, 8.4 min. stopped after 14 tool rounds
- part idler_wheel_left: pass, 8 tool rounds, 4892 tokens, 1.8 min. Implemented idler_wheel_left: a disc cylinder with 6 lightening holes (boolean), a rim lip on the outer face, and a central hub. 444 tris, all checks pass.
- part turret_body: pass, 4 tool rounds, 1533 tokens, 0.6 min. Implemented build_turret_body: profile extrusion with chamfered front corners, Z-axis taper (0.85), boolean front-face slope cut, and edge bevel. Checks pass: 7
- part turret_cheek_left: pass, 4 tool rounds, 5050 tokens, 1.8 min. Built turret_cheek_left as a tapered arrowhead profile (K.profile + K.taper + K.bevel_edges) with three UNION bolt heads on top; passes all checks at 44 tris.
- part turret_bustle: pass, 6 tool rounds, 28311 tokens, 10.9 min. Implemented build_turret_bustle: profile with chamfered rear-lower edge, tapered sides (factor 0.92), three blow-out panel recesses via boolean, and beveled edg
- part commander_cupola: pass, 4 tool rounds, 3800 tokens, 1.4 min. Implemented commander_cupola with a base ring (cylinder), 8 vision blocks (ring_array of boxes), hatch lid, hinge, and handle — all boolean-unioned into one mes
- part commander_sight: pass, 4 tool rounds, 1820 tokens, 0.7 min. commander_sight: cylindrical pedestal + bevelled boxy head with recessed front window and visor, 124 tris, all checks pass.
- part gunner_sight: pass, 6 tool rounds, 2985 tokens, 1.1 min. gunner_sight: bevelled box body with recessed window cut via boolean and tilted armour hood unioned on top — 76 tris, checks pass.
- part loader_hatch: pass, 6 tool rounds, 7480 tokens, 2.7 min. loader_hatch: flat ring body (tube) with filled floor, raised lid cylinder, hinge block on left, and handle on right. Closed manifold mesh at 216 tris, bbox wit
- part roof_mg: pass, 6 tool rounds, 16915 tokens, 6.3 min. Built roof_mg pintle-mounted machine gun with post, cradle, receiver, barrel with flash hider, ammo box (left), case bag (right), spade grips (back), and rear s
- part smoke_launcher_left: stalled, 2 tool rounds, 47091 tokens, 18.4 min. no tool call (length)
- part stowage_box_left: pass, 4 tool rounds, 1706 tokens, 0.7 min. Implemented stowage_box_left with body, overhanging bevelled lid, three vertical ribs, and two latches on the +X face. All checks pass: 116 tris, closed manifol
- part sensor_mast: pass, 8 tool rounds, 8659 tokens, 3.1 min. sensor_mast: round base cylinder, thin pole cylinder, and cross vane (two perpendicular boxes) boolean-unioned together. 118 tris, within 120 budget.
- part antenna: pass, 4 tool rounds, 2694 tokens, 1.0 min. Implemented build_antenna: a round base cylinder (radius=0.04, depth=0.1), spring section cylinder (radius=0.02, depth=0.09), and tapering whip cone (radius 0.0
- part gun_mantlet: pass, 4 tool rounds, 5500 tokens, 2.0 min. gun_mantlet: bevelled body box (0.8×0.4×0.6) moved +0.05Y, UNION barrel collar cylinder (r=0.2) at front face, DIFFERENCE coax port hole (r=0.03) offset +0.28X 
- part gun_barrel: pass, 8 tool rounds, 20716 tokens, 7.6 min. Implemented gun_barrel: tapered tube with bore, muzzle collar, fume extractor, 5 thermal sleeve bands, and muzzle reference sensor. Boolean applied before join 

## Export

- LOD tris: {'LOD0': 13469, 'LOD1': 6734, 'LOD2': 3364} (budget 20000)
- hull: 10077 tris, [3.9, 7.9, 2.03] m, pivot [0, 0, 0], materials ['armor_sand', 'armor_sand_dark', 'gun_steel', 'track_steel']
- turret: 2580 tris, [3.35, 5.079, 1.7] m, pivot [0, 0.3, 1.75], materials ['armor_sand', 'gun_steel', 'armor_sand_dark']
- gun: 812 tris, [0.8, 5.65, 0.6] m, pivot [0, -1.5, 2.1], materials ['gun_steel']
- collision hulls 3, sockets ['SOCKET_muzzle', 'SOCKET_commander_view', 'SOCKET_gunner_view', 'SOCKET_roof_mg_muzzle', 'SOCKET_exhaust'], components 8
- files: SM_mbt_heavy.fbx (386.4 KB), CMP_mbt_heavy.fbx (30.6 KB), SM_mbt_heavy_LOD1.fbx (250.1 KB), SM_mbt_heavy_LOD2.fbx (151.9 KB), mbt_heavy.glb (742.7 KB), mbt_heavy.blend (410.4 KB)

## Local model totals

- 27 sessions, 174 tool rounds, 341185 output tokens, 133.7 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
