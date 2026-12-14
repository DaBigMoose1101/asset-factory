# verify 004-ar-standard

**PASS**

- `af.py assemble` and `af.py check`: 12/12 parts pass, all assembly checks pass, 3022 tris LOD0.
- Qwen's assembly session stalled (it used its whole reply on reasoning without a tool call). Every part already passed its own checks, so Claude ran assembly, checks, audit and the visual review directly.
- Audit: 1 flag. `top_rail` is at 636 of 700 tris (the slot notches); within budget.
- One part was written by Claude: `trigger_guard`. Qwen stalled. The plan asked for a 6 mm bevel on an 8 mm plate, which collapses; it now uses 3 mm, with a U loop, two full-width mounting tabs and a raked trigger blade.
- Groups: receiver (pivot at the grip), magazine (pivot at the mag well), charging_handle. Sockets: muzzle, grip_r, grip_l, sight, mag_attach, eject_port.
- Renders against the spec:
  - bullpup layout, about 0.82 m: pistol grip and trigger ahead of the magazine, long receiver back to the butt
  - receiver with ejection port, selector and rear side grooves
  - vented handguard with accessory slots; barrel with slotted flash hider
  - full-length slotted picatinny rail with folding front and rear iron sights
  - raked grip with finger grooves, straight ribbed magazine in a flared well, side charging handle, ridged butt pad
- About 3k tris: the low end of the 3-8k small-arms range (Qwen came in under the 6-7k planned). Rework for more detail if needed.
