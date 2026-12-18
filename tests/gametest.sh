#!/usr/bin/env bash
# Game-ready pipeline test: prototype review loop, final tier, UVs, bakes, texture sets, finalize
# (LODs, collision, rigid rig) and export for every engine profile, on the sentry fixture.
# No model server: the fixture's build.py already holds both tiers, so checks mark the parts.
#
#   bash asset-factory/tests/gametest.sh                 # all stages, all engines
#   STOP_AFTER=uv bash asset-factory/tests/gametest.sh   # stop after one stage
#   KEEP=1 ...                                           # keep the work dir
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
mkdir -p "$WORK/asset-factory"
tar -C "$SRC" --exclude=./inbox --exclude=./jobs --exclude=./library --exclude=./.git \
    --exclude=./.codegraph -cf - . | tar -C "$WORK/asset-factory" -xf -
mkdir -p "$WORK/asset-factory/"{inbox,jobs,library}
echo '{"jobs": {}}' > "$WORK/asset-factory/board.json"
rm -f "$WORK/asset-factory/local/usage.jsonl"
cd "$WORK/asset-factory"
trap 'echo "work dir: $WORK"' EXIT

PORT="${PORT:-8091}"
python3 - "$PORT" <<'PY'
import json, sys
c = json.load(open("local/config.json"))
c.setdefault("bake", {}).update(samples=16, device="CPU", test_resolution=256)
c["llm"].update(api="openai", endpoint=f"http://127.0.0.1:{sys.argv[1]}", model="qwen3.6-35b-a3b")
json.dump(c, open("local/config.json", "w"), indent=1)
PY

F="python3 bin/af.py"
stop() { [ "${STOP_AFTER:-}" = "$1" ] && { echo "STOPPED after $1"; exit 0; } || true; }
expect_fail() { if "$@"; then echo "EXPECTED FAILURE: $*"; exit 1; fi; }

# ---- prototype and the person's review loop
$F new sentry --category prop --brief "gametest sentry"
J=jobs/001-sentry
cp tests/fixtures/sentry/blueprint.json $J/
$F scaffold 001
cp tests/fixtures/sentry/build.py $J/build.py
$F stubs 001
$F stubs 001 --tier final
$F check 001
$F assemble 001
expect_fail $F accept 001                  # not staged for review yet
$F stage 001 --review
test -f inbox/001-sentry/REVIEW.md
$F rework 001 --note "make the barrel longer"
test ! -d inbox/001-sentry
test -f $J/review/rev-1.md
$F stage 001 --review
$F accept 001
test -f $J/prototype/build.py
stop accept

# ---- final tier: four parts already written, Qwen (scripted) writes barrel@final and assembles
python3 - <<'PY'
import sys; sys.path.insert(0, "bin"); import blueprint as BP
p = "jobs/001-sentry/build.py"
src = open(p).read()
region = BP.get_region(src, "barrel@final")
stub = region.split("    sx, sy, sz")[0] + '    raise NotImplementedError("barrel@final")\n'
open(p, "w").write(BP.set_region(src, "barrel@final", stub))
PY
expect_fail $F check 001 --tier final          # barrel@final is a stub
python3 tests/mock_model.py "$PORT" & MOCK=$!
trap 'kill $MOCK 2>/dev/null; echo "work dir: $WORK"' EXIT
sleep 1
$F build 001 --tier final
grep -q 'return K.cylinder("barrel", sx / 2, sy, 10, "Y")' $J/build.py   # prototype region untouched
grep -q "def build_barrel_final" $J/build.py
test -f $J/final/sheet.png
stop final

# ---- deterministic stages
$F uv 001
test -f $J/final/uv/uv_main.png
stop uv
$F bake 001
stop bake
$F texture 001
stop texture
$F finalize 001
stop finalize
$F export 001
test -f $J/final/export/ue5/IMPORT.md
$F report 001
grep -q "## Final tier" $J/report.md
printf 'PASS\n- stand-in for the Claude verifier\n' > $J/verify.md
$F stage 001
test -f inbox/001-sentry/ue5/Meshes/SM_sentry.fbx
test -f inbox/001-sentry/review/sheet_textured.png
test -f inbox/001-sentry/sentry.blend
expect_fail $F accept 001                  # already accepted
$F publish 001
test -f library/prop/sentry/ue5/IMPORT.md
stop export

# every engine profile exports from the same finalized scene
for e in unity_urp unity_hdrp godot4 gltf; do
  python3 - "$e" <<'PY'
import json, sys
p = "jobs/001-sentry/blueprint.json"
bp = json.load(open(p)); bp["target"]["engine"] = sys.argv[1]; json.dump(bp, open(p, "w"), indent=1)
PY
  $F export 001
done
echo "GAMETEST OK"
[ -n "${KEEP:-}" ] || true
