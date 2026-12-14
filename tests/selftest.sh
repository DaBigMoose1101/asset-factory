#!/usr/bin/env bash
# End-to-end self-test with a scripted model server instead of Qwen.
# Verifies your Blender setup and the whole pipeline in about a minute, without a GPU model.
#
#   bash asset-factory/tests/selftest.sh                 # uses `blender` from PATH
#   BLENDER_PY=/path/to/venv/bin/python bash ...         # or bpy installed as a module
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
PORT="${PORT:-8089}"
cp -r "$SRC" "$WORK/asset-factory"
rm -rf "$WORK/asset-factory/jobs/"* "$WORK/asset-factory/library/"*
echo '{"jobs": {}}' > "$WORK/asset-factory/board.json"
rm -f "$WORK/asset-factory/local/usage.jsonl"
cd "$WORK/asset-factory"

python3 tests/mock_model.py "$PORT" & MOCK=$!
trap 'kill $MOCK 2>/dev/null; echo "work dir: $WORK"' EXIT
sleep 1

python3 - "$PORT" <<'PY'
import json, os, sys
c = json.load(open("local/config.json"))
c["llm"].update(api="openai", endpoint=f"http://127.0.0.1:{sys.argv[1]}", model="qwen3.6-35b-a3b")
if os.environ.get("BLENDER_PY"):
    c["blender"]["cmd"] = [os.environ["BLENDER_PY"], "{runner}"]
json.dump(c, open("local/config.json", "w"), indent=1)
PY

F="python3 bin/af.py"
$F ping
$F api-index
$F kitdoc
$F new lt_scout --category ground_vehicle --brief "self-test"
cp templates/light-tank.blueprint.json jobs/001-lt-scout/blueprint.json
$F scaffold 001
$F stubs 001                  # in real runs Opus refines the typed stubs before this
$F blockout 001
$F build 001 || true          # expected: ESCALATE gun_barrel (Qwen gives up)

# stand in for the Claude fixer
python3 - <<'PY'
import sys; sys.path.insert(0, "bin"); import blueprint as BP
p = "jobs/001-lt-scout/build.py"
code = '''def build_gun_barrel(bp: PartSpec) -> Object:
    """Fixer: barrel with bore, fume extractor and muzzle brake.

    Input:  bp size
    Output: one closed mesh Object
    Build:  tube + extractor + brake
    """
    sx, sy, sz = bp["size"]
    r_out = sx * 0.35
    bore = r_out * 0.6
    brake_len = sy * 0.09
    tube_len = sy - brake_len * 0.7
    barrel = K.tube("barrel", r_out, bore, tube_len, 16, axis="Y")
    K.move(barrel, 0, sy / 2 - tube_len / 2, 0)
    extractor = K.tube("extractor", sx / 2, bore, sy * 0.12, 16, axis="Y")
    K.move(extractor, 0, -sy / 2 + sy / 3, 0)
    brake = K.box("brake", (sx, brake_len, sz * 0.8), bevel=0.01)
    K.move(brake, 0, -sy / 2 + brake_len / 2, 0)
    bore_cut = K.cylinder("bore_cut", bore, brake_len * 1.2, 12, axis="Y")
    K.move(bore_cut, 0, -sy / 2 + brake_len / 2, 0)
    K.boolean(brake, bore_cut)
    return K.join("gun_barrel", [barrel, extractor, brake])
'''
src = open(p).read()
new = BP.set_region(src, "gun_barrel", code)
open(p, "w").write(new)
PY
$F fixed 001 gun_barrel
$F build 001                  # Qwen assembly session
$F assemble 001
$F audit 001
$F prep 001
$F report 001
printf 'PASS\n- stand-in for the Claude verifier\n' > jobs/001-lt-scout/verify.md
$F stage 001
ls inbox/001-lt-scout
$F publish 001
$F stats
echo "SELFTEST OK - sheet: $WORK/asset-factory/jobs/001-lt-scout/sheet.png"
