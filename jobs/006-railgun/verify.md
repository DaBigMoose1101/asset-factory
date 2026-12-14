# verify 006-railgun

**PASS**

- `af.py assemble` and `af.py check`: 14/14 parts pass, all assembly checks pass, 3236 tris LOD0.
- Assembly and visual review were done by Claude directly; Qwen's assembly sessions were stalling.
- Audit: 1 flag. `pistol_grip` calls `K.fit` to reach its size; the grip reads correctly in the renders.
- One part was written by Claude: `stock`. Qwen kept getting degenerate faces from bevelling after the boolean cuts; the stock is now bevelled first, then the window is cut and the cheek riser joined on.
- Groups: receiver (pivot at the grip), magazine (detachable, pivot at the mag well), power_cell (detachable). Sockets: muzzle, grip_r, grip_l, sight, mag_attach, eject_port (heat vent).
- Renders against the brief ("blocky body with a detachable magazine and a magnified scope on top"):
  - blocky rectangular receiver with chamfered edges, panel seams, a heat vent grid and an indicator strip
  - detachable slug magazine ahead of the raked pistol grip, in a flared well
  - magnified scope with objective and eyepiece bells and three turret knobs, on two ring saddles on a top picatinny rail
  - twin copper rails held by slotted insulator plates over a capacitor bank, square muzzle frame
  - skeleton stock with cheek riser and butt pad; cyan side power cell
- About 3.2k tris: the low end of the 3-8k small-arms range (7k planned). Rework for more detail if needed.
