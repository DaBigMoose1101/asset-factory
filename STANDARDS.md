# Asset standards

The planner, the fixer and the local model all follow this file. The checks enforce most of it.

## 1. Target
- Blender 5.2 LTS (Python 3.13), supported to July 2028. Rebuild `local/api_index.json`
  (`af.py api-index`) whenever Blender changes; the linter reads it.
- Output: game-ready assets for the engine the person picks per job (`target.engine`: `ue5`,
  `unity_urp`, `unity_hdrp`, `godot4`, `gltf`). Each job goes through two tiers:
  - **prototype**: layout, gameplay and silhouette. The person reviews it and asks for changes
    until they accept it.
  - **final**: the game mesh at the planned tier, then UVs, baked maps, PBR texture sets, LODs,
    collision, an optional rigid rig, and the engine export.

## 2. Units, axes, origins
- 1 Blender unit = 1 metre. Sizes in blueprints are metres.
- Z up. The asset faces **-Y** (Blender's front view, numpad 1, looks at its front).
  So **+X is the asset's left** and -X its right (Blender's `.L`/`.R` convention).
- Asset origin: ground vehicles, mechs, props: centre of the footprint at ground level (z = 0).
  Hand-held weapons: the grip pivot. Spacecraft: centre of mass, roughly.
- Every rotating/animated piece is its own group with its pivot at the hinge.

## 3. Rough scale references
| thing | size |
|---|---|
| adult human | 1.75-1.85 m tall, shoulders ~0.45 m |
| door / hatch a person climbs through | 2.0 m door, 0.5-0.7 m hatch |
| light tank / IFV | 5-7 m long, 2.6-3.3 m wide, 2-2.6 m tall |
| main battle tank | 7-8 m hull, 3.5-3.8 m wide, ~2.4 m tall |
| powered exosuit / small mech | 2.2-3.5 m tall |
| walker mech | 6-12 m tall |
| rifle / carbine / pistol | 0.9-1.1 m / 0.75-0.85 m / 0.18-0.22 m long |
| single-seat fighter craft | 12-20 m long |

Sci-fi can exaggerate, but keep crew-facing details (hatches, seats, ladders, grips) at human scale
so the asset reads at the right size in game.

## 4. Naming
- Asset slug: lowercase, `a-z0-9_`, e.g. `lt_scout`, `faction2_rifle_ar`.
- Part ids: lowercase slugs, side suffix `_left`/`_right` only when not mirrored.
- Export names (made by prep): `SM_<asset>_<group>` meshes, `UCX_SM_<asset>_<group>_00` convex
  collision, `SOCKET_<name>` empties, `CMP_<asset>_<part>` components, `SM_<asset>_LOD<n>` files.
- Material names: lowercase slugs describing the surface (`armor_olive`, `gun_steel`).
  4-8 materials per asset at most.

## 5. Splitting an asset into parts (planner)
- A part is an envelope: `size` is its bounding box, `location` the box centre in the asset frame.
  The part's code only ever sees its own frame.
- One part = one function of ~15-40 lines: one main body plus a few details. Split anything with
  more than ~6 features.
- `owner`: `qwen` (default), `auto` (plain primitive from `shape`, no model call), `claude`
  (rare: organic or intricate geometry).
- Repeats: `mirror_x: true` for left/right pairs; `instances: [[x,y,z], ...]` for arrays.
- `attach_to` for anything that must touch something else (checked within 2 cm).
- `max_tris` per part; the sum must fit `budget.tris_lod0`.
- `desc`/`features` in geometric language with proportions, never mood words.

### Category guides
**ground_vehicle**: groups `hull` (root), `turret` (pivot: ring centre at turret base,
parent hull), `gun` (pivot: trunnion, parent turret). Track runs as one part per side with
`mirror_x`; wheels either in the track part or as `instances`. Components: engine, transmission,
fuel, ammo_rack, crew seats, gun_breech.
**mech**: groups per rigid segment (`pelvis` root, `torso`, `upper_arm_l`, `forearm_l`, `thigh_l`,
`shin_l`, `foot_l`, ...) with pivots at the joints and parent chains. Build the left side and
mirror: define both `<seg>_l` and `<seg>_r` groups (right pivot = left pivot with x negated, parent
`<parent>_r`); `mirror_x` copies of parts in an `_l` group are exported into the `_r` group. Components: reactor/power, cockpit/pilot, ammo, actuators.
**small_arms**: group `receiver` (root, pivot at grip), `magazine` (pivot at the mag well),
optional `bolt`/`charging_handle`. Sockets: `muzzle`, `grip_r`, `grip_l` (support hand),
`sight` (eye line), `mag_attach`, `eject_port`.
**spaceship**: groups `hull`, `wing_l` (mirror for right), `engine_*`, `gear_*`, `turret_*`.
Sockets: `exhaust_*`, `hardpoint_*`, `cockpit_cam`.
**prop**: usually one group. `ground: true`.

## 6. Budgets
Prototype LOD0 (`budget.tris_lod0`, `max_tris` per part):

| category | tris |
|---|---|
| small_arms | 3k-8k |
| prop | 0.5k-5k |
| mech | 8k-20k |
| ground_vehicle | 8k-20k |
| spaceship (fighter) | 8k-20k |

Final tier (`target.tier`, `budget.tris_final`, `final.max_tris` per part). The planner picks the tier;
without one, a part's final budget is its prototype budget × 1.5 / 3 / 6 / 12.

| category | low | mid | high | nanite |
|---|---|---|---|---|
| small_arms | 6k | 12k | 25k | 100k+ |
| prop | 1.5k | 5k | 12k | 50k+ |
| mech | 15k | 35k | 70k | 300k+ |
| ground_vehicle | 15k | 35k | 70k | 300k+ |
| spaceship (fighter) | 15k | 35k | 70k | 300k+ |

LODs come from the engine profile (UE5 and glTF: LOD1/LOD2 at 50 % / 25 %; Unity: in-file LOD group;
Godot: none, it makes its own). Each LOD must keep the silhouette (IoU ≥ 0.97 / 0.93 against LOD0)
or it is retried at a higher ratio. Tier `nanite`: no LODs. `target.lod_ratios` overrides the ratios
for one job.

## 7. Components (armour system hitboxes)
- `"role": "component"`, owner `auto`, shape `box` (or `cylinder` for tanks/drums).
- Name parts after the gameplay module (`engine`, `ammo_rack`, `crew_gunner`, `fuel_tank_l`).
- They must be fully enclosed by visual/armour meshes: every bounding-box corner is tested
  against the real meshes. They are hidden in review renders and exported to `CMP_<asset>.fbx`.

## 8. Stub contracts and part code rules
The planner writes, the worker implements, nobody changes the signature:

```python
# FACTORY:BEGIN turret
def build_turret(bp: PartSpec) -> Object:
    """Low faceted turret, wider at the base than the roof.

    Input:  bp["size"] = [2.0, 2.6, 0.75] m (x width, y length, z height)
    Output: one closed mesh Object, bbox == size +/- 5 %, centred on the origin, <= 1200 tris
    Frame:  asset faces -Y; +X is the asset's left; Z up
    Build:
      - body: K.profile(axis="Y"), outline (x, z): base full width, roof 0.8 of width
      - front face angled back ~35 deg: K.boolean a box rotated about X at the -Y top edge
      - bustle: rear 0.25 of length, 0.8 of width, full height; uses _bustle
    """
    def _bustle(width: float, length: float, height: float) -> Object:
        """Rear storage box, bbox width x length x height, centred."""
        raise NotImplementedError

    raise NotImplementedError("turret")
# FACTORY:END turret
```
- `Input`/`Output` are binding; `Build` is the planner's plan, which the worker may improve.
- Helper stubs inside the function need type hints on every argument and the return.
- `af.py stubs` checks all of this; the worker refuses edits that change the signature.

Part code rules (worker and fixer):
- One function that returns one mesh object. afkit (`K`) first; raw bmesh only when nothing
  fits; **never** `bpy.ops`, selection, active object, edit mode, the 3D cursor or render
  settings inside part code.
- Build around the origin; read every dimension from `bp["size"]`; stay inside the envelope; the
  runner centres and places the result.
- Closed manifold mesh, outward normals, no loose geometry, no zero-area faces.
- Every object created ends up in the returned object (`K.join`); `K.boolean` deletes its cutter.
- 16-32 segments for large round parts, 8-12 for small ones.
- Curved forms (no blocky hulls): anything that should read as sleek or organic (fuselages, hulls,
  carapaces, pods, limb armour, canopies, wings at the root) is built with curves, not with a straight
  polygon extruded or a box tapered:
  - `K.loft(name, [(t, outline), ...])` through 5-8 cross-sections, outlines from
    `K.outline_superellipse` / `outline_ellipse` / `outline_rounded_rect` with the same segment count;
    a one-point outline closes a nose or tail to a tip.
  - `K.revolve(name, [(r, h), ...])` for anything round in plan: domes, turret bodies, nozzles, pads.
  - `K.outline_smooth(points)` to round a hand-drawn profile; `(u, v, True)` keeps a sharp corner.
  - a coarse box/profile cage + `K.subdivide(ob, 2, crease_angle_deg=50)` + `K.fit(ob, size)`.
  - Main bodies are one continuous part, not separate front/mid/rear blocks.
  - Bolts, brackets and mechanical details can stay boxes and cylinders; parts are shaded smooth with hard
    edges above 40 degrees, so chamfers stay crisp and curves read as curves.
- Helpers live inside the function. Imports: math, random, bmesh, bpy, mathutils, afkit.
- Materials: leave it to the runner unless the part needs several.

## 9. Quality gates
| gate | where | who |
|---|---|---|
| blueprint schema, references, sizes | `af.py scaffold` | script |
| typed stub contracts | `af.py stubs` | script |
| proportions, attachments, ground contact, hitbox enclosure | `af.py blockout` | script + planner (looks) |
| API drift, kit signatures, bpy.ops/context use, enum values | lint on every worker edit | script |
| size per axis (5 %), tri budget, closed/manifold, normals, loose geometry, materials, leftovers | `run_checks`, and again on `finish` | script, run by Qwen |
| the part looks like its contract | `render` | Qwen |
| attachments, ground, enclosure, asset tri budget, overall look | assembly session | script + Qwen |
| re-run checks, audit flags, renders vs spec, flagged code | verification | Claude (asset-verifier) |
| shape, proportions, parts: accept or rework | prototype review | you |
| final contracts, micro edges, slivers, final budget | `build --tier final` | script, run by Qwen |
| UV overlap, utilisation, texel density, stretch | `af.py uv` | script |
| bake coverage, texture coverage | `af.py bake`, `texture` | script |
| LOD silhouette, final tri budget, rig bones | `af.py finalize` | script |
| re-import of every exported file | `af.py export` | script |
| final meshes vs prototype, UV images, textured sheet, export | final verification | Claude (asset-verifier) |
| final asset | inbox | you |

## 10. Prototype export (prep)
`af.py prep` still writes a quick prototype export (box UVs, flat materials) for blocking out in an
engine before the final tier. The game-ready export is §14.

## 11. Final tier: geometry, UVs, texel density
- Final parts: `build_<part>_final(bp)` in the `<part>@final` region. It keeps the accepted
  prototype's envelope and silhouette, uses most of its `final.max_tris`, and chamfers visible hard edges
  (before any boolean). Extra checks: no micro edges (< 0.5 mm) and no sliver faces (< 0.3 mm wide), each
  at most 1 % of the mesh.
- UV0 (`af.py uv`): smart projection with hard edges as seams, a minimum-stretch relax, islands
  scaled to one texel density, packed per texture set with 8 px padding at the set's resolution.
  Gates: overlap ≤ 0.5 %, utilisation ≥ 45 %, density spread (p90/p10 - 1) ≤ 0.35, stretch p95 ≤ 2.5,
  texel density ≥ 80 % of `target.texel_px_per_m`.
- UV1 (lightmap): non-overlapping, one 0-1 square per mesh, when the engine profile wants it.
- Texel density (`target.texel_px_per_m`): 256 px/m for distant props and large vehicles in
  stylized games, 512 px/m (the default) for most assets, 1024 px/m for first-person weapons.

## 12. Texture sets, bakes and looks
- `texture_sets`: 1-3 per asset; every visual material is in exactly one. Resolution is a power of two up
  to `target.max_texture`. Each set becomes one material in the engine (`M_<asset>_<set>`), so a
  mesh has one material slot per texture set it uses.
- Bakes (`af.py bake`, Cycles on the GPU): the high-poly is the final mesh with its hard edges
  bevelled and weighted normals. It bakes tangent-space normals (OpenGL; flipped for DirectX
  engines at export), AO and curvature, with 16 px of dilation.
- Looks (`af.py texture`): `look.preset` turns the bakes and the material parameters into base
  colour, roughness, metallic, AO and emissive maps. `clean_stylized` (the default) gives flat colour
  blocks, AO strength 0.6, light edges 0.2, darker cavities 0.25 and little roughness variation.
  Materials keep `color` (linear), `metallic`, `roughness`, and `emission` + `emission_strength` for
  lights.
- Texture names: `T_<asset>_<set>_<Map>` (Unreal/Unity) or `<asset>_<set>_<Map>` (Godot/glTF).

## 13. Rigging
- `rig: rigid`: one bone per group, its head at the group's pivot, parented like `groups`. All meshes
  are joined into one skinned mesh `SK_<asset>`, each vertex weighted 100 % to its group's bone.
  Sockets are written relative to their bones in `sockets.json`. The static `SM_` export is
  written as well.
- Deforming rigs (cloth, organic characters) are out of scope: rig the published .blend.

## 14. Engine profiles and export
`local/engines/<engine>.json` defines the axes and scale, the format (FBX or GLB), names, collision
(`UCX_` for Unreal, `_collider` for Unity, `-convcolonly` for Godot), sockets, LOD style, lightmap UVs,
the normal-map convention, channel packing and the folder layout:

| engine | packed map | normals |
|---|---|---|
| ue5 | ORM (R AO, G roughness, B metallic) | DirectX |
| unity_urp | MetallicSmoothness (R metal, A smoothness) + Occlusion | OpenGL |
| unity_hdrp | MaskMap (R metal, G AO, B detail, A smoothness) | OpenGL |
| godot4, gltf | ORM (glTF order) | OpenGL |

`af.py export` writes `final/export/<engine>/` with an `IMPORT.md` that gives the import settings for
that engine. It re-imports every file and checks the mesh counts, tris, UV channels, materials and the
armature. Check orientation once per engine with a test asset. If it is wrong, change the profile's
axis settings rather than rotating assets.
