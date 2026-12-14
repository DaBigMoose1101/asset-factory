Job folder: 007-spider-mech. Asset: spider_mech (mech). Style: grounded near-future military hardware: sand-tan armour over dark frame and gun metal, slender insect legs, mid-high poly detail
Description: Four-legged spider walker about 2.4 m tall: a low rounded armoured crew body 2.3 m long with a dark sensor face and red eye, two ram blades under the nose, a turret on top carrying a long cannon with a coaxial gun, a box magazine on the right and a sight head, and four long two-segment legs splayed 40 deg to the front and rear with knees at 2 m and clawed round feet 2.4 m out.

Parts:
- chassis_frame: Belly chassis under the armour shell: long frame block, wider at the top than the bottom, a flat skid plate underneath, four hip mount blocks on its side faces.
- carapace: Upper armour shell over the crew cockpit (long enough for a seated human), one smooth curved form: a beetle-like carapace, low and narrow at the front (-Y), ful
- sensor_face: Dark sensor face under the shell's nose: a block whose front (-Y) face leans back toward the top, three horizontal grille slats on the front, and a round sensor
- sensor_eye: Red optical lens sitting in the sensor socket: short cylinder along Y with a flattened dome on its front (-Y).
- rear_deck: Power-pack housing at the back of the body: bevelled box, a row of seven vertical cooling fins on its back (+Y) face, two short exhaust pipes on top.
- front_blade_left: Long forward ram blade under the nose, a flat plate seen from the side with a curved outline: sharp point at the front (-Y), a swept curving top edge with a ste
- turret_ring: Turret race on top of the shell: wide flat drum, a narrower raised collar on top, eight bolts around the top of the drum.
- receiver: Cannon receiver / breech housing: long bevelled box, a stepped-down narrower nose at the front (-Y) where the barrel enters, trunnion bosses through both sides,
- ammo_box: Box magazine on the right side of the receiver: tall bevelled box, four horizontal stiffening ribs on its outer (-X) face, a feed chute on its inner (+X) face, 
- gun_barrel: Long cannon barrel along Y, muzzle toward -Y: thick breech sleeve at the rear (+Y), a short taper, a long thinner tube, a mid-barrel collar, a muzzle brake with
- coax_gun: Coaxial machine gun on the left of the cannon: square receiver block at the rear (+Y), a cooling jacket, a thin barrel forward, a small flash hider at the muzzl
- gun_sight: Gunner's sight head on top of the receiver: armoured box with a chamfered top front (-Y) edge, a visor hood over the front, thin protective wings on both sides.
- hip_joint_front_left: Hip joint of the front (-Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt
- upper_leg_front_left: Upper leg (femur) of the front (-Y) leg, built upright along Z; the blueprint tilts it so +Z rises outward to the knee. One smooth bone-like armoured form: roun
- knee_joint_front_left: Knee hinge of the front (-Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.
- lower_leg_front_left: Lower leg (tibia) of the front (-Y) leg, built upright along Z; the blueprint tilts it so +Z rises inward to the knee and -Z reaches down to the foot. One long 
- foot_front_left: Foot of the front (-Y) leg: a turned, domed ground pad (round in plan, rounded rim, low dome on top), an ankle hinge drum along X held by two cheek plates, a cu
- hip_joint_rear_left: Hip joint of the rear (+Y) leg: a hinge drum along X (the blueprint turns it so X is the leg's hinge axis) sitting on a yaw turntable, with end caps and a bolt 
- upper_leg_rear_left: Upper leg (femur) of the rear (+Y) leg, built upright along Z; the blueprint tilts it so +Z rises outward to the knee. One smooth bone-like armoured form: round
- knee_joint_rear_left: Knee hinge of the rear (+Y) leg along X: fat drum, raised end caps, a bolt ring on the +X cap, a knuckle plate across the top.
- lower_leg_rear_left: Lower leg (tibia) of the rear (+Y) leg, built upright along Z; the blueprint tilts it so +Z rises inward to the knee and -Z reaches down to the foot. One long s
- foot_rear_left: Foot of the rear (+Y) leg: a turned, domed ground pad (round in plan, rounded rim, low dome on top), an ankle hinge drum along X held by two cheek plates, a cur

Every part passes its own checks. Now assemble the asset and check it as a whole:
1. Call assemble. It builds all parts in Blender, saves assembled.blend, runs the assembly checks and shows you a render sheet with one colour per part.
2. If every assembly check passes and the sheet matches the description, call finish right away.
   Otherwise fix clear problems inside these parts' functions: chassis_frame, carapace, sensor_face, sensor_eye, rear_deck, front_blade_left, turret_ring, receiver, ammo_box, gun_barrel, coax_gun, gun_sight, hip_joint_front_left, upper_leg_front_left, knee_joint_front_left, lower_leg_front_left, foot_front_left, hip_joint_rear_left, upper_leg_rear_left, knee_joint_rear_left, lower_leg_rear_left, foot_rear_left. Look at a part with read_part(part) (never read all of build.py: it is long and fills your memory). Re-run run_checks for any part you change, then assemble again.
3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong size or in the wrong place, or an assembly check fails because of placement, call give_up with 'blueprint: <what to change>'.
4. Call finish when it looks right and every check passes. Do not polish: this is a prototype.