# Asset factory

Turns a brief (and optional concept art) into a checked, Unreal-ready Blender prototype.
Opus plans the asset and writes a typed stub for every part. A local Qwen3.6-35B-A3B worker,
thinking and calling tools, implements the stubs in place, runs the checks and Blender itself,
and assembles the asset. Claude verifies the result and drops it in `inbox/` for you.

```
 brief / concept.png
        │
        ▼
 PLAN ── Opus (asset-planner) ─────────────────────────────────────────────────────────
 │  spec.md · blueprint.json (parts, sizes, positions, pivots, hitboxes, budgets)
 │  build.py typed stubs:  def build_turret(bp: PartSpec) -> Object:  """Input/Output/Build"""
 │  af.py scaffold → af.py stubs → af.py blockout (boxes + assembly checks + render)
        │
        ▼
 BUILD ── Qwen worker, local (af.py build) ─────────────────────────────────────────────
 │  per part, one tool-calling session with thinking:
 │     replace_function / edit_file (in place, own region only, lint on every edit)
 │     → run_checks (headless Blender: size, manifold, normals, tris, leftovers)
 │     → render (looks at its part) → fix → finish (accepted only if lint + checks pass)
 │     → or give_up ─► asset-fixer (Claude) writes it
 │  then one assembly session: assemble (all parts in Blender, assembled.blend, assembly
 │     checks, render sheet) → fix parts → finish  · placement problems ─► planner
        │
        ▼
 VERIFY ── Claude (asset-verifier) ─────────────────────────────────────────────────────
 │  af.py assemble · prep · report · check · audit · looks at renders · reads flagged code
 │  verify.md: PASS │ ISSUES (routed back to Qwen / planner / fixer, one more round)
        │
        ▼
 INBOX ── you ── asset-factory/inbox/<job>/ : FBX, GLB, .blend, assembled.blend, renders,
          report.md, verify.md, build.py ── /asset approve <job> ─► library/<category>/<asset>/
```

## Who does what
| work | who |
|---|---|
| coordination, routing | Opus (the Claude Code session running the skill) |
| part decomposition, every size/position/pivot, typed stub contracts | Opus (asset-planner) |
| implementing the stubs, running lint/checks/renders, assembling in Blender | Qwen worker |
| parts Qwen gives up on, `owner: claude` parts | Claude (asset-fixer) |
| verification before you see it | Claude (asset-verifier) |
| prep and export | deterministic script |
| final approval | you |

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
`/asset <brief> [--image path]`, `/asset next`, `/asset resume <job>`, `/asset approve <job>`,
`/asset rework <job> <note>`, `/asset stats`. The CLI behind them: `python3 bin/af.py --help`.

## Layout
```
.claude/
  skills/asset-factory/SKILL.md     coordinator instructions
  agents/asset-planner.md           blueprint, typed stubs, blockout (Opus)
  agents/asset-fixer.md             parts Qwen gave up on (Sonnet)
  agents/asset-verifier.md          verification before the inbox (Opus)
asset-factory/
  STANDARDS.md                      units, axes, naming, budgets, stub contracts, export
  dashboard.html, board.json        board + live worker stream (python3 -m http.server)
  backlog.md                        queue for /asset next
  bin/af.py                         CLI: sessions, checks, assemble, audit, prep, stage, publish
  bin/worker.py                     Qwen tool-calling loop and its tools
  bin/llm.py                        model client (llama-server/vLLM/Ollama): tools, thinking, streaming
  bin/apilint.py, bin/blueprint.py  linter; blueprint validation, typed stubs, stub checker
  bin/serve-qwen.sh                 llama-server for a 12 GB card
  blender/afkit.py                  modeling kit the parts are written against
  blender/runner.py                 headless entry: parts | blockout | render | prep | dump-api
  blender/checks.py, render.py, prep.py
  local/config.json                 endpoint, model, worker sampling/steps, Blender, export
  local/worker.md, assembler.md     Qwen system prompts
  local/drift.json, kit_reference.md, api_index.json (generated), usage.jsonl, live.txt
  templates/light-tank.blueprint.json
  jobs/<NNN-slug>/                  brief, spec, blueprint, build.py, parts/<id>/, assembly/, export/
  inbox/<NNN-slug>/                 what you review
  library/<category>/<asset>/       what you approved
  tests/selftest.sh, mock_model.py  end-to-end test with a scripted tool-calling model
```

## What was tested
`tests/selftest.sh` runs the whole loop headless against Blender 5.2.4 LTS with a scripted
model that speaks the OpenAI streaming tool-call format (and the Ollama format separately):
typed stubs and the stub checker, blockout, six Qwen part sessions (a lint failure fixed with
replace_function, a size failure fixed with an in-place edit_file, a finish refused because of a
leftover cutter, an edit outside the part's region refused, tool calls left as XML/JSON text, a
turn with no tool call, a render attached as an image, a give_up), the Claude fix via
`af.py fixed`, the assembly session with a visual fix, audit, prep (groups, pivots, sockets, UCX,
LODs, FBX/GLB, re-import checked), stage to the inbox and publish. Not tested here: the real
Qwen model and its tool-call formatting on your server, a GPU Blender, Unreal import.
