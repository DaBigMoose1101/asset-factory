Job folder: 001-lt-scout. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette
Description: Light scout tank, faction 1: low angular hull on two track runs, small flat turret set back of centre, long thin gun overhanging the nose by about 1.8 m.

Parts:
- hull_lower: Lower hull tub between the tracks, a side-profile extrusion across the full width.
- hull_upper: Low upper hull deck overhanging the tracks, with a long shallow glacis.
- track_left: One track run seen from the side: stadium-shaped belt (drive sprocket front, idler rear) with five road wheels showing on the outer face.
- turret: Small flat faceted turret, wider at the base than the roof, pointed wedge front.
- gun_mantlet: Compact gun mantlet block with bevelled front edges and a round barrel socket.
- gun_barrel: Long thin gun barrel along Y, muzzle toward -Y.
- commander_hatch: 

Every part passes its own checks. Now assemble the asset and check it as a whole:
1. Call assemble. It builds all parts in Blender, saves assembled.blend, runs the assembly checks and shows you a render sheet with one colour per part.
2. Compare the sheet with the description. Fix clear problems inside these parts' functions: hull_lower, hull_upper, track_left, turret, gun_mantlet, gun_barrel. Re-run run_checks for any part you change, then assemble again.
3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong size or in the wrong place, or an assembly check fails because of placement, call give_up with 'blueprint: <what to change>'.
4. Call finish when it looks right and every check passes. Do not polish: this is a prototype.