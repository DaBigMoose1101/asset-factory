# verify 007-spider-mech

**PASS**

- Rework 1 (your note: longer body with room for a human): chassis 1.8 -> 2.16 m, carapace 1.9 -> 2.28 m, cockpit hitbox 0.9 -> 1.1 m long; front parts moved 0.18 m forward, rear deck 0.19 m back, hips at y = +/-0.72. Qwen rebuilt chassis_frame (2.2 min) and carapace (1.7 min) and re-assembled (2 tool rounds, 0.7 min). Re-checked: 25/25 pass, all assembly checks pass, hitboxes enclosed, 18,604 tris.

- Built and assembled entirely by Qwen: 22 part sessions, all passed on their first attempt; the assembly session passed in 9 tool rounds (1.8 min) with no stalls. It used `read_part` and finished once every check passed.
- Claude re-ran `af.py check`: 25/25 parts pass. Assembly checks: every attachment holds, the feet are on the ground (z = 0.000), the cockpit, power_unit and ammo_store hitboxes are enclosed, and the total is 18,700 tris against a 20,000 budget.
- Audit: 8 flags, all "over 90 % of budget" (carapace, sensor_eye, knee joints, lower legs, feet). Informational only: those budgets were set from prototype builds of the same contracts.
- First job built with the curved-form kit (`K.loft`, `K.revolve`, `K.outline_smooth`, `K.outline_superellipse`):
  - carapace: one lofted beetle shell with two wrap-around armour bands, a spine and a rounded hatch
  - legs: smooth tapered bone-like femur and tibia with ridges that follow the surface, plus hydraulic rods
  - feet: turned, domed pads with hooked claws
  - ram blades: curved outlines with sharp tips
- Renders against the concept (concept.webp): the silhouette matches. Low rounded body, dark sensor face with a red eye, twin ram blades under the nose, long cannon with a coax gun, box magazine on the right side, four legs splayed 40 deg with high knees and clawed feet.
- Rear legs used `same_as` to start from the front leg's passing code (Qwen re-implemented each one, 0.8-2.5 min per part).
- Groups: body (root), turret, gun, and per leg upper_leg / lower_leg / foot for front/rear, left/right, each with its pivot at the joint. Sockets: muzzle, coax_muzzle, sight, sensor_eye.
- Differences from the concept, for your call:
  - The gun sits on a turret ring about 0.4 m above the shell; in the concept the receiver sits lower, directly on the body.
  - The receiver, ammo box and sight are still box-built (fine for mechanical parts, but the blockiest area left).
  - Materials are flat colours (sand tan, dark frame, gun grey, red eye); no wear or decals.
- Concept art is (c) Project-86 (Juggernaut design). The asset is named generically, but diverge further before shipping it in a game.
