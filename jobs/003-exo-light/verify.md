# verify 003-exo-light

**PASS**

- `af.py assemble` and `af.py check`: 24/24 parts pass, all assembly checks pass, 7930 tris LOD0.
- Qwen's assembly session stalled (it used its whole reply on reasoning without a tool call). Every part already passed its own checks, so Claude ran assembly, checks, audit and the visual review directly.
- One fix during verification: the `power_cell` hitbox was 2 cm taller than the power pack's body, so it stuck out. It is now 0.5 x 0.28 x 0.44 m and fully enclosed.
- Audit: 2 flags. `sensor_head` is at 280 of 300 tris (fine). `hand_left` calls `K.fit` to hit its size; the claw reads correctly in the renders, but its fingers may be slightly stretched.
- One part was written by Claude: `foot_left`. Qwen ran out of steps on size and leftover-object errors; the foot now has a pad, three toes splayed at 0 and +/-33 degrees, a heel spur and an ankle boss.
- Rig groups: 14 groups with their pivots at the joints. pelvis -> torso -> {pilot, launcher, upper_arm_l/r -> forearm_l/r}; pelvis -> thigh_l/r -> shin_l/r -> foot_l/r. Right-side limbs are exported as their own groups (`*_r`) through the new mirror routing in prep.
- Renders against the spec:
  - about 2.6 m tall; a seated pilot inside an open tubular roll cage with seat, control bar and footrest
  - digitigrade legs: thigh forward, shin back, long metatarsal with spring damper, three-toed feet
  - armoured arms with pauldrons and three-finger claws
  - power pack with vent grilles and two exhaust stacks; sensor head on the cage roof
  - orange 2x3 missile pod on a swivel mount on the right shoulder
- About 7.9k tris, under the 13-15k planned: Qwen built most parts well under their budgets. Raise per-part detail in a rework if you want it denser.
