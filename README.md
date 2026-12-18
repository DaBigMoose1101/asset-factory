# Asset factory

Turns a brief (and optional concept art) into a game-ready asset for the engine you pick: Unreal 5,
Unity (URP/HDRP), Godot 4 or plain glTF. Opus plans the asset and writes a typed stub for every part.
A local Qwen3.6-35B-A3B worker, thinking and calling tools, implements the stubs in place, runs the
checks and Blender itself, and assembles the asset. You review a prototype until you accept it. Qwen then
builds the final game mesh, and deterministic Blender scripts unwrap it, bake it, texture it, make
LODs, collision and an optional rig, and export it for your engine. Claude verifies each tier before
you see it.

```
 brief / concept.png / engine
        │
        ▼
 PLAN ── Opus (asset-planner) ─────────────────────────────────────────────────────────
 │  spec.md · blueprint.json: parts, sizes, pivots, hitboxes, budgets,
 │  target (engine, tier, texel density), final contracts, look, texture sets, rig
 │  build.py typed stubs: def build_turret(bp: PartSpec) -> Object  ("""Input/Output/Build""")
        │
        ▼
 PROTOTYPE ── Qwen worker, local (af.py build) ───────────────────────────────────────
 │  per part: replace_function / edit_file → lint → run_checks → render → finish (or give_up → fixer)
 │  assembly session → asset-verifier (prototype) → af.py stage --review
        │
        ▼
 YOUR REVIEW ⇄ /asset rework <job> <note>  (planner or Qwen changes it, verify, stage again)
        │  /asset accept <job>  → prototype/ frozen as the reference
        ▼
 FINAL MODEL ── Qwen (af.py build --tier final) ─────────────────────────────────────
 │  build_<part>_final per part, same silhouette, final tier budget, chamfers, detail
        │
        ▼
 GAME-READY ── scripts (af.py produce) ───────────────────────────────────────────────
 │  uv        seams, unwrap, texel density, packing per texture set, lightmap UV, UV checks
 │  bake      bevelled high-poly → normal / AO / curvature (Cycles, GPU)
 │  texture   look preset → BaseColor / Normal / Roughness / Metallic / AO / Emissive sets
 │  finalize  triangulate, convex collision, sockets, silhouette-gated LODs, rigid rig
 │  export    engine profile: names, axes, channel packing, normal convention, IMPORT.md,
 │            re-import checks
        │
        ▼
 VERIFY ── Claude (asset-verifier, final) → INBOX ── you ── /asset approve <job> ─► library/
```

## Who does what
| work | who |
|---|---|
| coordination, routing | Opus (the Claude Code session running `/asset`) |
| part decomposition, sizes, pivots, typed contracts, engine/tier/texture plan | Opus (asset-planner) |
| implementing prototype and final parts, assembling in Blender | Qwen worker |
| parts Qwen gives up on, `owner: claude` parts | Claude (asset-fixer) |
| UVs, bakes, texture sets, LODs, collision, rig, export | deterministic scripts |
| verification of the prototype and the final asset | Claude (asset-verifier) |
| accepting the prototype, approving the final asset | you |

## How the worker is kept honest
Qwen gets real tools, and the tools only refuse things that would break the factory:
- Edits must stay inside its own part's FACTORY region and keep the planner's typed signature.
  If an edit drops the contract docstring, the worker puts it back and says so.
- Every edit returns lint findings (version-matched API index, kit signatures, removed APIs,
  `bpy.ops`/context use).
- `finish` re-runs lint and the checks itself and refuses if anything fails.
- Each session has a step limit; a loop guard stops runaway generation. Tool calls a server
  leaves as text (Qwen XML or JSON style) are still recovered.
Everything Qwen does is logged: `parts/<id>/session-*.jsonl`, every version `v*.py`, renders,
and `local/usage.jsonl`. The dashboard streams its thinking, tool calls and results live.

## Commands (Claude Code)
`/asset <brief> [--image path] [--engine ue5|unity_urp|unity_hdrp|godot4|gltf]`, `/asset next`,
`/asset rework <job> <note>`, `/asset accept <job>`, `/asset approve <job>`, `/asset resume <job>`,
`/asset stats`. The CLI behind them: `python3 bin/af.py --help`.

## Layout
```
asset-factory/
  .claude/skills/asset/SKILL.md     coordinator instructions (/asset)
  .claude/agents/asset-planner.md   blueprint, typed stubs, final contracts (Opus)
  .claude/agents/asset-fixer.md     parts Qwen gave up on (Sonnet)
  .claude/agents/asset-verifier.md  prototype and final verification (Opus)
  STANDARDS.md                      units, axes, naming, budgets, tiers, UVs, textures, rigs, engines
  dashboard.html, board.json        board + live worker stream (python3 -m http.server)
  backlog.md                        queue for /asset next
  bin/af.py                         CLI: sessions, checks, review loop, game stages, stage, publish
  bin/worker.py                     Qwen tool-calling loop and its tools (both tiers)
  bin/llm.py                        model client (llama-server/vLLM/Ollama): tools, thinking, streaming
  bin/apilint.py, bin/blueprint.py  linter; blueprint validation, typed stubs (both tiers), stub checker
  bin/serve-qwen.sh                 llama-server for a 12 GB card
  blender/afkit.py                  modeling kit the parts are written against
  blender/runner.py                 headless entry: parts | blockout | render | prep | uv | bake |
                                    texture | finalize | export | dump-api
  blender/checks.py, render.py      geometry checks (final-tier extras), review renders
  blender/gamemesh.py               final meshes per group, stage .blend files, engine profiles
  blender/uv.py, bake.py            unwrap/pack/UV checks; high-poly + bakes
  blender/texture.py, looks.py      look presets -> PBR texture sets, game materials
  blender/finalize.py, export.py    LODs, collision, sockets, rig; engine export + re-import checks
  blender/prep.py                   quick prototype export (box UVs, flat materials)
  local/config.json                 endpoint, model, worker, Blender, checks, uv, bake, texture, LODs
  local/engines/*.json              engine profiles: ue5, unity_urp, unity_hdrp, godot4, gltf
  local/worker.md, worker_final.md, assembler.md   Qwen system prompts
  templates/light-tank.blueprint.json
  jobs/<NNN-slug>/                  brief, spec, blueprint, build.py, parts/, review/, prototype/,
                                    final/{uv,bake,textures,finalize,export/<engine>}/
  inbox/<NNN-slug>/                 what you review (prototype: REVIEW.md + renders; final: engine export)
  library/<category>/<asset>/       what you approved
  tests/selftest.sh, mock_model.py  prototype loop with a scripted tool-calling model
  tests/gametest.sh, fixtures/      review loop, final tier, uv → export for all five engines
```

## What was tested
`tests/selftest.sh` runs the prototype loop headless with a scripted model that speaks the OpenAI
streaming tool-call format (and Ollama's): typed stubs, blockout, six Qwen part sessions (lint and
size failures fixed, a refused finish, an edit outside the region refused, tool calls left as XML/JSON
text, a give_up), the Claude fix, the assembly session, audit, prep, stage and publish.

`tests/gametest.sh` runs the game-ready path on the sentry fixture (`tests/fixtures/sentry/`):
- the review loop (stage --review, rework, stage again, accept, refusals)
- a scripted Qwen final-tier session (an edit to the prototype region refused, part names mapped to
  `@final`) and the final assembly
- uv, bake (CPU, 256 px in the test), texture, finalize (LODs with IoU, collision, sockets, rigid rig)
- export for ue5, unity_urp, unity_hdrp, godot4 and gltf, each re-imported and checked
- final stage and publish

The GPU bake path (OptiX on the RTX 3060) was run at 1024 px.
Not tested here: real Qwen on final contracts, and imports into the engines themselves. Each export's
`IMPORT.md` gives the settings to check once per engine.
