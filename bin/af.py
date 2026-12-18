#!/usr/bin/env python3
"""Asset factory CLI. Standard library only. Run from anywhere.

  af.py doctor                         check model server, Blender, API index
  af.py api-index | kitdoc             rebuild the API index / kit reference
  af.py new <slug> --category C [--brief TEXT] [--image PATH] [--engine E]
  af.py scaffold <job>                 validate blueprint.json, add typed stubs for new parts
  af.py stubs <job>                    validate the planner's typed stub contracts
  af.py blockout <job>                 boxes from the blueprint + assembly checks + render
  af.py build <job> [--part ID] [--note TEXT] [--no-assembly] [--budget SEC]
                                       Qwen worker sessions: one per part, then an assembly session
  af.py check <job> [--part ID]        run checks only
  af.py lint <job> <part>              lint one part region
  af.py fixed <job> <part>             record a part Claude wrote (lint + check + mark pass)
  af.py assemble <job>                 build everything, save assembled.blend, render sheets
  af.py audit <job>                    flag code smells the checks cannot see
  af.py prep <job>                     optimise and export (deterministic)
  af.py report <job>                   write report.md
  af.py stage <job> [--review]         copy the asset into inbox/<job>/ for the human
                                       --review: prototype renders + .blend for the review loop
  af.py rework <job> --note TEXT       the person wants changes (prototype, or final once accepted)
  af.py accept <job> [--note TEXT]     the person accepted the prototype: freeze it, final tier next
  af.py publish <job>                  human approved: copy into library/, clear the inbox entry
  af.py mark <job> [--stage S] [--needs-human yes|no]
  af.py status <job> | stats | ping

Final tier (after accept; the blueprint has a `target` block):
  af.py scaffold | stubs --tier final | build --tier final | check --tier final | assemble --tier final
  af.py uv <job>                       unwrap per texture set + lightmap UVs, UV checks (final/uv/)
  af.py bake <job>                     high-poly + normal/AO/curvature bakes on the GPU (final/bake/)
  af.py texture <job>                  look preset -> PBR texture sets, game materials (final/textures/)
  af.py finalize <job>                 triangulate, collision, sockets, LODs (silhouette-gated), rig
  af.py export <job>                   engine profile export + re-import checks (final/export/<engine>/)
  af.py produce <job> [--from STAGE]   uv -> bake -> texture -> finalize -> export

Every command prints a few short lines. Details live in files under the job.
Exit codes: 0 ok, 1 failure, 2 usage/setup error, 3 time budget ran out (rerun to continue).
"""
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import time

BIN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BIN)
sys.path.insert(0, BIN)

import apilint  # noqa: E402
import blueprint as BP  # noqa: E402
import llm  # noqa: E402
import worker  # noqa: E402

CONFIG = os.path.join(ROOT, "local", "config.json")
BOARD = os.path.join(ROOT, "board.json")
USAGE = os.path.join(ROOT, "local", "usage.jsonl")
LIVE = os.path.join(ROOT, "local", "live.txt")
INBOX = os.path.join(ROOT, "inbox")
KIT = os.path.join(ROOT, "blender", "afkit.py")
RUNNER = os.path.join(ROOT, "blender", "runner.py")
INDEX = os.path.join(ROOT, "local", "api_index.json")
DRIFT = os.path.join(ROOT, "local", "drift.json")


# ------------------------------------------------------------------ utilities

def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, path)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


CFG = load(CONFIG, {})


def die(msg, code=2):
    print(f"ERROR {msg}")
    sys.exit(code)


def job_dir(ref):
    if os.path.isdir(ref):
        return os.path.abspath(ref)
    jobs = os.path.join(ROOT, "jobs")
    hits = [d for d in sorted(os.listdir(jobs)) if d == ref or d.startswith(ref)]
    if not hits:
        die(f"no job matching {ref!r} in {jobs}")
    return os.path.join(jobs, hits[0])


def jid(job):
    return os.path.basename(job)


def board_update(job, **fields):
    board = load(BOARD, {"jobs": {}})
    entry = board["jobs"].setdefault(jid(job), {"id": jid(job)})
    parts = fields.pop("parts", None)
    if parts:
        entry.setdefault("parts", {}).update(parts)
    entry.update(fields)
    entry["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
    board["updated"] = entry["updated"]
    save(BOARD, board)


def log_usage(**rec):
    rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(USAGE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


TIERS = ("prototype", "final")


def state_path(job, tier="prototype"):
    return os.path.join(job, "parts_final.json" if tier == "final" else "parts.json")


def set_part(job, state, pid, tier="prototype", **fields):
    state[pid].update(fields)
    save(state_path(job, tier), state)
    board_update(job, parts={BP.region_id(pid, tier): {k: state[pid].get(k) for k in ("status", "owner", "attempts")}})


def tier_dir(job, tier, *sub):
    """Where a tier keeps its assembly output: the job folder for the prototype, final/ for the final tier."""
    base = os.path.join(job, "final") if tier == "final" else job
    return os.path.join(base, *sub)


# ------------------------------------------------------------------ blender

def blender(mode, job=None, parts=(), out=None, timeout=None, extra=(), tier="prototype"):
    cmd = [c.replace("{runner}", RUNNER) for c in CFG["blender"]["cmd"]]
    cmd += [mode, "--out", out, "--config", CONFIG] + list(extra)
    if job:
        cmd += ["--job", job]
    if tier == "final" or any(p.endswith(BP.FINAL) for p in parts):
        cmd += ["--tier", "final"]
    for p in parts:
        cmd += ["--part", BP.base_id(p)]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout or CFG["blender"].get("timeout_s", 180))
    except subprocess.TimeoutExpired:
        return {"crash": f"Blender timed out after {timeout or CFG['blender'].get('timeout_s', 180)} s"}
    except FileNotFoundError:
        die(f"cannot start Blender with {cmd[0]!r}; set blender.cmd in local/config.json")
    logdir = os.path.join(job, "logs") if job else os.path.join(ROOT, "local")
    os.makedirs(logdir, exist_ok=True)
    write(os.path.join(logdir, f"blender-{mode}.log"),
          f"$ {' '.join(cmd)}\n# {time.time() - t0:.1f}s exit {proc.returncode}\n"
          f"--- stdout\n{proc.stdout[-20000:]}\n--- stderr\n{proc.stderr[-20000:]}")
    if mode == "dump-api":
        return {"ok": proc.returncode == 0 and os.path.exists(out), "stdout": proc.stdout}
    res = load(out)
    if res is None:
        tail = (proc.stderr or proc.stdout)[-1500:]
        return {"crash": f"runner wrote no result (exit {proc.returncode}). Log tail:\n{tail}"}
    return res


# ------------------------------------------------------------------ shared helpers

def kit():
    return apilint.kit_signatures(KIT)


def lint_code(code, pid):
    return apilint.lint(code or "", BP.fn_name(pid), kit(), apilint.load_drift(DRIFT), load(INDEX))


PART_KEYS = ("id", "size", "desc", "features", "material", "max_tris", "open", "rotation", "notes")


def part_view(part):
    return json.dumps({k: part[k] for k in PART_KEYS if k in part})


def neighbours(bp, part):
    by_id = {p["id"]: p for p in bp["parts"]}
    lines = []
    tgt = part.get("attach_to")
    if tgt in by_id:
        lines.append(f"- this part sits against {tgt} (size {by_id[tgt]['size']})")
    for p in bp["parts"]:
        if p.get("attach_to") == part["id"]:
            lines.append(f"- {p['id']} (size {p['size']}) attaches to this part and is built separately")
    return "\n".join(lines) or "- none"


def check_part(job, pid):
    """pid may be a region id: `<part>@final` checks the part's final-tier function."""
    out = os.path.join(job, "parts", pid, "last_run.json")
    res = blender("parts", job, parts=[pid], out=out)
    if res.get("crash"):
        return {"id": pid, "status": "error", "error": res["crash"][-1500:], "checks": []}
    return res["parts"][0]


# ------------------------------------------------------------------ commands

def cmd_ping(_a):
    ok, msg = llm.ping(CFG["llm"])
    print(("OK " if ok else "ERROR ") + msg)
    return 0 if ok else 1


def cmd_doctor(a):
    rc = cmd_ping(a)
    out = os.path.join(ROOT, "local", "_doctor.json")
    t0 = time.time()
    res = blender("dump-api", out=out, timeout=300)
    if res.get("ok"):
        idx = load(out)
        print(f"OK Blender {idx['blender']} (Python {idx['python']}) in {time.time() - t0:.1f}s")
        os.remove(out)
    else:
        print("ERROR Blender did not run; see local/blender-dump-api.log")
        rc = 1
    if not os.path.exists(INDEX):
        print("WARN no local/api_index.json yet; run: af.py api-index")
    else:
        print(f"OK API index for Blender {load(INDEX)['blender']}")
    return rc


def cmd_api_index(_a):
    res = blender("dump-api", out=INDEX, timeout=300)
    if not res.get("ok"):
        die("Blender failed to dump the API; see local/blender-dump-api.log", 1)
    idx = load(INDEX)
    print(f"OK API index: Blender {idx['blender']}, {len(idx['names'])} names, "
          f"{len(idx['modifier_types'])} modifier types")
    return 0


def cmd_kitdoc(_a):
    path = os.path.join(ROOT, "local", "kit_reference.md")
    write(path, "# afkit reference (generated)\n\n```\n" + apilint.kit_reference(kit()) + "\n```\n")
    print(f"OK wrote {os.path.relpath(path, ROOT)}")
    return 0


def cmd_new(a):
    if not BP.SLUG.match(a.slug):
        die("slug must be lowercase letters, digits and _")
    jobs = os.path.join(ROOT, "jobs")
    os.makedirs(jobs, exist_ok=True)
    nums = [int(d.split("-")[0]) for d in os.listdir(jobs) if d[:3].isdigit()]
    job = os.path.join(jobs, f"{(max(nums) + 1 if nums else 1):03d}-{a.slug.replace('_', '-')}")
    os.makedirs(os.path.join(job, "parts"))
    if a.engine and a.engine not in BP.ENGINES:
        die(f"engine must be one of {sorted(BP.ENGINES)}")
    write(os.path.join(job, "brief.md"), f"# {a.slug}\n\ncategory: {a.category}\n"
          + (f"engine: {a.engine}\n" if a.engine else "") + f"\n{a.brief or ''}\n")
    if a.image:
        ext = os.path.splitext(a.image)[1].lower() or ".png"
        shutil.copy(a.image, os.path.join(job, "concept" + ext))
    board_update(job, asset=a.slug, category=a.category, stage="plan", phase="plan", needs_human=False,
                 **({"engine": a.engine} if a.engine else {}))
    print(f"OK {jid(job)}")
    return 0


def cmd_scaffold(a):
    job = job_dir(a.job)
    bp = load(os.path.join(job, "blueprint.json"))
    if bp is None:
        die("no blueprint.json in job")
    errs, warns = BP.validate(bp)
    for w in warns:
        print(f"WARN {w}")
    if errs:
        for e in errs:
            print(f"ERROR {e}")
        return 1
    build = os.path.join(job, "build.py")
    src = read(build) if os.path.exists(build) else None
    new_src, state, final_state = BP.scaffold(bp, src, load(state_path(job), {}),
                                              load(state_path(job, "final"), {}))
    write(build, new_src)
    save(state_path(job), state)
    if final_state:
        save(state_path(job, "final"), final_state)
        fresh_final = [pid for pid, s in final_state.items() if s["status"] == "stub"]
        board_update(job, parts={BP.region_id(pid, "final"): {"status": s["status"], "owner": s["owner"],
                                                               "attempts": s["attempts"]}
                                 for pid, s in final_state.items()})
        if fresh_final:
            print(f"OK final tier: typed stubs to refine: {', '.join(BP.region_id(p, 'final') for p in fresh_final)}")
    os.makedirs(os.path.join(job, "parts"), exist_ok=True)
    owners = {}
    for s in state.values():
        owners[s["owner"]] = owners.get(s["owner"], 0) + 1
    fresh = [pid for pid, s in state.items() if s["status"] == "stub"]
    board_update(job, asset=bp["asset"], category=bp["category"], stage="scaffold",
                 parts={pid: {"status": s["status"], "owner": s["owner"], "attempts": s["attempts"]}
                        for pid, s in state.items()})
    print(f"OK {jid(job)}: {len(state)} parts " + " ".join(f"{k}={v}" for k, v in sorted(owners.items()))
          + (f". Typed stubs to refine: {', '.join(fresh)}" if fresh else ""))
    return 0


def cmd_stubs(a):
    job = job_dir(a.job)
    bp = load(os.path.join(job, "blueprint.json"))
    if a.tier == "final" and not BP.has_final(bp):
        die("the blueprint has no target block yet: plan the final tier first", 1)
    problems = BP.check_stubs(read(os.path.join(job, "build.py")), bp, a.tier)
    for p in problems:
        print(f"ERROR {p}")
    if not problems:
        board_update(job, stage="stubs")
    print(f"{'OK' if not problems else 'FAIL'} stubs {jid(job)}: {len(problems)} problems")
    return 0 if not problems else 1


def cmd_blockout(a):
    job = job_dir(a.job)
    out = os.path.join(job, "blockout", "blockout.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    res = blender("blockout", job, out=out)
    if res.get("crash"):
        die(f"blockout crashed:\n{res['crash'][-1500:]}", 1)
    bad = [c for c in res.get("assembly", []) if not c["ok"]]
    board_update(job, stage="blockout", blockout="blockout/blockout_parts.png")
    for c in bad:
        print(f"FAIL {c['name']}: {c['detail']}")
    print(f"{'OK' if not bad else 'FAIL'} blockout {jid(job)}: {len(res.get('parts', []))} parts, "
          f"{len(bad)} assembly issues, image blockout/blockout_parts.png")
    return 0 if not bad else 1


def prototype_code(job, pid):
    """The accepted prototype's function for a part (prototype/ snapshot, else the live build.py)."""
    for path in (os.path.join(job, "prototype", "build.py"), os.path.join(job, "build.py")):
        if os.path.exists(path):
            code = BP.get_region(read(path), pid)
            if code and "NotImplementedError" not in code:
                return code
    return None


def part_brief(job, bp, part, note, tier="prototype"):
    rid = BP.region_id(part["id"], tier)
    region = BP.get_region(read(os.path.join(job, "build.py")), rid)
    started = "NotImplementedError" not in region
    view = BP.final_view(bp, part) if tier == "final" else part
    lines = [f"Job folder: {jid(job)}. Asset: {bp['asset']} ({bp['category']}). Style: {bp.get('style', '')}",
             ""]
    if tier == "final":
        tgt = bp.get("target", {})
        lines += [f"FINAL TIER ({tgt.get('tier', 'mid')}, for {tgt.get('engine', '?')}). The prototype of this "
                  "part was accepted by the person. You now build the game mesh: the same silhouette, "
                  "proportions and envelope, with the final contract's detail and budget. Its UVs and "
                  "textures are made by scripts afterwards, so build clean shapes: no texture work, no "
                  "materials unless the contract asks.", ""]
    lines += [f"Your part: `{rid}`. Implement `{BP.fn_name(rid)}` in build.py, in place, "
              f"between `# FACTORY:BEGIN {rid}` and `# FACTORY:END {rid}`.",
              "The planner wrote this typed contract; keep the signature and docstring:" if not started
              else "Current code (it already exists; improve it rather than starting over unless it is hopeless):",
              "```python", region.strip(), "```",
              f"Blueprint entry: {part_view(view)}",
              f"Neighbours:\n{neighbours(bp, part)}"]
    if tier == "final":
        proto = prototype_code(job, part["id"])
        if proto:
            lines += ["", f"Accepted prototype `{BP.fn_name(part['id'])}` (the shape reference; you may start from "
                      f"it, renamed to `{BP.fn_name(rid)}`, and refine it):", "```python", proto.strip(), "```"]
    twin = part.get("same_as")
    twin_code = os.path.join(job, "parts", BP.region_id(twin, tier) if twin else "-", "good.py")
    if twin and not started and os.path.exists(twin_code):
        lines += ["", f"`{BP.region_id(twin, tier)}` has the same contract and already passes. Its code is below: "
                  f"reuse it, renaming the function to `{BP.fn_name(rid)}` and keeping your own docstring, "
                  "then run_checks.", "```python", read(twin_code).strip(), "```"]
    if note:
        lines += ["", f"Note from the coordinator (this is a rework): {note}"]
    lines += ["", "Work loop: write the function (replace_function or edit_file) -> read the lint result -> "
              "run_checks -> fix -> render if you want to look at it -> finish with a one-line summary. "
              "Call give_up only if the contract itself is impossible."]
    return "\n".join(lines)


def assembly_brief(job, bp, qwen_parts, tier="prototype"):
    by_id = {p["id"]: p for p in bp["parts"]}
    desc = "\n".join(f"- {pid}: {by_id[pid].get('desc', '')[:160]}" for pid in by_id
                     if by_id[pid].get("role", "visual") == "visual")
    final = tier == "final"
    rids = [BP.region_id(pid, tier) for pid in qwen_parts]
    return (f"Job folder: {jid(job)}. Asset: {bp['asset']} ({bp['category']}). Style: {bp.get('style', '')}\n"
            f"Description: {bp.get('desc', '')}\n\nParts:\n{desc}\n\n"
            + ("FINAL TIER: these are the game meshes built from the accepted prototype. Compare the sheet "
               "with the prototype: the silhouette must match it, with more detail.\n\n" if final else "")
            + "Every part passes its own checks. Now assemble the asset and check it as a whole:\n"
            "1. Call assemble. It builds all parts in Blender, saves the assembled .blend, runs the assembly "
            "checks and shows you a render sheet with one colour per part.\n"
            "2. If every assembly check passes and the sheet matches the description, call finish right away.\n"
            "   Otherwise fix clear problems inside these functions: "
            f"{', '.join(rids)}. Look at one with read_part(part) (never read all of build.py: it is "
            "long and fills your memory). Re-run run_checks for any part you change, then assemble again.\n"
            "3. Sizes and positions come from the blueprint, which you cannot edit. If a whole part is the wrong "
            "size or in the wrong place, or an assembly check fails because of placement, call give_up with "
            "'blueprint: <what to change>'.\n"
            + ("4. Call finish when it looks right and every check passes." if final else
               "4. Call finish when it looks right and every check passes. Do not polish: this is a prototype."))


def run_session(job, bp, kind, parts, note, deadline, tier="prototype"):
    rids = [BP.region_id(p, tier) for p in parts]
    sess = worker.Session(sys.modules[__name__], job, bp, CFG, kind, rids, note, tier=tier)
    if kind == "part":
        part = next(p for p in bp["parts"] if p["id"] == parts[0])
        brief = part_brief(job, bp, part, note, tier)
        system = worker.system_prompt(sys.modules[__name__], "worker")
    else:
        brief = assembly_brief(job, bp, parts, tier)
        system = worker.system_prompt(sys.modules[__name__], "assembler")
    if tier == "final":
        system += "\n\n" + worker.final_prompt(sys.modules[__name__])
    try:
        res = sess.run(system, brief, deadline)
    except llm.LLMError as exc:
        die(str(exc), 2)
    log_usage(job=jid(job), part=rids[0] if kind == "part" else "*", role="worker", kind=kind, tier=tier,
              steps=res["steps"], tokens_in=res["tokens_in"], tokens_out=res["tokens_out"],
              seconds=res["seconds"], outcome=res["outcome"], summary=res["summary"][:300])
    return res


def cmd_build(a):
    job = job_dir(a.job)
    tier = a.tier
    bp = load(os.path.join(job, "blueprint.json"))
    if tier == "final" and not BP.has_final(bp):
        die("the blueprint has no target block yet: plan the final tier first", 1)
    if tier == "final" and not os.path.isdir(os.path.join(job, "prototype")):
        die("the prototype is not accepted yet (af.py accept)", 1)
    state = load(state_path(job, tier))
    if not state:
        die("run scaffold first")
    stub_problems = BP.check_stubs(read(os.path.join(job, "build.py")), bp, tier)
    if stub_problems:
        for p in stub_problems:
            print(f"ERROR {p}")
        die(f"fix the typed stubs first (af.py stubs --tier {tier})", 1)
    deadline = time.time() + (a.budget or 1e9)
    board_update(job, stage="build" if tier == "prototype" else "final-build")
    if a.part and a.note:                       # rework: reopen the named parts
        for pid in a.part:
            set_part(job, state, BP.base_id(pid), tier, status="rework", owner="qwen")
    only = {BP.base_id(p) for p in a.part} if a.part else None
    todo = [p["id"] for p in bp["parts"] if (not only or p["id"] in only)
            and state[p["id"]]["owner"] == "qwen" and state[p["id"]]["status"] not in ("pass", "escalated")]
    budget_hit = False
    for pid in todo:
        rid = BP.region_id(pid, tier)
        if time.time() > deadline:
            budget_hit = True
            break
        set_part(job, state, pid, tier, status="working", attempts=state[pid]["attempts"] + 1)
        res = run_session(job, bp, "part", [pid], a.note or "", deadline, tier)
        if res["outcome"] == "pass":
            write(os.path.join(job, "parts", rid, "good.py"), BP.get_region(read(os.path.join(job, "build.py")), rid))
            set_part(job, state, pid, tier, status="pass")
        elif res["outcome"] == "budget":
            set_part(job, state, pid, tier, status="stub" if state[pid]["attempts"] <= 1 else "rework")
            budget_hit = True
        else:
            set_part(job, state, pid, tier, status="escalated")
            save(os.path.join(job, "parts", rid, "escalation.json"), res)
        print(f"{res['outcome'].upper():12s} {rid}: {res['steps']} tool rounds, {res['tokens_out']} tokens, "
              f"{res['seconds'] / 60:.1f} min" + (f" - {res['summary'][:120]}" if res["outcome"] != "pass" else ""))
        if budget_hit:
            break
    others = [pid for pid, s in state.items() if s["owner"] in ("auto", "claude", "claude-fallback")
              and s["status"] not in ("pass",) and (not only or pid in only)]
    if others and not budget_hit:
        res = blender("parts", job, parts=others, out=os.path.join(job, "logs", f"others-{tier}.json"), tier=tier)
        for rec in res.get("parts", []):
            new = "pass" if rec["status"] == "pass" else ("stub" if rec["status"] == "missing" else "fail")
            set_part(job, state, rec["id"], tier, status=new)
            if rec["status"] != "pass":
                print(f"{'FAIL':12s} {BP.region_id(rec['id'], tier)} ({state[rec['id']]['owner']}): "
                      + (rec.get("error", "").splitlines()[-1:] or ["checks failed"])[0])
    if budget_hit:
        print(f"BUDGET {jid(job)}: rerun build to continue")
        return 3
    esc = [BP.region_id(pid, tier) for pid, s in state.items() if s["status"] == "escalated"]
    waiting = [BP.region_id(pid, tier) for pid, s in state.items()
               if s["status"] != "pass" and BP.region_id(pid, tier) not in esc]
    if esc or waiting:
        msg = (f"Needs Claude: {', '.join(esc)}" if esc else "") + \
              (f"{'; ' if esc else ''}not passing: {', '.join(waiting)}" if waiting else "")
        print(f"ESCALATE {jid(job)}: {msg}")
        return 1
    if a.no_assembly:
        print(f"OK {jid(job)}: all {tier} parts pass")
        return 0
    board_update(job, stage="assembly" if tier == "prototype" else "final-assembly")
    qwen_parts = [pid for pid, s in state.items() if s["owner"] == "qwen"]
    res = run_session(job, bp, "assembly", qwen_parts, "", deadline, tier)
    board_update(job, assembly=res["outcome"])
    if res["outcome"] == "pass":
        for pid in qwen_parts:
            rid = BP.region_id(pid, tier)
            write(os.path.join(job, "parts", rid, "good.py"), BP.get_region(read(os.path.join(job, "build.py")), rid))
        for name in ("sheet.png", "sheet_parts.png"):   # same place af.py assemble puts them, for stage
            src = tier_dir(job, tier, "assembly", name)
            if os.path.exists(src):
                shutil.copy(src, tier_dir(job, tier, name))
        board_update(job, stage="checked" if tier == "prototype" else "final-checked",
                     **({"sheet": os.path.relpath(os.path.join(job, "sheet.png"), ROOT)} if tier == "prototype"
                        else {"final_sheet": os.path.relpath(tier_dir(job, tier, "sheet.png"), ROOT)}))
        print(f"ASSEMBLED {jid(job)} ({tier}): {res['steps']} tool rounds, {res['seconds'] / 60:.1f} min - "
              f"{res['summary'][:160]}")
        return 0
    save(tier_dir(job, tier, "assembly", "escalation.json"), res)
    print(f"ASSEMBLY-{res['outcome'].upper()} {jid(job)} ({tier}): {res['summary'][:200]}")
    return 3 if res["outcome"] == "budget" else 1


def cmd_check(a):
    job = job_dir(a.job)
    tier = a.tier
    state = load(state_path(job, tier), {})
    out = os.path.join(job, "logs", f"check-{tier}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    res = blender("parts", job, parts=a.part or [], out=out, tier=tier)
    if res.get("crash"):
        die(f"runner crashed:\n{res['crash'][-1500:]}", 1)
    bad_parts = [r for r in res["parts"] if r["status"] != "pass"]
    bad_asm = [c for c in res.get("assembly", []) if not c["ok"]]
    for r in res["parts"]:
        if r["id"] in state:
            new = "pass" if r["status"] == "pass" else state[r["id"]]["status"] \
                if state[r["id"]]["status"] == "escalated" else "fail"
            set_part(job, state, r["id"], tier, status=new)
    for r in bad_parts:
        first = r.get("error", "").splitlines()[-1:] or \
            [c["name"] + ": " + c["detail"] for c in r["checks"] if not c["ok"]][:1]
        print(f"FAIL part {BP.region_id(r['id'], tier)}: {first[0] if first else r['status']}")
    for c in bad_asm:
        print(f"FAIL assembly {c['name']}: {c['detail']}")
    tris = res.get("assembly_stats", {}).get("tris_visual")
    ok = not bad_parts and not bad_asm
    if ok and not a.part:
        board_update(job, stage="checked" if tier == "prototype" else "final-checked",
                     **({"tris": tris} if tier == "prototype" else {"tris_final": tris}))
    print(f"{'OK' if ok else 'FAIL'} check {jid(job)} ({tier}): {len(res['parts']) - len(bad_parts)}/"
          f"{len(res['parts'])} parts pass" + (f", {tris} tris" if tris else "")
          + (f", {len(bad_asm)} assembly issues" if bad_asm else ""))
    return 0 if ok else 1


def cmd_fixed(a):
    """Record a part written by Claude (escalation or owner=claude): lint, check, mark pass.
    The part may be a region id: `<part>@final` records the final-tier function."""
    job = job_dir(a.job)
    tier = "final" if a.part.endswith(BP.FINAL) else "prototype"
    pid = BP.base_id(a.part)
    state = load(state_path(job, tier))
    code = BP.get_region(read(os.path.join(job, "build.py")), a.part)
    if code is None:
        die(f"no FACTORY region for {a.part}")
    lint = lint_code(code, a.part)
    for e in lint["errors"]:
        print(f"ERROR lint {e}")
    if lint["errors"]:
        return 1
    rec = check_part(job, a.part)
    if rec["status"] != "pass":
        print(f"FAIL {a.part}: " + (rec.get("error", "").splitlines()[-1:] or
                                     [c["name"] + ": " + c["detail"] for c in rec["checks"] if not c["ok"]])[0])
        return 1
    write(os.path.join(job, "parts", a.part, "good.py"), code)
    owner = "claude" if state[pid]["owner"] == "claude" else "claude-fallback"
    set_part(job, state, pid, tier, status="pass", owner=owner)
    log_usage(job=jid(job), part=a.part, role="claude", kind="fix", tier=tier, tokens_in=0, tokens_out=0,
              seconds=0, finish="stop", outcome="pass")
    print(f"PASS {a.part} recorded as {owner}")
    return 0


def cmd_lint(a):
    job = job_dir(a.job)
    code = BP.get_region(read(os.path.join(job, "build.py")), a.part)
    if code is None:
        die(f"no region for {a.part}")
    res = lint_code(code, a.part)
    for e in res["errors"]:
        print(f"ERROR {e}")
    for w in res["warnings"]:
        print(f"WARN {w}")
    print(f"{'OK' if not res['errors'] else 'FAIL'} lint {a.part}: "
          f"{len(res['errors'])} errors, {len(res['warnings'])} warnings")
    return 0 if not res["errors"] else 1


def cmd_assemble(a):
    job = job_dir(a.job)
    tier = a.tier
    res = blender("render", job, out=tier_dir(job, tier, "assembly", "final.json"),
                  extra=["--save", tier_dir(job, tier, "assembled.blend")],
                  timeout=CFG["blender"].get("render_timeout_s", 600), tier=tier)
    if res.get("crash"):
        die(f"assemble crashed:\n{res['crash'][-1500:]}", 1)
    for name in ("sheet.png", "sheet_parts.png"):
        shutil.copy(tier_dir(job, tier, "assembly", name), tier_dir(job, tier, name))
    bad = [r["id"] for r in res["parts"] if r["status"] != "pass"]
    asm = [c for c in res.get("assembly", []) if not c["ok"]]
    key = "sheet" if tier == "prototype" else "final_sheet"
    board_update(job, **{key: os.path.relpath(tier_dir(job, tier, "sheet.png"), ROOT)})
    for c in asm:
        print(f"FAIL assembly {c['name']}: {c['detail']}")
    where = os.path.relpath(tier_dir(job, tier), job) if tier == "final" else "."
    print(f"{'OK' if not bad and not asm else 'FAIL'} assembled {jid(job)} ({tier}): {where}/assembled.blend, "
          f"sheet.png, sheet_parts.png" + (f"; failing parts: {', '.join(bad)}" if bad else ""))
    return 0 if not bad and not asm else 1


def cmd_audit(a):
    """Cheap flags for problems the geometry checks cannot see. A pointer for review, not a verdict."""
    job = job_dir(a.job)
    bp = load(os.path.join(job, "blueprint.json"))
    state = load(state_path(job), {})
    src = read(os.path.join(job, "build.py"))
    res = blender("parts", job, out=os.path.join(job, "logs", "audit.json"))
    stats = {r["id"]: r.get("stats", {}) for r in res.get("parts", [])}
    flags = []
    for p in bp["parts"]:
        pid = p["id"]
        if state.get(pid, {}).get("owner") == "auto":
            continue
        code = BP.get_region(src, pid) or ""
        st = stats.get(pid, {})
        if "NotImplementedError" in code:
            flags.append((pid, "still a stub"))
            continue
        try:
            tree = ast.parse(code)
        except SyntaxError:
            flags.append((pid, "does not parse"))
            continue
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        calls = {apilint._dotted(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
        if "bp" not in names:
            flags.append((pid, "never reads bp: dimensions are hard-coded"))
        if "K.fit" in calls:
            flags.append((pid, "uses K.fit to force the size (may stretch details)"))
        if any(isinstance(n, ast.ExceptHandler) for n in ast.walk(tree)):
            flags.append((pid, "has try/except (could hide a failure)"))
        box_vol = p["size"][0] * p["size"][1] * p["size"][2]
        if p.get("features") and st.get("faces", 99) <= 6 and abs(st.get("volume", 0) / box_vol - 1) < 0.03:
            flags.append((pid, f"is a plain box ({st.get('faces')} faces) but lists {len(p['features'])} features"))
        if p.get("max_tris") and st.get("tris", 0) > 0.9 * p["max_tris"]:
            flags.append((pid, f"{st['tris']} tris is over 90 % of its {p['max_tris']} budget"))
        if len(code.splitlines()) > 120:
            flags.append((pid, f"{len(code.splitlines())} lines, unusually long"))
    for pid, why in flags:
        print(f"FLAG {pid}: {why}")
    print(f"OK audit {jid(job)}: {len(flags)} flags")
    return 0


def cmd_prep(a):
    job = job_dir(a.job)
    out = os.path.join(job, "export", "prep.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    res = blender("prep", job, out=out, timeout=CFG["blender"].get("render_timeout_s", 600))
    if res.get("crash"):
        die(f"prep failed:\n{res['crash'][-1500:]}", 1)
    m = res["metrics"]
    board_update(job, stage="prepped", tris=m["lod_tris"].get("LOD0"))
    print(f"OK prep {jid(job)}: LOD tris {m['lod_tris']}, {m['collision_hulls']} hulls, "
          f"{len(m['sockets'])} sockets, {len(m['components'])} components, "
          f"files: {', '.join(v['path'] for v in m['files'].values())}")
    return 0


GAME_STAGES = ("uv", "bake", "texture", "finalize", "export")


def _summary(mode, res):
    if mode == "uv":
        sets = res.get("uv", {}).get("sets", {})
        return "; ".join(f"{n}: {m['texel_px_per_m']} px/m at {m['resolution']} px, {m['utilisation_pct']} % used, "
                         f"{m['overlap_pct']} % overlap" for n, m in sets.items())
    return res.get("summary", "")


def run_game_stage(job, mode):
    bp = load(os.path.join(job, "blueprint.json"))
    if not BP.has_final(bp):
        die("the blueprint has no target block: plan the final tier first", 1)
    out = os.path.join(job, "final", mode, f"{mode}.json")
    t0 = time.time()
    res = blender(mode, job, out=out, timeout=CFG["blender"].get("stage_timeout_s", 3600))
    if res.get("crash"):
        print(f"ERROR {mode} crashed:\n{res['crash'][-1500:]}")
        return 1
    bad = [c for c in res.get("checks", []) if not c["ok"]]
    for c in bad:
        print(f"FAIL {mode} {c['name']}: {c['detail']}")
    extra = {}
    if mode == "texture" and res.get("texture", {}).get("sheet"):
        extra["textured"] = os.path.relpath(os.path.join(job, res["texture"]["sheet"]), ROOT)
    if mode == "finalize":
        extra["tris_final"] = res.get("finalize", {}).get("lod0_tris")
    board_update(job, stage=mode if not bad else f"{mode}-issues", phase=mode,
                 engine=res.get("engine"), **extra)
    print(f"{'OK' if not bad else 'FAIL'} {mode} {jid(job)} ({res.get('engine')}, {time.time() - t0:.0f}s): "
          f"{_summary(mode, res)}")
    return 0 if not bad else 1


def cmd_game_stage(a):
    return run_game_stage(job_dir(a.job), a.cmd)


def cmd_produce(a):
    """Run the deterministic chain after the final model: uv -> bake -> texture -> finalize -> export."""
    job = job_dir(a.job)
    for mode in GAME_STAGES[GAME_STAGES.index(a.start):]:
        rc = run_game_stage(job, mode)
        if rc and not a.keep_going:
            print(f"STOPPED at {mode}: fix it, then af.py produce {jid(job)} --from {mode}")
            return rc
    return 0


def final_report_lines(job, bp):
    """report.md sections for the game-ready stages (empty until the final tier exists)."""
    fstate = load(state_path(job, "final"), {})
    if not fstate:
        return []
    tgt = bp.get("target", {})
    lines = ["## Final tier", "", f"Engine {tgt.get('engine')}, tier {tgt.get('tier', 'mid')}, "
             f"texel target {tgt.get('texel_px_per_m', 512)} px/m, rig {bp.get('rig', 'none')}, "
             f"look {(bp.get('look') or {}).get('preset', 'clean_stylized')}.", "",
             "| part | owner | status | sessions | final budget |", "|---|---|---|---|---|"]
    by_id = {p["id"]: p for p in bp["parts"]}
    for pid, st in fstate.items():
        lines.append(f"| {pid}@final | {st.get('owner')} | {st.get('status')} | {st.get('attempts', 0)} | "
                     f"{BP.final_budget(bp, by_id[pid]) if pid in by_id else '-'} |")
    lines.append("")
    stage = lambda m: (load(os.path.join(job, "final", m, f"{m}.json")) or {})  # noqa: E731
    uvr = stage("uv").get("uv", {})
    for name, m in uvr.get("sets", {}).items():
        lines.append(f"- UV set {name}: {m['resolution']} px, {m['texel_px_per_m']} px/m, {m['utilisation_pct']} % used, "
                     f"{m['overlap_pct']} % overlap, density spread {m['density_spread']}")
    bk = stage("bake").get("bake", {})
    if bk:
        lines.append(f"- Bakes ({bk.get('device')}): " + "; ".join(
            f"{n}: " + ", ".join(f"{k} {v['coverage_pct']} %" for k, v in m.items() if isinstance(v, dict))
            for n, m in bk.get("sets", {}).items()))
    tx = stage("texture").get("texture", {})
    for n, m in tx.get("sets", {}).items():
        lines.append(f"- Texture set {n} ({m['material']}): {', '.join(m['maps'])}")
    fin = stage("finalize").get("finalize", {})
    if fin:
        lines.append(f"- LOD0 {fin['lod0_tris']} tris (budget {bp.get('budget', {}).get('tris_final', 'n/a')}); "
                     + ", ".join(f"LOD{lv['level']} {lv['tris']} tris IoU {lv['iou']}"
                                 for lv in fin.get("lods", {}).get("levels", [])))
        for g, gm in fin["groups"].items():
            lines.append(f"- {g}: {gm['tris']} tris, {gm['dims_m']} m, pivot {gm['pivot']}, parent {gm['parent']}")
        if fin.get("rig"):
            lines.append(f"- rig: {', '.join(fin['rig']['bones'])}")
    ex = stage("export")
    if ex.get("export"):
        bad = [c for c in ex.get("checks", []) if not c["ok"]]
        lines.append(f"- Export {ex['engine']}: {ex['export']['root']}, re-import "
                     f"{len(ex.get('checks', [])) - len(bad)}/{len(ex.get('checks', []))} checks pass")
    return lines + [""]


def cmd_report(a):
    job = job_dir(a.job)
    bp = load(os.path.join(job, "blueprint.json"))
    state = load(state_path(job), {})
    metrics = load(os.path.join(job, "export", "metrics.json"), {})
    usage = [json.loads(line) for line in open(USAGE)] if os.path.exists(USAGE) else []
    usage = [u for u in usage if u.get("job") == jid(job)]
    rows = [f"| {p['id']} | {p.get('role', 'visual')} | {state.get(p['id'], {}).get('owner')} | "
            f"{state.get(p['id'], {}).get('status')} | {state.get(p['id'], {}).get('attempts', 0)} |"
            for p in bp["parts"]]
    lines = [f"# Report: {bp['asset']} ({jid(job)})", "",
             f"Category: {bp['category']}. Style: {bp.get('style', '')}", "",
             "## Parts", "", "| part | role | owner | status | sessions |", "|---|---|---|---|---|", *rows, ""]
    sessions = [u for u in usage if u.get("role") == "worker"]
    if sessions:
        lines += ["## Qwen sessions", ""]
        for u in sessions:
            lines.append(f"- {u['kind']} {u['part']}: {u['outcome']}, {u.get('steps', 0)} tool rounds, "
                         f"{u['tokens_out']} tokens, {u['seconds'] / 60:.1f} min. {u.get('summary', '')[:160]}")
        lines.append("")
    for name in ("assembly/escalation.json",):
        esc = load(os.path.join(job, name))
        if esc:
            lines += ["## Assembly hand-off", "", f"- {esc.get('outcome')}: {esc.get('summary')}", ""]
    if metrics:
        lines += ["## Export", "", f"- LOD tris: {metrics['lod_tris']} (budget "
                  f"{bp.get('budget', {}).get('tris_lod0', 'n/a')})"]
        for g, gm in metrics["groups"].items():
            lines.append(f"- {g}: {gm['tris']} tris, {gm['dims_m']} m, pivot {gm['pivot']}, "
                         f"materials {gm['materials']}")
        lines.append(f"- collision hulls {metrics['collision_hulls']}, sockets {metrics['sockets']}, "
                     f"components {len(metrics['components'])}")
        lines.append("- files: " + ", ".join(f"{v['path']} ({v['kb']} KB)" for v in metrics["files"].values()))
        lines.append("")
    lines += final_report_lines(job, bp)
    if usage:
        lines += ["## Local model totals", "",
                  f"- {len(sessions)} sessions, {sum(u.get('steps', 0) for u in sessions)} tool rounds, "
                  f"{sum(u['tokens_out'] for u in usage)} output tokens, "
                  f"{sum(u['seconds'] for u in usage) / 60:.1f} min"]
    lines += ["", "Images: sheet.png (materials), sheet_parts.png (one colour per part). "
              "Scene: assembled.blend. Exports: export/."]
    write(os.path.join(job, "report.md"), "\n".join(lines) + "\n")
    print(f"OK wrote {jid(job)}/report.md")
    return 0


INBOX_FILES = ("sheet.png", "sheet_parts.png", "report.md", "verify.md", "spec.md", "blueprint.json",
               "build.py", "assembled.blend")
REVIEW_FILES = ("sheet.png", "sheet_parts.png", "verify.md", "spec.md", "blueprint.json", "assembled.blend")
REVIEW_MARK = ".prototype-review"
# The job's life: plan -> prototype -> review (<-> rework) -> final -> uv -> bake -> texture -> finalize
# -> export -> inbox -> done. Sub-stages (scaffold, stubs, blockout, build, assembly, checked) belong to
# prototype or final; board.json records the current one in `stage` and the phase in `phase`.
PHASES = ("plan", "prototype", "review", "final", "uv", "bake", "texture", "finalize", "export", "inbox", "done")


def _verdict(job):
    path = os.path.join(job, "verify.md")
    if not os.path.exists(path):
        return ""
    lines = [ln.strip().strip("*#").strip() for ln in read(path).splitlines()]
    return next((ln for ln in lines if ln.split(" ")[0] in ("PASS", "ISSUES")), lines[0] if lines else "")


def review_round(job):
    d = os.path.join(job, "review")
    if not os.path.isdir(d):
        return 0
    return len([f for f in os.listdir(d) if re.match(r"rev-\d+\.md$", f)])


def cmd_stage(a):
    job = job_dir(a.job)
    dest = os.path.join(INBOX, jid(job))
    if getattr(a, "review", False):
        if not os.path.exists(os.path.join(job, "sheet.png")):
            die("assemble the prototype first (no sheet.png)", 1)
        if os.path.exists(dest):
            shutil.rmtree(dest)
        os.makedirs(dest)
        for f in REVIEW_FILES:
            if os.path.exists(os.path.join(job, f)):
                shutil.copy(os.path.join(job, f), dest)
        for f in ("blockout_parts.png",):
            src = os.path.join(job, "blockout", f)
            if os.path.exists(src):
                shutil.copy(src, dest)
        rnd = review_round(job)
        if rnd:
            shutil.copytree(os.path.join(job, "review"), os.path.join(dest, "review"))
        write(os.path.join(dest, REVIEW_MARK), f"prototype review, round {rnd + 1}\n")
        write(os.path.join(dest, "REVIEW.md"),
              f"# Prototype review: {jid(job)} (round {rnd + 1})\n\n"
              "This is the prototype: shape, proportions, parts and pivots. It has no UVs or textures yet.\n\n"
              f"- Accept it: `/asset accept {jid(job)}` (the final model, UVs, textures and export follow)\n"
              f"- Ask for changes: `/asset rework {jid(job)} <what to change>`\n")
        verdict = _verdict(job)
        board_update(job, stage="review", phase="review", needs_human=True,
                     inbox=os.path.relpath(dest, ROOT), verify=verdict, review_round=rnd + 1)
        print(f"OK prototype staged for your review: {os.path.relpath(dest, ROOT)}"
              + (f" (Claude: {verdict})" if verdict else ""))
        return 0
    bp = load(os.path.join(job, "blueprint.json"))
    if BP.has_final(bp) and os.path.isdir(os.path.join(job, "final", "export")):
        return stage_final(job, bp, dest)
    if not os.path.isdir(os.path.join(job, "export")):
        die("run prep first (prototype export) or the final chain (af.py produce)", 1)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(os.path.join(job, "export"), dest)
    for f in INBOX_FILES:
        if os.path.exists(os.path.join(job, f)):
            shutil.copy(os.path.join(job, f), dest)
    shutil.copy(KIT, dest)
    verdict = _verdict(job)
    board_update(job, stage="inbox", phase="inbox", needs_human=True, inbox=os.path.relpath(dest, ROOT),
                 verify=verdict)
    print(f"OK staged for your review: {os.path.relpath(dest, ROOT)}" + (f" (Claude: {verdict})" if verdict else ""))
    return 0


def stage_final(job, bp, dest):
    """Inbox for the finished asset: the engine export, review images, the .blend, report and verify."""
    engine = bp["target"]["engine"]
    src = os.path.join(job, "final", "export", engine)
    exp = load(os.path.join(job, "final", "export", "export.json"), {})
    if not os.path.isdir(src) or exp.get("engine") != engine:
        die(f"no export for {engine}: run af.py export {jid(job)}", 1)
    if any(not c["ok"] for c in exp.get("checks", [])):
        die("the export has failing re-import checks: fix them first", 1)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(src, os.path.join(dest, engine))
    review = os.path.join(dest, "review")
    os.makedirs(review)
    pairs = [(os.path.join(job, "final", "textures", "sheet_textured.png"), "sheet_textured.png"),
             (os.path.join(job, "final", "sheet.png"), "sheet_final_parts.png"),
             (os.path.join(job, "sheet.png"), "sheet_prototype.png")]
    uvdir = os.path.join(job, "final", "uv")
    pairs += [(os.path.join(uvdir, f), f) for f in sorted(os.listdir(uvdir)) if f.endswith(".png")] \
        if os.path.isdir(uvdir) else []
    for s, d in pairs:
        if os.path.exists(s):
            shutil.copy(s, os.path.join(review, d))
    blend = os.path.join(job, "final", "stage_finalize.blend")
    if os.path.exists(blend):
        shutil.copy(blend, os.path.join(dest, f"{bp['asset']}.blend"))
    for f in ("report.md", "verify.md", "blueprint.json", "build.py"):
        if os.path.exists(os.path.join(job, f)):
            shutil.copy(os.path.join(job, f), dest)
    verdict = _verdict(job)
    write(os.path.join(dest, "REVIEW.md"),
          f"# Final review: {jid(job)} for {engine}\n\n"
          f"- `{engine}/` is the engine-ready export; `{engine}/IMPORT.md` says how to bring it in.\n"
          "- `review/`: textured sheet, final part sheet, prototype sheet for comparison, UV layouts.\n"
          f"- `{bp['asset']}.blend`: the finished scene (meshes, LODs, collision, sockets, rig, textures).\n\n"
          f"Approve: `/asset approve {jid(job)}`. Changes: `/asset rework {jid(job)} <what to change>`.\n")
    board_update(job, stage="inbox", phase="inbox", needs_human=True, inbox=os.path.relpath(dest, ROOT),
                 verify=verdict, engine=engine)
    print(f"OK staged for your review: {os.path.relpath(dest, ROOT)} ({engine})"
          + (f" (Claude: {verdict})" if verdict else ""))
    return 0


def cmd_rework(a):
    """The person asked for prototype changes: record the note, reopen the prototype phase."""
    job = job_dir(a.job)
    if not a.note or not a.note.strip():
        die("give the change as --note TEXT")
    final = os.path.isdir(os.path.join(job, "prototype"))       # accepted: changes go to the final tier
    rnd = review_round(job) + 1
    path = os.path.join(job, "review", f"rev-{rnd}.md")
    write(path, f"# Review round {rnd}{' (final)' if final else ''} ({time.strftime('%Y-%m-%d %H:%M')})\n\n"
          f"{a.note.strip()}\n")
    dest = os.path.join(INBOX, jid(job))
    if os.path.exists(dest):
        shutil.rmtree(dest)
    board_update(job, stage="final-rework" if final else "rework", phase="final" if final else "prototype",
                 needs_human=False, review_round=rnd, review_note=a.note.strip()[:300])
    if final:
        print(f"OK {jid(job)}: final rework round {rnd} recorded in {os.path.relpath(path, ROOT)}; route it to the "
              "planner (final contracts, look, texture sets) or to Qwen (af.py build --tier final --part P --note), "
              "then af.py produce")
    else:
        print(f"OK {jid(job)}: rework round {rnd} recorded in {os.path.relpath(path, ROOT)}; "
              "route it to the planner (blueprint/contracts) or to Qwen (af.py build --part P --note)")
    return 0


PROTOTYPE_SNAPSHOT = ("build.py", "blueprint.json", "parts.json", "sheet.png", "sheet_parts.png",
                      "assembled.blend", "verify.md", "spec.md")


def cmd_accept(a):
    """The person accepted the prototype: freeze it as the reference for the final model."""
    job = job_dir(a.job)
    entry = load(BOARD, {"jobs": {}})["jobs"].get(jid(job), {})
    if os.path.isdir(os.path.join(job, "prototype")) and not a.force:
        die("the prototype is already accepted (prototype/ exists); approve the final asset with af.py publish", 1)
    # "inbox" without a phase: jobs staged by the old prototype-only flow can still be accepted
    if entry.get("phase", entry.get("stage")) not in ("review", "inbox") and not a.force:
        die(f"stage is {entry.get('stage')!r}: stage the prototype for review first (af.py stage --review), "
            "or pass --force", 1)
    state = load(state_path(job), {})
    failing = [pid for pid, s in state.items() if s.get("status") != "pass"]
    if failing and not a.force:
        die(f"parts not passing: {', '.join(failing)} (pass --force to accept anyway)", 1)
    snap = os.path.join(job, "prototype")
    if os.path.exists(snap):
        shutil.rmtree(snap)
    os.makedirs(snap)
    for f in PROTOTYPE_SNAPSHOT:
        if os.path.exists(os.path.join(job, f)):
            shutil.copy(os.path.join(job, f), snap)
    rnd = review_round(job)
    write(os.path.join(job, "review", "accepted.md"),
          f"# Prototype accepted ({time.strftime('%Y-%m-%d %H:%M')}) after {rnd} rework round(s)\n\n"
          + (a.note.strip() + "\n" if a.note else ""))
    dest = os.path.join(INBOX, jid(job))
    if os.path.exists(os.path.join(dest, REVIEW_MARK)):
        shutil.rmtree(dest)
    board_update(job, stage="final", phase="final", needs_human=False, accepted=time.strftime("%Y-%m-%d %H:%M"))
    print(f"OK {jid(job)}: prototype accepted and frozen in prototype/; next: plan the final tier "
          "(blueprint target/final contracts), af.py scaffold, then af.py build --tier final")
    return 0


def cmd_publish(a):
    job = job_dir(a.job)
    bp = load(os.path.join(job, "blueprint.json"))
    src = os.path.join(INBOX, jid(job))
    if not os.path.isdir(src):
        die("nothing in the inbox for this job; run stage first", 1)
    dest = os.path.join(ROOT, CFG.get("library", "library"), bp["category"], bp["asset"])
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    shutil.rmtree(src)
    board_update(job, stage="done", phase="done", library=os.path.relpath(dest, ROOT), needs_human=False)
    print(f"OK published to {os.path.relpath(dest, ROOT)}")
    return 0


def cmd_mark(a):
    job = job_dir(a.job)
    fields = {}
    if a.stage:
        fields["stage"] = a.stage
    if a.needs_human is not None:
        fields["needs_human"] = a.needs_human == "yes"
    board_update(job, **fields)
    print(f"OK {jid(job)} " + " ".join(f"{k}={v}" for k, v in fields.items()))
    return 0


def cmd_status(a):
    job = job_dir(a.job)
    state = load(state_path(job), {})
    entry = load(BOARD, {"jobs": {}})["jobs"].get(jid(job), {})
    print(f"{jid(job)} stage={entry.get('stage')} phase={entry.get('phase', '-')} " + " ".join(
        f"{pid}:{s['status']}/{s['owner']}/{s['attempts']}" for pid, s in state.items()))
    fstate = load(state_path(job, "final"), {})
    if fstate:
        print("  final: " + " ".join(f"{pid}@final:{s['status']}/{s['owner']}/{s['attempts']}"
                                     for pid, s in fstate.items()))
    return 0


def cmd_stats(_a):
    if not os.path.exists(USAGE):
        print("no usage yet")
        return 0
    rows = [json.loads(line) for line in open(USAGE)]
    parts = [r for r in rows if r.get("role") == "worker" and r.get("kind") == "part"]
    asm = [r for r in rows if r.get("role") == "worker" and r.get("kind") == "assembly"]
    fixes = [r for r in rows if r.get("role") == "claude"]
    outcomes = {}
    for r in parts:
        outcomes[r["outcome"]] = outcomes.get(r["outcome"], 0) + 1
    ok = outcomes.get("pass", 0)
    secs = sum(r.get("seconds", 0) for r in parts + asm)
    print(f"part sessions {len(parts)}: {ok} passed ({100 * ok / max(len(parts), 1):.0f}%), outcomes {outcomes} | "
          f"assembly sessions {len(asm)} ({sum(1 for r in asm if r['outcome'] == 'pass')} passed) | "
          f"Claude fixes {len(fixes)}")
    print(f"avg tool rounds/part {sum(r.get('steps', 0) for r in parts) / max(len(parts), 1):.1f} | "
          f"output tokens {sum(r['tokens_out'] for r in parts + asm)} | local time {secs / 60:.1f} min "
          f"| avg {secs / max(len(parts) + len(asm), 1) / 60:.1f} min/session")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("doctor", "api-index", "kitdoc", "ping", "stats"):
        sub.add_parser(name)
    p = sub.add_parser("new")
    p.add_argument("slug")
    p.add_argument("--category", required=True)
    p.add_argument("--brief")
    p.add_argument("--image")
    p.add_argument("--engine", help="target engine: " + ", ".join(sorted(BP.ENGINES)))
    for name in ("scaffold", "blockout", "audit", "prep", "report", "publish", "status"):
        sub.add_parser(name).add_argument("job")
    for name in ("stubs", "assemble"):
        p = sub.add_parser(name)
        p.add_argument("job")
        p.add_argument("--tier", choices=TIERS, default="prototype")
    for name in GAME_STAGES:
        p = sub.add_parser(name)
        p.add_argument("job")
        p.set_defaults(fn=cmd_game_stage)
    p = sub.add_parser("produce")
    p.add_argument("job")
    p.add_argument("--from", dest="start", choices=GAME_STAGES, default="uv")
    p.add_argument("--keep-going", action="store_true")
    p = sub.add_parser("stage")
    p.add_argument("job")
    p.add_argument("--review", action="store_true", help="prototype review: renders + .blend, no export")
    p = sub.add_parser("rework")
    p.add_argument("job")
    p.add_argument("--note", required=True)
    p = sub.add_parser("accept")
    p.add_argument("job")
    p.add_argument("--note")
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("build")
    p.add_argument("job")
    p.add_argument("--tier", choices=TIERS, default="prototype")
    p.add_argument("--part", action="append")
    p.add_argument("--note")
    p.add_argument("--no-assembly", action="store_true")
    p.add_argument("--budget", type=float)
    p = sub.add_parser("check")
    p.add_argument("job")
    p.add_argument("--tier", choices=TIERS, default="prototype")
    p.add_argument("--part", action="append")
    p = sub.add_parser("mark")
    p.add_argument("job")
    p.add_argument("--stage")
    p.add_argument("--needs-human", choices=["yes", "no"])
    for name in ("lint", "fixed"):
        p = sub.add_parser(name)
        p.add_argument("job")
        p.add_argument("part")
    a = ap.parse_args()
    fn = getattr(a, "fn", None) or globals()["cmd_" + a.cmd.replace("-", "_")]
    sys.exit(fn(a) or 0)


if __name__ == "__main__":
    main()
