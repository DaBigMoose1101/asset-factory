# Report: lt_scout (001-lt-scout)

Category: ground_vehicle. Style: grounded near-future military, chunky angular armour plates, readable silhouette

## Parts

| part | role | owner | status | sessions |
|---|---|---|---|---|
| hull_lower | visual | qwen | pass | 2 |
| hull_upper | visual | qwen | pass | 1 |
| track_left | visual | qwen | pass | 1 |
| turret | visual | qwen | pass | 1 |
| gun_mantlet | visual | qwen | pass | 1 |
| gun_barrel | visual | qwen | pass | 1 |
| commander_hatch | visual | auto | pass | 0 |
| engine | component | auto | pass | 0 |
| ammo_rack | component | auto | pass | 0 |
| driver_seat | component | auto | pass | 0 |

## Qwen sessions

- part hull_lower: pass, 4 tool rounds, 1685 tokens, 0.8 min. Implemented hull_lower as a side-profile extrusion with the specified trapezoidal outline (front plate ~40° slant, rear plate slight angle), beveled edges, 44 t
- part hull_upper: pass, 4 tool rounds, 10503 tokens, 4.1 min. hull_upper: implemented side profile with glacis slope, 45° chamfer cutters on both top side edges, and raised engine grille block at rear top. All checks pass 
- part track_left: pass, 5 tool rounds, 13733 tokens, 5.6 min. Implemented build_track_left: stadium-profile track belt (26-point outline extruded along X) with 5 road wheels unioned on the outer face via K.boolean. 422 tri
- part turret: pass, 4 tool rounds, 1793 tokens, 0.8 min. Implemented build_turret: K.profile with 10-point plan outline extruded along Z, tapered by 0.75 on Z axis, beveled edges at 0.015m, final fit check against bp[
- part gun_mantlet: pass, 4 tool rounds, 2383 tokens, 1.0 min. Implemented gun_mantlet as a bevelled box body (0.5×0.22×0.35 m, shifted y=0.04) with a cylindrical barrel collar (radius 0.09, depth 0.1, axis Y, centered at y
- part gun_barrel: pass, 4 tool rounds, 12226 tokens, 4.8 min. Implemented gun_barrel with main tube (radius 0.06, depth 3.6), fume extractor bulge (radius 0.08, 0.4m long at 1/3 from +Y), boxy muzzle brake (0.18×0.25×0.18 
- assembly *: pass, 5 tool rounds, 18764 tokens, 8.3 min. Assembly looks correct. All 10 parts assembled properly with correct relative positions. The light scout tank has the right silhouette: low angular hull on two 

## Export

- LOD tris: {'LOD0': 1744, 'LOD1': 872, 'LOD2': 434} (budget 10000)
- hull: 932 tris, [2.9, 5.8, 1.55] m, pivot [0, 0, 0], materials ['armor_olive', 'track_steel']
- turret: 176 tris, [1.688, 2.186, 0.58] m, pivot [0, 0.4, 1.55], materials ['armor_olive']
- gun: 636 tris, [0.5, 4.05, 0.35] m, pivot [0, -0.75, 1.8], materials ['gun_steel']
- collision hulls 3, sockets ['SOCKET_muzzle', 'SOCKET_commander_view'], components 3
- files: SM_lt_scout.fbx (85.0 KB), CMP_lt_scout.fbx (19.2 KB), SM_lt_scout_LOD1.fbx (52.9 KB), SM_lt_scout_LOD2.fbx (39.1 KB), lt_scout.glb (80.9 KB), lt_scout.blend (137.8 KB)

## Local model totals

- 7 sessions, 30 tool rounds, 61087 output tokens, 25.3 min

Images: sheet.png (materials), sheet_parts.png (one colour per part). Scene: assembled.blend. Exports: export/.
