Job folder: 004-ar-standard. Asset: ar_standard (small_arms). Style: grounded near-future military firearm, polymer furniture over a steel core, crisp machined edges, mid-high poly detail
Description: Standard bullpup assault rifle, faction 1, about 0.82 m long, muzzle toward -Y: pistol grip and trigger ahead of a straight box magazine, long receiver shell running back to the butt, ventilated handguard and short barrel at the front, picatinny rail along the whole top with folding iron sights.

Parts:
- receiver_body: Bullpup receiver shell, a side-profile extrusion: slim front over the trigger, deeper stock section at the rear, ejection port on the right (-X) side behind the
- handguard: Handguard around the barrel ahead of the receiver: rounded-square tube shape, a row of vent slots on each side, accessory slots underneath.
- barrel: Exposed barrel end along Y with a slotted flash hider at the -Y end and a hollow bore.
- top_rail: Picatinny rail along Y: flat base, dovetail top with bevelled sides, evenly spaced cross slots.
- front_sight: Folding front iron sight: rail clamp base, two protective ears and a thin centre post.
- rear_sight: Folding rear iron sight: rail clamp base and an upright aperture plate with a round peep hole and side guards.
- pistol_grip: Pistol grip built upright along Z (the blueprint rakes it back): rounded grip with three finger grooves on its front (-Y) face, a palm swell at the back, a flat
- trigger_guard: Trigger guard loop under the receiver ahead of the grip, with a curved trigger blade inside the loop.
- magazine: Straight box magazine: tall box with rounded front and back edges, two vertical ribs on each side, a row of witness holes on the left (+X) side, a wider base pl
- mag_well: Flared magazine well collar under the receiver: rectangular ring around the magazine opening, flaring wider toward the bottom.
- charging_handle: Side charging handle sticking out of the left (+X) side: short stem and a knurled-looking knob with three grooves.
- butt_pad: Rubber butt pad on the rear (+Y) end of the stock: rounded-rectangle plate with three horizontal grip ridges on its rear face.

Every part passes its own checks. Now assemble the asset and check it as a whole:
1. Call assemble. It builds all parts in Blender, saves assembled.blend, runs the assembly checks and shows you a render sheet with one colour per part.
2. Compare the sheet with the description. Fix clear problems inside these parts' functions: receiver_body, handguard, barrel, top_rail, front_sight, rear_sight, pistol_grip, magazine, mag_well, charging_handle, butt_pad. Re-run run_checks for any part you change, then assemble again.
3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong size or in the wrong place, or an assembly check fails because of placement, call give_up with 'blueprint: <what to change>'.
4. Call finish when it looks right and every check passes. Do not polish: this is a prototype.