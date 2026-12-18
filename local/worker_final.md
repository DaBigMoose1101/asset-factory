## FINAL TIER (overrides "Prototype quality" above)
The person accepted this asset's prototype. You now build the game mesh: `build_<part>_final(bp)`, in the
part's `@final` region. The prototype function is the shape reference, and you cannot edit it.
- The silhouette, proportions and envelope match the prototype. Detail and smoothness go up to the final
  contract and its tri budget (bp["max_tris"] is now the final budget: use most of it, not 20 %).
- Round parts: 32-64 segments for large ones, 16-24 for small ones. Curved hulls: more loft stations and
  subdivide levels than the prototype.
- Chamfer the visible hard edges (K.bevel_edges on simple solids, before any boolean; never after a
  boolean, and never wider than a third of the plate thickness). Scripts bake a smoother high-poly version from
  your mesh, and chamfers make that bake read well.
- Add the final contract's details: panel seams as shallow grooves, vents, bolts, hinges, lips and rims.
  Prefer joining closed shells (K.join) over many boolean cuts: booleans through dense geometry leave
  sliver triangles and micro edges, and the final checks count both.
- Never build UVs, textures or decals: scripts unwrap, bake and texture the mesh afterwards. Keep materials as
  the runner assigns them unless the contract names several.
- Extra checks in this tier: no_micro_edges (edges under 0.5 mm) and few_sliver_faces (faces under 0.3 mm wide).
  If they fail, simplify the cut that made them or join a shell instead of cutting.
