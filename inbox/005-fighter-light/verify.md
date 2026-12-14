# verify 005-fighter-light

**PASS**

- `af.py assemble` and `af.py check`: 18/18 parts pass, all assembly checks pass, 5488 tris LOD0. Audit: 0 flags.
- Assembly and visual review were done by Claude directly; Qwen's assembly sessions were stalling.
- `wingtip_cannon_left` is recorded as a Claude fix, but the code is Qwen's: it passed its checks on Qwen's last step, and the session ran out of steps before calling finish.
- Groups: hull, wing_l/wing_r, engine_l/engine_r (right side exported through the mirror routing), turret_chin. Sockets: exhaust_l/r, hardpoint_l/r, cannon_muzzle_l/r, chin_gun_muzzle, cockpit_cam.
- Renders against the spec:
  - 14 m interceptor; chiselled faceted nose, faceted canopy, hexagonal mid fuselage with panel grooves, dorsal spine with sensor dome and antenna blade
  - forward-swept wings (tips ahead of the roots) with tapering thickness and control-surface grooves, wingtip cannons, underwing missiles on pylons
  - twin nacelles with spiked intakes and ribbed flared nozzles, red canted fins, tapered tail section, RCS blocks
  - ball chin turret with twin guns
- About 5.5k tris, below the 8-20k spaceship range and the 13-15k planned: Qwen built most parts well under their budgets. A denser rework is recommended if this is to be more than a prototype.
