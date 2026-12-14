Job folder: 005-fighter-light. Asset: fighter_light (spaceship). Style: grounded near-future military spacecraft, faceted armour panels, readable silhouette, mid-high poly detail
Description: Single-seat interceptor, 14 m long, nose toward -Y: chiselled faceted nose with a faceted canopy, hexagonal mid fuselage with a dorsal spine, forward-swept wings (tips ahead of the roots) with wingtip cannons and underwing missiles, two engine nacelles beside a tapered tail section with canted fins, and a ball chin turret with twin guns under the nose.

Parts:
- fuselage_front: Chiselled nose section: the intersection of a side profile (nose point low, top rising to the cockpit, chin sloping down) and a plan profile (pointed nose widen
- fuselage_mid: Mid fuselage: hexagonal cross-section extruded along Y with chamfered corners, slightly narrower at the rear, two panel grooves around it.
- tail_section: Tail section between the engines: tapers in height and width toward the rear (+Y), with a slot vent in its rear face.
- canopy: Faceted canopy: intersection of a side profile (sloped windscreen, flat top, sloped rear) and a front arch profile.
- dorsal_spine: Dorsal spine behind the canopy: low wedge-ended fairing with a half-sunk sensor dome near the front and a thin antenna blade near the rear.
- rcs_block: Reaction-control thruster block: bevelled cube with a small round nozzle recess on its outer (+X) face, its top and its front (-Y) face.
- engine_left: Engine nacelle along Y: round body with a recessed intake and intake spike at the front (-Y), two raised bands, and a mounting pylon on its inner (-X) side.
- engine_nozzle_left: Flared exhaust nozzle along Y: hollow cone widening toward the rear (+Y), eight ribs around the outside, an exhaust plate inside.
- vertical_fin_left: Swept tail fin built upright (the blueprint cants it outward): thin plate with a swept leading edge and a small tip light.
- wing_left: Forward-swept wing: plan outline with the tip chord ahead of the root chord, thickness tapering from root to tip, a control-surface groove along the trailing ed
- wingtip_cannon_left: Wingtip cannon along Y, muzzle toward -Y: rear housing, long barrel, three cooling rings and a muzzle sleeve.
- missile_pylon_left: Underwing pylon with one missile along Y: thin pylon blade on top, round missile body with a pointed nose toward -Y and four cross fins at the rear.
- chin_turret: Ball chin turret: sphere cut flat on top with a mounting ring, a gun embrasure slot on its front (-Y).
- chin_guns: Twin guns along Y, muzzles toward -Y: receiver block at the rear, two barrels side by side, muzzle sleeves.

Every part passes its own checks. Now assemble the asset and check it as a whole:
1. Call assemble. It builds all parts in Blender, saves assembled.blend, runs the assembly checks and shows you a render sheet with one colour per part.
2. Compare the sheet with the description. Fix clear problems inside these parts' functions: fuselage_front, fuselage_mid, tail_section, canopy, dorsal_spine, rcs_block, engine_left, engine_nozzle_left, vertical_fin_left, wing_left, missile_pylon_left, chin_turret, chin_guns. Re-run run_checks for any part you change, then assemble again.
3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong size or in the wrong place, or an assembly check fails because of placement, call give_up with 'blueprint: <what to change>'.
4. Call finish when it looks right and every check passes. Do not polish: this is a prototype.