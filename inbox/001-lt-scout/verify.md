# verify 001-lt-scout

**PASS**

- Re-ran `af.py assemble` and `af.py check`: 10/10 parts pass (size, manifold, normals, loose geometry, materials). 1752 tris LOD0.
- Audit: 1 flag. `turret` calls `K.fit`, but only as a guarded fallback when the bbox drifts more than 5 %. Taper keeps the base footprint at full size, so it does not fire and nothing is stretched. Accepted.
- Renders against the spec:
  - low hull: upper deck top at 1.55 m, 1.4 m glacis sloping to the nose, chamfered top side edges, raised engine grille at the rear
  - lower hull: sloped front plate visible between the tracks
  - track runs: stadium profile, five road wheels on the outer faces, mirrored left/right
  - turret: small and flat, set back of centre, wedge front, narrower rear bustle, sides leaning in, commander hatch on the left (+X)
  - gun: thin barrel reaching about 1.8 m past the nose, fume extractor bulge, boxy muzzle brake with a hollow bore
- Note: 1752 tris is far under the 10k budget and the 8k-20k ground_vehicle range. That is fine for a silhouette prototype. Raise the per-part detail if you want something closer to final art.
