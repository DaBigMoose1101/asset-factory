# Local AI for Blender prototyping: practices and Qwen3.6-35B-A3B limits

Research notes behind the factory's design (November 2026). Each practice says where the factory
applies it.

## Best practices

1. **Pin the Blender version and check against that exact build.** The bpy API changes every
   major release (enums renamed, attributes removed, node sockets moved), while most Blender code
   models have seen was written for 2.8-3.x. Benchmarks that run generated scripts headless in
   the target version are the only reliable judge. → Target 5.2 LTS; every part runs in your
   Blender before it counts.
2. **Version-matched API lookups beat "tell it the version".** Telling the model the version only
   makes it aware it is unsure. Live introspection or an offline index of the installed API,
   and errors that list valid values, fix the root cause. → `af.py api-index` dumps the RNA,
   operators, modifier/node enums and BSDF sockets from your Blender; the linter rejects unknown
   names before Blender starts and lists the valid alternatives.
3. **Shrink the API surface.** Give the model a small, tested kit instead of the whole bpy.
   → `afkit` (~25 functions, headless-safe). Kit calls are checked against exact signatures.
   Typed stub contracts from the planner pin down inputs and outputs before any code exists.
4. **No bpy.ops, no context.** Operators depend on selection, active object and editor context
   and break in background mode. → Banned in part code by the linter.
5. **Never trust a render alone.** Defects that matter (open meshes, inverted normals, wrong
   scale, leftover cutters) are invisible in a picture. → Numeric checks per part, derived from
   the blueprint; the worker cannot finish until they pass, and only then does Claude look.
6. **Execute, read the error, fix, but cap the loop.** Retrying a removed attribute does not
   converge; the model needs the precise failure. → The worker runs its own checks and sees lint
   findings, trimmed tracebacks and measured sizes; sessions have a step limit and give_up goes
   to Claude.
7. **Take spatial reasoning away from the small model.** → The planner (Claude) fixes every size,
   position, rotation and pivot. The local model builds one part in its own frame; the runner
   places it.
8. **Keep reasoning separate from output.** A benchmark harness found draft code inside
   `<think>` blocks being executed. → `llm.py` keeps reasoning apart (and sends it back with
   preserve_thinking), and code only enters build.py through tool calls.
9. **Keep the orchestrator's context clean.** → Passing code and model output stay in files;
   Claude reads one-line results.

## Qwen3.6-35B-A3B: what the community has found

**The model.** Released April 2026, Apache-2.0. MoE with 35B total / 3B active parameters (256
experts, 8 routed + 1 shared), 262k native context, built-in vision encoder, thinking on by
default. Strong coding scores for its size (73.4 SWE-bench Verified per Qwen's numbers).

**Limits reported by users and testers**
- **Reasoning loops.** Users report endless reasoning loops; one reply in the model's own
  Hugging Face discussion says Qwen models have long had this problem. A self-hoster fixed
  looping by changing KV-cache dtype and later by raising repetition_penalty to 1.1 with
  presence_penalty off. → loop detector in `llm.py`, `max_tokens` caps, `repeat_penalty` in config.
- **Tool calling depends on the server stack.** Some users report intermittent parser
  failures (even at BF16 in LM Studio/llama.cpp), tool calls emitted inside the thinking chain
  with opencode, and a vLLM nightly that broke tool calls until speculative decoding (MTP) was
  disabled. Others, including you, run it as a reliable tool-calling worker. → The factory uses
  tool calling and keeps two cheap safety nets: tool calls left as text (in the answer or the
  reasoning) are recovered, and a reply without a tool call gets a nudge before the session is
  handed back.
- **Thinking is slow on a 3060, but it pays.** With expert offload the model runs roughly
  15-25 tok/s (reports range from ~8 to ~47 tok/s depending on quant, RAM speed, context and MTP),
  so a part session with thinking takes minutes. → The worker thinks on every turn with the
  model card's precise-coding preset and preserves its thinking across turns; jobs run in the
  background.
- **12 GB is a squeeze.** It does not load fully onto a 12 GB card; it needs `--n-cpu-moe`
  offload and enough system RAM (the Q4 file is ~22 GB). Some testers fit only small contexts.
  → One session per part keeps context small; older tool results and renders are trimmed when a
  session nears 70 % of the context window.
- **Blender-specific results for Qwen3.6 are thin.** No published bpy benchmark covers
  Qwen3.6-35B-A3B yet. The closest data: in a 10-model run of Blender 3.6-5.0 scripts, the
  much larger Qwen3-coder-480B ran 70 % overall but only 60 % on Blender 5.0, and named the API
  changes it relied on in 29 % of answers. Across models, the most common failures were
  `use_auto_smooth`, `export_scene.obj`, `calc_normals`, the EEVEE engine id and the renamed
  `Specular` socket; 5.0 compositor, boolean `FAST` and sequencer changes went to 0 % for every
  model. Expect a 3B-active model to do worse on raw bpy, which is why the factory leans on the
  kit and the linter. Measure it yourself with `af.py stats`.
- **Spatial grounding in 3D editing is weak for open models.** A November 2026 benchmark of
  open-weight agents editing Blender scenes through bpy found placement success in the low single
  digits for models including Qwen3.5-9B, with two recurring failures: mapping visual
  differences to scene-frame translations/rotations, and losing track of the goal as tool
  outputs pile up. Qwen3.6 was not tested, and its 2D grounding scores (RefCOCO 92.0) are strong,
  but don't ask it to place things. → The planner owns every position; in the assembly session
  Qwen can only change part code, and placement problems go back to the planner via give_up.
- **CAD-code languages differ in error rate.** One builder measured roughly 3-4× more code
  errors for build123d than OpenSCAD with hosted models; an exact API reference generated from
  the installed library and harness helpers (e.g. a fillet that retries smaller) cut failures
  most. Relevant for your build123d pipeline plan: the same lint + kit approach applies.

## Sources
- Qwen3.6-35B-A3B model card (sampling presets, thinking control): https://huggingface.co/Qwen/Qwen3.6-35B-A3B
- vLLM recipe (architecture): https://recipes.vllm.ai/Qwen/Qwen3.6-35B-A3B
- Endless reasoning loops discussion: https://huggingface.co/Qwen/Qwen3.6-35B-A3B/discussions/19
- Tool calls fail sometimes even in BF16: https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF/discussions/5
- opencode issue, tool call inside thinking: https://github.com/anomalyco/opencode/issues/24316
- PSA: hard lessons with Qwen3.6-35B-A3B (vLLM): https://blog.davidvassallo.me/2026/05/02/psa-hard-lessons-learned-with-qwen3-6-35b-a3b/
- RTX 3060 with --n-cpu-moe: https://jeanfbrito.github.io/posts/running-qwen3.6-35b-moe-rtx3060-ncmoe/
- Ask ten LLMs for a Blender 5.0 script (bpy-drift-bench): https://dev.to/rustam335/ask-ten-llms-for-a-blender-50-script-then-run-it-in-blender-50-1pe3
- Why AI hallucinates the Blender Python API: https://www.strayspark.studio/blog/ai-hallucinating-blender-python-api-bpy-fix
- BlenderFORGE (open MLLM agents editing Blender scenes): https://arxiv.org/html/2611.10768
- OpenSCAD vs CadQuery vs build123d for AI: https://grandpacad.com/en/blog/openscad-vs-cadquery-vs-build123d
- Blender 5.2 LTS release: https://linuxiac.com/blender-5-2-lts-released-with-node-based-physics-and-online-asset-libraries/
