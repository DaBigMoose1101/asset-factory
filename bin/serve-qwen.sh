#!/usr/bin/env bash
# Start Qwen3.6-35B-A3B on an RTX 3060 12 GB with llama.cpp's llama-server.
#
# The MoE trick: attention + shared expert stay on the GPU, the routed experts of the first
# N layers live in system RAM (--n-cpu-moe N). Lower N = faster but more VRAM. Tune N down
# until VRAM is nearly full (watch nvidia-smi), then stop.
#
# Needs: llama.cpp built with CUDA, the GGUF + mmproj (vision, used by the review critic).
#   hf download unsloth/Qwen3.6-35B-A3B-GGUF --include "*UD-Q4_K_XL*" "mmproj-F16.gguf" --local-dir ~/models/qwen36
# With 16 GB of system RAM use the UD-IQ3_XXS file (about 13 GB) instead of UD-Q4_K_XL (about 22 GB).
set -euo pipefail

MODEL="${MODEL:-$HOME/models/qwen36/Qwen3.6-35B-A3B-UD-Q4_K_XL.gguf}"
MMPROJ="${MMPROJ:-$HOME/models/qwen36/mmproj-F16.gguf}"
NCMOE="${NCMOE:-28}"       # expert layers kept in RAM; try 24-34 on a 3060
CTX="${CTX:-32768}"        # worker sessions keep thinking + tool results; 65536 runs out of VRAM on a 3060 at NCMOE=30
PORT="${PORT:-8080}"

exec llama-server \
  -m "$MODEL" \
  --mmproj "$MMPROJ" \
  --alias qwen3.6-35b-a3b \
  -ngl 99 \
  --n-cpu-moe "$NCMOE" \
  -c "$CTX" \
  -np 1 \
  --flash-attn on \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --jinja \
  --reasoning-format deepseek \
  --host 127.0.0.1 --port "$PORT"
# Sampling is set per request by af.py (local/config.json), so none is fixed here.
# --jinja lets each request switch thinking on/off; --reasoning-format deepseek keeps the
# reasoning out of the answer text.
