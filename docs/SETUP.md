# Setup (Ubuntu, RTX 3060 12 GB)

## 1. Blender 5.2 LTS
Install Blender 5.2 LTS (the factory targets its Python API; 5.2 is supported to July 2028).
Make sure `blender` is on your PATH, or put the full path in `local/config.json` →
`blender.cmd[0]`.

Alternative without the app: `pip install bpy==5.2.*` into a Python 3.13 venv and set
`"cmd": ["/path/to/venv/bin/python", "{runner}"]`. That is how the factory was tested.

## 2. The local model
llama.cpp with CUDA is the recommended server: its `--n-cpu-moe` flag is what makes a 35B MoE
usable on 12 GB, and you control every setting.

```bash
hf download unsloth/Qwen3.6-35B-A3B-GGUF --include "*UD-Q4_K_XL*" "mmproj-F16.gguf" --local-dir ~/models/qwen36
asset-factory/bin/serve-qwen.sh          # tune NCMOE=... while watching nvidia-smi
```

Memory: the Q4 file is about 22 GB split across VRAM and system RAM, so plan on 32 GB of RAM.
With 16 GB, download the `UD-IQ3_XXS` file (about 13 GB) and point `MODEL=` at it.

Ollama works too (simpler, less tunable): `ollama pull qwen3.6:35b-a3b`, then in
`local/config.json` set `"api": "ollama"`, `"endpoint": "http://127.0.0.1:11434"`,
`"model": "qwen3.6:35b-a3b"`.

### Sharing the GPU with the software factory
If your software factory still runs qwen2.5-coder through Ollama: A 12 GB card cannot hold both models.
Either run one factory at a time (stop one server before starting the other), or point the
software factory's `local/config.json` at this llama-server too; it speaks the OpenAI API.

## 3. Install into a project
Copy `.claude/` and `asset-factory/` into the repo root (merge `.claude/` if you already have
one). Then:

```bash
python3 asset-factory/bin/af.py api-index    # version-matched API index for the linter
python3 asset-factory/bin/af.py kitdoc       # kit reference for the fixer
python3 asset-factory/bin/af.py doctor       # model server + Blender + index
cd asset-factory && python3 -m http.server 8765   # dashboard at http://localhost:8765/dashboard.html
```

## 4. Self-test (no model needed)
`bash asset-factory/tests/selftest.sh` runs the whole pipeline on the example tank with a scripted
stand-in for Qwen (some replies deliberately broken). If it ends with `SELFTEST OK`, Blender and
the factory are wired correctly; then start the real model and run `af.py doctor`.
(With bpy as a module: `BLENDER_PY=/path/to/venv/bin/python bash asset-factory/tests/selftest.sh`.)

## 5. First run
In Claude Code: `/asset a light scout tank for faction 1` (or put lines in `backlog.md` and use
`/asset next`). To test without Claude, run the example by hand:

```bash
F=asset-factory/bin/af.py
python3 $F new lt_scout --category ground_vehicle
cp asset-factory/templates/light-tank.blueprint.json asset-factory/jobs/001-lt-scout/blueprint.json
python3 $F scaffold 001 && python3 $F stubs 001 && python3 $F blockout 001
python3 $F build 001                       # Qwen sessions, then the assembly session
python3 $F assemble 001 && python3 $F audit 001 && python3 $F prep 001 && python3 $F report 001
python3 $F stage 001                       # -> asset-factory/inbox/001-lt-scout/
```

## 6. Tuning, after the first few jobs
`af.py stats` shows sessions per outcome (pass, gave_up, out_of_steps, stalled), tool rounds per
part, tokens and minutes. Transcripts are in `jobs/<job>/parts/<id>/session-*.jsonl`.
- Many `out_of_steps`: raise `max_steps_part`, or have the planner split parts smaller and write
  more specific Build plans.
- `stalled` (replies without tool calls): check your server's tool-call parser (llama-server
  needs `--jinja`); the worker already recovers calls left as text.
- Loops or very long turns: lower `max_tokens`, or raise `repeat_penalty` a little (1.0 → 1.05).
- The same lint error across parts: add a kit function or a drift rule (`local/drift.json`).
- Context errors: lower `CTX` in serve-qwen.sh and `num_ctx` in the config together.
