Job folder: 003-exo-light. Asset: exo_light (mech). Style: grounded near-future military hardware, exposed frame and actuators with bolted armour plates, readable silhouette, mid-high poly detail
Description: Powered exosuit, 2.6 m tall: a seated pilot inside an open tubular roll cage on the front of a spine frame with a power pack behind, digitigrade legs (thigh forward, shin back, long metatarsal forward to a three-toed foot), armoured arms ending in three-finger claws, and a 2x3 missile pod on the right shoulder.

Parts:
- pelvis_block: Central hip block: bevelled box narrower at the bottom, a bolted armour plate on its front (-Y) face, round axle bosses on both side faces.
- hip_joint_left: Hip joint drum turning about X: cylinder with a raised cap and six bolts on its outer (+X) face.
- thigh_left: Thigh segment built upright along Z (the blueprint tilts it): tapered box strut wider at the hip (+Z) end, a bevelled armour plate on its front (-Y) face, a pis
- knee_joint_left: Knee joint turning about X: cylinder with a curved knee cap plate on its front (-Y) side.
- shin_left: Shin segment built upright along Z (the blueprint tilts it back): strut with a shin guard plate on its front (-Y) face and a piston down its back (+Y) face.
- ankle_joint_left: Ankle joint turning about X: cylinder with a bolted cap on its outer (+X) face.
- metatarsal_left: Long metatarsal strut built upright along Z (the blueprint tilts it forward): box strut with a coil-spring damper on its back (+Y) face.
- foot_left: Three-toed foot: central pad, three wedge toes splayed forward (-Y), a rear heel spur toward +Y.
- torso_frame: Spine frame behind the pilot: back plate, two vertical side rails, a shoulder yoke across the top.
- power_pack: Backpack power unit: box with bevelled rear edges, two vent grilles on its rear (+Y) face, two exhaust stacks on top.
- cockpit_cage: Open tubular roll cage around the seated pilot: floor plate with a footrest, four corner posts, two roof hoops and a top spine bar, open on all sides.
- seat: Pilot seat: seat pan, tall backrest against the frame, headrest, two side bolsters.
- pilot: Seated pilot figure made of simple primitives: helmeted head, torso, arms reaching forward, thighs forward, shins down to the footrest.
- control_bar: Control bar across the cage front at hand height: round bar between the cage sides with two upright grips.
- sensor_head: Sensor head on the cage roof: bevelled box with two round lens recesses on its front (-Y) face and a mounting foot.
- shoulder_left: Shoulder pauldron: bevelled armour shell sloping down toward the outer (+X) side, a joint drum underneath turning about X.
- upper_arm_left: Upper arm strut hanging down: box strut with a bolted armour plate on its outer (+X) face.
- elbow_joint_left: Elbow joint turning about X: cylinder with bolted caps on both ends.
- forearm_left: Forearm built upright along Z (the blueprint tilts it forward): armoured box wider at the wrist end (-Z), a piston along its inner (-X) face.
- hand_left: Three-finger claw pointing forward (-Y): palm block, two jointed fingers on top and an opposed thumb below, all angled slightly inward.
- launcher_mount: Launcher swivel mount: short round turntable on a small base block.
- launcher_pod: Missile pod on the right shoulder: bevelled box with a 2x3 grid of round tube openings on its front (-Y) face, a side rail on its outer (-X) face and two exhaus

Every part passes its own checks. Now assemble the asset and check it as a whole:
1. Call assemble. It builds all parts in Blender, saves assembled.blend, runs the assembly checks and shows you a render sheet with one colour per part.
2. Compare the sheet with the description. Fix clear problems inside these parts' functions: pelvis_block, hip_joint_left, thigh_left, knee_joint_left, shin_left, ankle_joint_left, metatarsal_left, torso_frame, power_pack, cockpit_cage, seat, pilot, control_bar, sensor_head, shoulder_left, upper_arm_left, elbow_joint_left, forearm_left, hand_left, launcher_mount, launcher_pod. Re-run run_checks for any part you change, then assemble again.
3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong size or in the wrong place, or an assembly check fails because of placement, call give_up with 'blueprint: <what to change>'.
4. Call finish when it looks right and every check passes. Do not polish: this is a prototype.