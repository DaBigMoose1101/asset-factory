# verify 002-mbt-heavy

**PASS**

- `af.py assemble` and `af.py check`: 34/34 parts pass, all assembly checks pass, 13896 tris LOD0.
- Assembly and visual review were done by Claude directly; Qwen's assembly sessions were stalling on reasoning without tool calls.
- One fix during verification: the `ammo_rack` hitbox clipped the bustle's chamfered rear-lower edge. It is now 2.2 x 0.8 x 0.36 m at y 2.05 and fully enclosed.
- Audit: 3 flags. idler_wheel_left, smoke_launcher_left and sensor_mast are at 90-100 % of their own tri budgets; all within budget.
- Parts written by Claude (Qwen ran out of steps or stalled):
  - hull_upper: degenerate faces from bevelling after the chamfer cuts; now profile, chamfers and grooves with no bevel.
  - track_left: grouser unions went non-manifold; now an open stadium loop with joined grouser bars every 0.25 m.
  - road_wheel_left: the 280-tri budget was too tight for a paired wheel. Raised to 360; two discs, dish, hub, six bolts.
  - drive_sprocket_left: over budget; two 12-tooth rings and a hub as joined shells.
  - smoke_launcher_left: Qwen stalled on the tilted-tube geometry; six 8-sided tubes in two rows on a mount block.
- Renders against the spec:
  - long low hull with a heavy shallow glacis, six-panel bolted side skirts, paired road wheels, rear sprocket, front idler
  - large flat turret with arrowhead cheek armour, long rear bustle with three blow-out panels, commander cupola with vision blocks, commander and gunner sights, loader hatch with pintle MG, smoke launchers, side stowage boxes, sensor mast, two antennas
  - 120 mm-class tapered gun with fume extractor, sleeve bands and muzzle reference sensor; mantlet with coax port
  - engine grilles, rear exhaust louvres, toolboxes, tow hooks, headlights, driver hatch on the glacis
