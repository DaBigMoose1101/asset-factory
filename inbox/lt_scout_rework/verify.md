# verify lt_scout_rework

**PASS**

Detail rework of 001-lt-scout: same envelope and proportions, 21 modelled parts instead of 6, about 11.6k tris LOD0 (v1 was about 1.75k).

- Re-ran `af.py assemble` and `af.py check`: 26/26 parts pass, assembly checks pass, 11582 tris.
- Audit: 6 flags. All are parts at 90-100 % of their own tri budget (tow_hook, headlight_left, road_wheel_left, idler_wheel_left, smoke_launcher_left, gun_barrel). They are within budget; no code smells.
- Two parts were written by Claude (asset-fixer):
  - headlight_left: Qwen ran out of steps after squeezing it under a too-tight 150-tri budget with 4-sided "round" lenses. It now has a 10-sided lens recess and two guard bars above and below the lens.
  - smoke_launcher_left: Qwen stalled (all thinking, no tool call). It is now three open tubes at 30 degrees on a mount block, 288 tris.
- Renders against the spec:
  - open track loops with grousers; five bolted road wheels; a toothed drive sprocket at the front and a holed idler at the rear (the sprocket reads dark in the side view because it sits inside the loop's shadow; its part render is correct)
  - four-panel side skirts over the upper track run
  - hull: louvred engine grille, twin exhaust boxes with slots, toolboxes, tow hooks front and rear, headlights with guards on the glacis, driver hatch with two periscopes
  - turret: commander cupola with vision blocks, gunner sight, smoke launchers both sides, rear stowage bin with tarp roll, antenna
  - gun: mantlet with collar and coax port, barrel with three sleeve bands, fume extractor, muzzle brake
- Same asset name (`lt_scout`) as v1, so approving this replaces v1's files in the library.
