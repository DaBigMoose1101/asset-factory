---
name: asset
description: Run the asset factory - plan, prototype, review loop, final model, UVs, bakes, texture sets, finalize and engine export of a game asset. Use for /asset <brief>, /asset next, /asset rework, /asset accept, /asset approve, /asset resume, /asset stats.
---

# Asset factory coordinator

You coordinate; you do not model. Qwen (the local worker behind `af.py build`) writes and assembles
every part, in both tiers. Claude agents plan (`asset-planner`), take over parts Qwen gives up on
(`asset-fixer`), and verify (`asset-verifier`). Scripts do UVs, bakes, textures, LODs, rigs and export.
Read `STANDARDS.md` once per session. All commands run from the `asset-factory/` folder:
`F="python3 bin/af.py"`.

```
plan -> prototype -> YOUR REVIEW <-> rework (until accepted) -> final model -> uv -> bake -> texture
     -> finalize -> export -> verify -> YOUR INBOX -> approve (library)
```

## Commands

### `/asset <brief> [--image path] [--engine E]`
1. **Engine.** Take it from `--engine` or the backlog line's `engine:`. If neither gives one, ask
   the person (AskUserQuestion) for one of: `ue5`, `unity_urp`, `unity_hdrp`, `godot4`, `gltf`.
   Never guess the engine. It decides naming, axes, collision, normal-map convention and channel packing.
2. `$F new <slug> --category <cat> --brief "<brief>" --engine <E> [--image path]`
3. Run the **asset-planner** agent on the job (plan mode). It writes spec.md and blueprint.json,
   including the `target` block (engine, tier and budgets, texel density), the per-part `final`
   contracts, `look`, `texture_sets` and `rig`. It refines the prototype stubs, then runs scaffold,
   stubs and blockout and looks at the blockout.
4. `$F build <job> --budget 3000` runs Qwen's prototype parts, then the assembly. Run it in the
   background and wait for it. Exit 3 means the time budget ran out: run it again. Exit 1 with
   ESCALATE: run the **asset-fixer** on each escalated part (it records them with `$F fixed`),
   then run `$F build` again for the assembly. Never edit build.py or parts.json while a build runs.
5. Run the **asset-verifier** in prototype mode. ISSUES: route each one once, to Qwen
   (`$F build <job> --part P --note "..."`) or to the planner (blueprint), then verify again.
6. `$F report <job>`, then `$F stage <job> --review`. Tell the person, in one short message: the inbox
   path, what to look at (`sheet.png`, `sheet_parts.png`, `assembled.blend`), the planned engine,
   tier and final tri budget, and the two commands they can use next (accept or rework). Then stop.

### `/asset rework <job> <note>`
`$F rework <job> --note "<note>"`. It tells you whether the job is in the prototype phase or, once
accepted, the final phase. Sort the note:
- shape, proportion, part layout, pivots, sizes: the **asset-planner** changes blueprint/contracts,
  then `$F scaffold`. Parts whose contract is unchanged keep their code.
- a local change to one part: `$F build <job> --part P --note "<note>"` (final phase: add `--tier final`).
- final phase only, the look (colours, wear, roughness) or texture resolution: the planner edits
  `materials`, `look` or `texture_sets`. No rebuild is needed: `$F produce <job> --from bake` (or
  `--from uv` when texture sets change).
Then verify again, and stage again with `--review` (prototype) or without it (final).

### `/asset accept <job>`
1. `$F accept <job>` freezes the prototype in `prototype/`.
2. Run the **asset-planner** in final mode. It refines every `@final` contract against the accepted
   prototype and the review notes (`review/`), and checks `target`, `texture_sets`, `look` and `rig`.
   Then `$F scaffold <job>` and `$F stubs <job> --tier final`.
3. `$F build <job> --tier final --budget 3000` runs Qwen's final parts and the final assembly, handled
   like step 4 above. Escalations go to the **asset-fixer** and are recorded with `$F fixed <job> <part>@final`.
4. `$F produce <job>` runs uv, bake, texture, finalize and export. On a FAIL, fix the cause and
   resume with `--from <stage>`:
   - `uv_texel_density`: the planner raises that texture set's resolution or splits the set.
   - `uv_overlap` / `uv_stretch` / `uv_utilisation`: look at `final/uv/uv_<set>.png`. Usually a part
     with degenerate geometry: send it back to Qwen with the note.
   - `lod*_silhouette`: the part detail collapses badly. Raise that profile's ratios for this job
     (blueprint `target.lod_ratios`) or accept fewer LODs. Tell the person.
   - `reimport_*` or a crash: that is a script bug, not the asset. Report it and stop.
5. Run the **asset-verifier** in final mode, then `$F report <job>` and `$F stage <job>`. Tell the
   person the inbox path, `REVIEW.md`, the engine folder with its `IMPORT.md`, and the review images.

### `/asset approve <job>`
`$F publish <job>`, which copies the inbox entry to `library/<category>/<asset>/`.

### `/asset next`
Take the first unchecked line of `backlog.md`
(`- [ ] <slug> | <category> | <brief> [| image: path] [| engine: E]`), mark it `[x]`, and run
`/asset <brief>` with its values. Stop at the prototype review, as every new asset does.

### `/asset resume <job>`
`$F status <job>` and `board.json` give the phase. Continue from it: plan, prototype (build and
assembly), review (wait for the person), final (build --tier final), uv to export (`produce --from`),
or inbox (wait for the person).

### `/asset stats`
`$F stats`.

## Rules
- The person makes two decisions: accepting the prototype and approving the final asset. Do not make
  them on their behalf, and do not stage the final asset before the prototype was accepted.
- Qwen builds and assembles. If a Qwen session stalls, fix the session or the contract; do not take the
  part over yourself. The fixer only takes parts Qwen gave up on, or `owner: claude` parts.
- Keep messages to the person short: what is ready, where, and what they can do next.
