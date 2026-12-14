Job folder: lt_scout_rework. Asset: lt_scout (ground_vehicle). Style: grounded near-future military, chunky angular armour plates, readable silhouette, mid-poly detail pass
Description: Light scout tank, faction 1: low angular hull on two open track loops with road wheels, sprocket and idler, side skirts over the upper track run, small flat turret set back of centre with cupola, sight, smoke launchers and a rear stowage bin, long thin gun with thermal sleeve bands overhanging the nose by about 1.8 m.

Parts:
- hull_lower: Lower hull tub between the tracks, a side-profile extrusion across the full width.
- hull_upper: Low upper hull deck overhanging the tracks, long shallow glacis, chamfered top side edges.
- engine_grille: Engine deck grille: thin base plate, raised rim and a row of tilted louvre slats.
- exhaust_left: Exhaust box on the rear plate with three horizontal slots on its rear (+Y) face.
- tow_hook: Tow eye: mounting plate on the +Y side and a pierced lug sticking out toward -Y.
- side_skirt_left: Side skirt hanging over the upper track run: top mounting rail and four armour panels with small gaps.
- headlight_left: Headlight housing on the glacis: box with a recessed round lens on its front (-Y) face and two guard bars.
- toolbox_left: Deck toolbox: body with an overhanging lid and two latches on its outer (+X) face.
- driver_hatch: Driver hatch: base plate, round hatch lid and two wedge periscopes at the front edge.
- track_left: Open track loop seen from the side: stadium-shaped belt with a through hole, grouser bars on the top and bottom runs.
- road_wheel_left: Road wheel turning about X: disc with a dished outer face, a hub through it and six bolts in the dish.
- drive_sprocket_left: Front drive sprocket turning about X: disc with twelve teeth around the rim and a hub.
- idler_wheel_left: Rear idler wheel turning about X: disc with five round lightening holes and a hub.
- turret: Small flat faceted turret, wider at the base than the roof, pointed wedge front, narrower rear bustle.
- commander_cupola: Commander cupola: short round ring with six vision blocks around it, round hatch lid with a handle on top.
- gunner_sight: Gunner sight housing: box with a sloped top-front edge and a recessed window on its front (-Y) face.
- smoke_launcher_left: Smoke grenade launcher: three short open tubes side by side, pointing forward (-Y) and up 30 degrees, on a mounting block.
- stowage_bin: Open-top stowage basket on the turret rear with ribs on its back face and a rolled tarp inside.
- antenna: Radio antenna: round base, short spring section and a thin tapering whip.
- gun_mantlet: Compact gun mantlet block with bevelled edges, a round barrel collar and a coaxial gun port on its front (-Y) face.
- gun_barrel: Long thin gun barrel along Y, muzzle toward -Y: tube, thermal sleeve bands, fume extractor bulge, boxy muzzle brake, hollow bore.

Every part passes its own checks. Now assemble the asset and check it as a whole:
1. Call assemble. It builds all parts in Blender, saves assembled.blend, runs the assembly checks and shows you a render sheet with one colour per part.
2. Compare the sheet with the description. Fix clear problems inside these parts' functions: hull_lower, hull_upper, engine_grille, exhaust_left, tow_hook, side_skirt_left, toolbox_left, driver_hatch, track_left, road_wheel_left, drive_sprocket_left, idler_wheel_left, turret, commander_cupola, gunner_sight, stowage_bin, antenna, gun_mantlet, gun_barrel. Re-run run_checks for any part you change, then assemble again.
3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong size or in the wrong place, or an assembly check fails because of placement, call give_up with 'blueprint: <what to change>'.
4. Call finish when it looks right and every check passes. Do not polish: this is a prototype.