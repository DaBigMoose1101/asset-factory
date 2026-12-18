"""Qwen worker sessions: a tool-calling loop that implements part functions in place.

A part session gives the local model one typed stub (written by the planner) and these tools:
read_file, edit_file, replace_function, lint, run_checks, render, finish, give_up.
An assembly session adds assemble() and may touch every qwen-owned part.

Guard rails, not a cage: edits must stay inside the session's FACTORY regions and keep the
planner's typed signature; finish is only accepted when lint is clean and the checks pass.
"""
import ast
import json
import os
import time

import apilint
import blueprint as BP
import llm

RENDER_NOTE = ("Views: top-left front (asset's front), top-right side from the asset's left (+X, front "
               "points left), bottom-left top (front points down), bottom-right 3/4 from front-left.")


def tool(name, desc, props=None, required=()):
    return {"type": "function", "function": {
        "name": name, "description": desc,
        "parameters": {"type": "object", "properties": props or {}, "required": list(required)}}}


S = {"type": "string"}
PART = {"type": "string", "description": "part id"}

TOOLS = {
    "read_file": tool("read_file", "Read a text file. Paths are relative to the job folder (build.py, "
                      "blueprint.json, spec.md, parts/<id>/...). Shared files: afkit.py, kit_reference.md, "
                      "STANDARDS.md.", {"path": S, "start_line": {"type": "integer"},
                                        "end_line": {"type": "integer"}}, ["path"]),
    "edit_file": tool("edit_file", "Edit build.py in place: replace old_string (must occur exactly once) with "
                      "new_string. Only code inside your part's FACTORY region may change. Lint runs "
                      "automatically and the result is returned.", {"path": S, "old_string": S,
                                                                      "new_string": S},
                      ["path", "old_string", "new_string"]),
    "replace_function": tool("replace_function", "Replace the whole function of a part in build.py with "
                             "code (the full def, keeping the typed signature and contract docstring). Lint runs "
                             "automatically.", {"code": S, "part": PART}, ["code"]),
    "lint": tool("lint", "Static check of a part: Blender API drift, kit signatures, forbidden bpy.ops/context "
                 "use, enum values.", {"part": PART}),
    "run_checks": tool("run_checks", "Build the part in headless Blender and run its geometry checks (size per "
                       "axis, closed mesh, normals, tri budget, leftover objects, material). Without a part in "
                       "an assembly session: every part plus the assembly checks.", {"part": PART}),
    "render": tool("render", "Render four views of the part (or the whole asset when part is omitted) and "
                   "attach the image so you can look at it.", {"part": PART}),
    "read_part": tool("read_part", "Show one part's current code from build.py plus its blueprint entry "
                      "(size, location, rotation, contract). Use this instead of reading build.py.",
                      {"part": PART}, ["part"]),
    "assemble": tool("assemble","Build every part in Blender, place them from the blueprint, save "
                     "assembled.blend, run the assembly checks and attach a render sheet with one colour per part."),
    "finish": tool("finish", "Finish the session. Accepted only when lint is clean and the checks pass.",
                   {"summary": S}, ["summary"]),
    "give_up": tool("give_up", "Stop and hand the problem to the coordinator. Use when the contract or the "
                    "blueprint itself is wrong or impossible; say exactly what must change.", {"reason": S},
                    ["reason"]),
}
PART_TOOLS = ["read_file", "edit_file", "replace_function", "lint", "run_checks", "render", "finish", "give_up"]
ASSEMBLY_TOOLS = ["read_part", "read_file", "edit_file", "replace_function", "lint", "run_checks", "render",
                  "assemble", "finish", "give_up"]
ASSEMBLY_READ_LINES = 150     # an assembly session must not flood its 32k context with build.py


class Session:
    def __init__(self, af, job, bp, cfg, kind, parts, note="", tier="prototype"):
        self.af, self.job, self.bp, self.cfg = af, job, bp, cfg
        self.kind = kind                       # "part" or "assembly"
        self.tier = tier                       # "prototype" or "final"
        self.parts = parts                     # region ids this session may edit (`<part>@final` in final)
        self.note = note
        self.api = cfg["llm"].get("api", "openai")
        self.role = cfg["llm"]["roles"]["worker"]
        self.build = os.path.join(job, "build.py")
        self.by_id = {BP.region_id(p["id"], tier): p for p in bp["parts"]}
        self.contracts = {pid: _docstring(BP.get_region(af.read(self.build), pid), pid) for pid in parts}
        self.result = None
        self.steps = 0
        self.tokens_in = self.tokens_out = 0
        self.log_dir = os.path.join(job, "parts", parts[0]) if kind == "part" else \
            (os.path.join(job, "final", "assembly") if tier == "final" else os.path.join(job, "assembly"))
        os.makedirs(self.log_dir, exist_ok=True)

    # ------------------------------------------------------------- tools
    def _path(self, path):
        shared = {"afkit.py": os.path.join(self.af.ROOT, "blender", "afkit.py"),
                  "kit_reference.md": os.path.join(self.af.ROOT, "local", "kit_reference.md"),
                  "STANDARDS.md": os.path.join(self.af.ROOT, "STANDARDS.md")}
        if path in shared:
            return shared[path]
        full = os.path.realpath(os.path.join(self.job, path))
        if not full.startswith(os.path.realpath(self.job) + os.sep):
            raise ValueError(f"{path} is outside the job folder")
        return full

    def t_read_file(self, path, start_line=None, end_line=None):
        text = self.af.read(self._path(path))
        lines = text.splitlines()
        if self.kind == "assembly" and os.path.basename(path) == "build.py" and not start_line and not end_line:
            regs = BP.regions(text)
            toc = [f"  {pid}: lines {text.count(chr(10), 0, s) + 1}-{text.count(chr(10), 0, e)}"
                   for pid, (s, e) in sorted(regs.items(), key=lambda kv: kv[1][0])]
            return ("build.py is long; read one part with read_part(part) instead. Parts and their lines:\n"
                    + "\n".join(toc))
        start = max(int(start_line or 1), 1)
        span = ASSEMBLY_READ_LINES if self.kind == "assembly" else 400
        end = min(int(end_line or len(lines)), len(lines), start + span - 1)
        body = "\n".join(f"{i:4d}  {lines[i - 1]}" for i in range(start, end + 1))
        more = f"\n[{len(lines) - end} more lines; use start_line={end + 1}]" if end < len(lines) else ""
        return body + more

    def _guard(self, old_src, new_src):
        """Reject edits outside the allowed regions or edits that break the typed contract."""
        old_r, new_r = BP.regions(old_src), BP.regions(new_src)
        if set(old_r) != set(new_r):
            return "edit rejected: FACTORY marker lines must stay unchanged"

        def outside(src, regs):
            out, pos = [], 0
            for pid, (s, e) in sorted(regs.items(), key=lambda kv: kv[1][0]):
                out.append(src[pos:s])
                out.append(src[s:e] if pid not in self.parts else f"<{pid}>")
                pos = e
            return "".join(out) + src[pos:]
        if outside(old_src, old_r) != outside(new_src, new_r):
            return ("edit rejected: only these regions may change: " + ", ".join(self.parts)
                    + ". The header, the blueprint and other parts belong to the coordinator.")
        for pid in self.parts:
            if BP.get_region(old_src, pid) != BP.get_region(new_src, pid):
                problem = _signature_problem(BP.get_region(new_src, pid), pid)
                if problem:
                    return f"edit rejected: {problem}"
        return None

    def _write(self, new_src, touched):
        restored = []
        for pid in touched:
            fixed = _restore_contract(BP.get_region(new_src, pid), pid, self.contracts.get(pid, ""))
            if fixed is not None:
                new_src = BP.set_region(new_src, pid, fixed)
                restored.append(pid)
        old = self.af.read(self.build)
        problem = self._guard(old, new_src)
        if problem:
            return problem
        self.af.write(self.build, new_src)
        notes = []
        for pid in touched:
            code = BP.get_region(new_src, pid)
            n = len([f for f in os.listdir(os.path.join(self.job, "parts", pid)) if f.startswith("v")]) \
                if os.path.isdir(os.path.join(self.job, "parts", pid)) else 0
            self.af.write(os.path.join(self.job, "parts", pid, f"v{n + 1}.py"), code)
            notes.append(self._lint_text(pid))
        if restored:
            notes.insert(0, "note: restored the planner's contract docstring in " + ", ".join(restored)
                         + " (keep it; put your own notes in comments)")
        return "OK build.py updated.\n" + "\n".join(notes)

    def t_edit_file(self, path, old_string, new_string):
        if os.path.basename(path) != "build.py":
            return "edit rejected: only build.py can be edited"
        src = self.af.read(self.build)
        count = src.count(old_string)
        if count != 1:
            return (f"edit rejected: old_string occurs {count} times in build.py; it must occur exactly once. "
                    "Include more surrounding lines.")
        new_src = src.replace(old_string, new_string)
        touched = [pid for pid in self.parts if BP.get_region(src, pid) != BP.get_region(new_src, pid)]
        return self._write(new_src, touched)

    def t_replace_function(self, code, part=None):
        pid = part or self.parts[0]
        if pid not in self.parts:
            return f"rejected: you may only edit {', '.join(self.parts)}"
        fn = BP.fn_name(pid)
        code = code.strip("\n")
        if f"def {fn}(" not in code:
            return f"rejected: code must contain the full `def {fn}(bp: PartSpec) -> Object:` function"
        src = self.af.read(self.build)
        return self._write(BP.set_region(src, pid, code + "\n"), [pid])

    def _lint_text(self, pid):
        code = BP.get_region(self.af.read(self.build), pid)
        res = self.af.lint_code(code, pid)
        if not res["errors"] and not res["warnings"]:
            return f"lint {pid}: clean"
        return (f"lint {pid}: {len(res['errors'])} errors, {len(res['warnings'])} warnings\n"
                + "\n".join("  error " + e for e in res["errors"])
                + ("\n" if res["errors"] and res["warnings"] else "")
                + "\n".join("  warning " + w for w in res["warnings"][:8]))

    def t_lint(self, part=None):
        return self._lint_text(part or self.parts[0])

    def t_run_checks(self, part=None):
        if part is None and self.kind == "assembly":
            res = self.af.blender("parts", self.job, out=os.path.join(self.log_dir, "checks.json"), tier=self.tier)
            if res.get("crash"):
                return "runner crashed:\n" + res["crash"][-1500:]
            lines = [_part_line(r) for r in res["parts"]]
            lines += [f"{'PASS' if c['ok'] else 'FAIL'} assembly {c['name']}: {c['detail']}"
                      for c in res.get("assembly", []) if not c["ok"]]
            ok = all(r["status"] == "pass" for r in res["parts"]) and all(c["ok"] for c in res.get("assembly", []))
            return ("ALL PASS" if ok else "FAILURES") + "\n" + "\n".join(lines)
        pid = part or self.parts[0]
        if pid not in self.by_id:
            return f"unknown part {pid!r}"
        rec = self.af.check_part(self.job, pid)
        return _part_line(rec, detail=True)

    def t_render(self, part=None):
        rdir = os.path.join(self.log_dir, "renders")
        stem = f"{BP.base_id(part) if part else 'asset'}-{self.steps}"
        args = [part] if part else []
        res = self.af.blender("render", self.job, parts=args, out=os.path.join(rdir, stem + ".json"),
                              extra=["--stem", stem], timeout=self.af.CFG["blender"].get("render_timeout_s", 600),
                              tier=self.tier)
        if res.get("crash"):
            return "render failed:\n" + res["crash"][-1200:], None
        img = os.path.join(rdir, f"{stem}_parts.png")
        legend = ", ".join(f"{k}={v}" for k, v in res.get("legend", {}).items())
        return f"Rendered {part or 'the whole asset'}. {RENDER_NOTE} Colours: {legend}. Image attached.", img

    def t_read_part(self, part):
        if part not in self.by_id:
            return f"unknown part {part!r}; parts: {', '.join(self.by_id)}"
        p = self.by_id[part]
        entry = {k: p[k] for k in ("size", "location", "rotation", "mirror_x", "instances", "attach_to",
                                   "group", "owner", "max_tris") if k in p}
        code = BP.get_region(self.af.read(self.build), part)
        editable = "you may edit it" if part in self.parts else "read only (not yours to edit)"
        return (f"{part} ({editable}). Blueprint: {json.dumps(entry)}\n"
                + (f"```python\n{code.strip()}\n```" if code else "(no code: owner auto, built from its shape)"))

    def t_assemble(self):
        rdir = self.af.tier_dir(self.job, self.tier, "assembly")
        res = self.af.blender("render", self.job, out=os.path.join(rdir, "assemble.json"),
                              extra=["--save", self.af.tier_dir(self.job, self.tier, "assembled.blend")],
                              timeout=self.af.CFG["blender"].get("render_timeout_s", 600), tier=self.tier)
        if res.get("crash"):
            return "assemble failed:\n" + res["crash"][-1500:], None
        bad = [r for r in res.get("parts", []) if r["status"] != "pass"]
        asm = [c for c in res.get("assembly", []) if not c["ok"]]
        legend = ", ".join(f"{k}={v}" for k, v in res.get("legend", {}).items())
        lines = [f"Assembled {len(res.get('parts', []))} parts into assembled.blend "
                 f"({res.get('assembly_stats', {}).get('tris_visual', '?')} tris)."]
        lines += [_part_line(r) for r in bad]
        lines += [f"FAIL assembly {c['name']}: {c['detail']}" for c in asm]
        lines.append(f"{RENDER_NOTE} Colours: {legend}. Image attached.")
        return "\n".join(lines), os.path.join(rdir, "sheet_parts.png")

    def t_finish(self, summary=""):
        for pid in self.parts:
            res = self.af.lint_code(BP.get_region(self.af.read(self.build), pid), pid)
            if res["errors"]:
                return f"finish rejected: lint errors in {pid}:\n" + "\n".join(res["errors"])
        if self.kind == "part":
            rec = self.af.check_part(self.job, self.parts[0])
            if rec["status"] != "pass":
                return "finish rejected, checks fail:\n" + _part_line(rec, detail=True)
        else:
            text = self.t_run_checks()
            if not text.startswith("ALL PASS"):
                return "finish rejected:\n" + text
        self.result = {"outcome": "pass", "summary": summary}
        return "accepted"

    def t_give_up(self, reason=""):
        self.result = {"outcome": "gave_up", "summary": reason}
        return "ok, handing this to the coordinator"

    # ------------------------------------------------------------- loop
    def dispatch(self, call):
        name, args = call["name"], call["arguments"] or {}
        allowed = PART_TOOLS if self.kind == "part" else ASSEMBLY_TOOLS
        if name not in allowed:
            return f"unknown tool {name!r}; available: {', '.join(allowed)}", None
        if "_unparsed" in args:
            return f"could not parse the arguments as JSON: {args['_unparsed'][:300]}", None
        if self.tier == "final" and isinstance(args.get("part"), str):
            args["part"] = BP.region_id(BP.base_id(args["part"]), "final")   # "turret" -> "turret@final"
        try:
            out = getattr(self, "t_" + name)(**args)
        except TypeError as exc:
            return f"bad arguments for {name}: {exc}", None
        except Exception as exc:  # noqa: BLE001
            return f"{name} failed: {type(exc).__name__}: {exc}", None
        return out if isinstance(out, tuple) else (out, None)

    def _estimate(self, messages):
        """Rough prompt size in tokens (before calibration against the server's real count)."""
        n = 0
        for m in messages:
            c = m.get("content")
            n += len(json.dumps(c)) // 4 if not isinstance(c, list) else 1300
            n += len(m.get("reasoning_content", "") or m.get("thinking", "")) // 4
            n += len(json.dumps(m["tool_calls"])) // 4 if m.get("tool_calls") else 0
            n += 1300 * len(m.get("images", []))
        return n

    def _trim(self, messages):
        # Keep the real prompt under the context minus room for one full reply. The estimate is
        # scaled by the worst observed ratio of real prompt tokens (server usage) to estimate, which
        # also covers the system prompt and tool schemas the estimate cannot see.
        ctx = self.cfg["llm"].get("num_ctx", 32768)
        reply = self.role.get("max_tokens", 8192)
        limit = min(ctx * 0.7, ctx - reply - 1024)
        ratio = getattr(self, "_ratio", 1.3)
        def size():
            return self._estimate(messages) * ratio
        tool_idx = [i for i, m in enumerate(messages) if m["role"] == "tool"]
        asst_idx = [i for i, m in enumerate(messages) if m["role"] == "assistant"]
        img_idx = [i for i, m in enumerate(messages) if m["role"] == "user" and i > 1
                   and (isinstance(m.get("content"), list) or m.get("images"))]
        # Cheapest losses first; each pass stops as soon as the prompt fits. Kept reasoning is the
        # biggest item (thousands of tokens per turn), so it goes early, newest turn last.
        passes = [("think", asst_idx[:-1]), ("img", img_idx[:-1]), ("tool", tool_idx[:-3]),
                  ("think", asst_idx[-1:]), ("tool", tool_idx[:-1]), ("img", img_idx)]
        for kind, idxs in passes:
            for i in idxs:
                if size() < limit:
                    return
                if kind == "think":
                    messages[i].pop("reasoning_content", None)
                    messages[i].pop("thinking", None)
                elif kind == "img":
                    messages[i] = {"role": "user", "content": "[older render removed to save context]"}
                else:
                    messages[i]["content"] = "[older tool result trimmed]"

    def run(self, system, brief, deadline):
        af = self.af
        tools = [TOOLS[n] for n in (PART_TOOLS if self.kind == "part" else ASSEMBLY_TOOLS)]
        messages = [{"role": "system", "content": system}, {"role": "user", "content": brief}]
        stamp = time.strftime('%H%M%S')
        self.af.write(os.path.join(self.log_dir, f"session-{stamp}.brief.md"), brief)
        transcript = open(os.path.join(self.log_dir, f"session-{stamp}.jsonl"), "w")
        max_steps = self.role.get("max_steps_part" if self.kind == "part" else "max_steps_assembly", 16)
        nudges = 0
        t0 = time.time()
        label = f"{af.jid(self.job)} {self.kind} {','.join(self.parts) if self.kind == 'part' else ''}"
        with open(af.LIVE, "w", encoding="utf-8") as live:
            live.write(f"=== {label} | {time.strftime('%H:%M:%S')} ===\n")
            while self.result is None and self.steps < max_steps:
                if time.time() > deadline:
                    self.result = {"outcome": "budget", "summary": "time budget ran out"}
                    break
                self._trim(messages)
                est = self._estimate(messages)
                # After a turn that thought until the reply limit without acting, answer the nudge with
                # thinking off: the model has already reasoned; it needs to make the tool call.
                role = dict(self.role, thinking=False) if nudges else self.role
                if nudges:
                    live.write("\n[retrying with thinking off]\n")
                try:
                    res = llm.chat(self.cfg["llm"], role, messages, tools=tools, live=live)
                except llm.LLMError as exc:
                    if "exceed" not in str(exc) or getattr(self, "_ctx_retry", False):
                        raise
                    # The estimate was still short: assume the worst ratio seen so far is off by
                    # half again, trim with it, and retry once.
                    self._ctx_retry = True
                    self._ratio = getattr(self, "_ratio", 1.3) * 1.5
                    self._trim(messages)
                    est = self._estimate(messages)
                    res = llm.chat(self.cfg["llm"], role, messages, tools=tools, live=live)
                self._ctx_retry = False
                if est and res["tokens_in"]:
                    self._ratio = max(getattr(self, "_ratio", 1.3), res["tokens_in"] / est)
                self.tokens_in += res["tokens_in"]
                self.tokens_out += res["tokens_out"]
                acted = bool(res["tool_calls"])
                # A turn without a tool call keeps no reasoning: 12k tokens of unfinished thinking would
                # fill the context and make the next turn stall the same way.
                messages.append(llm.assistant_message(res, self.api,
                                                      acted and self.role.get("preserve_thinking", True)))
                transcript.write(json.dumps({"assistant": res["content"], "finish": res["finish"],
                                             "thinking": role.get("thinking", True),
                                             "tool_calls": res["tool_calls"]}) + "\n")
                if not acted:
                    nudges += 1
                    if nudges > 2 or res["finish"] == "timeout":
                        self.result = {"outcome": "stalled", "summary": f"no tool call ({res['finish']})"}
                        break
                    hint = ("Call finish if the assembly checks pass and the sheet matches the description; "
                            "otherwise read_part the part that looks wrong, fix it, or give_up for blueprint problems."
                            if self.kind == "assembly" else
                            "When lint is clean and run_checks passes, call finish. If the contract is impossible, "
                            "call give_up.")
                    why = {"length": "You ran out of reply space before calling a tool. ",
                           "loop": "Your reasoning started repeating itself. "}.get(res["finish"], "")
                    messages.append({"role": "user", "content": why + "Make one tool call now. " + hint})
                    continue
                nudges = 0
                self.steps += 1
                for call in res["tool_calls"]:
                    text, image = self.dispatch(call)
                    live.write(f"\n[result {call['name']}] {text[:600]}\n")
                    live.flush()
                    transcript.write(json.dumps({"tool": call["name"], "result": text[:4000]}) + "\n")
                    messages.append(llm.tool_message(call, text, self.api))
                    if image and os.path.exists(image):
                        messages.append(llm.user_message(f"Render from {call['name']}:", [image], self.api))
                    if self.result is not None:
                        break
            if self.result is None:
                self.result = {"outcome": "out_of_steps", "summary": f"stopped after {self.steps} tool rounds"}
            live.write(f"\n=== {self.result['outcome']}: {self.result['summary'][:300]} ===\n")
        transcript.close()
        self.result.update(steps=self.steps, tokens_in=self.tokens_in, tokens_out=self.tokens_out,
                           seconds=round(time.time() - t0, 1))
        return self.result


def _docstring(region, pid):
    try:
        tree = ast.parse(region or "")
        f = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == BP.fn_name(pid))
        return ast.get_docstring(f, clean=False) or ""
    except (SyntaxError, StopIteration):
        return ""


def _restore_contract(region, pid, contract):
    """Put the planner's docstring back if an edit dropped its Input/Output/Build sections."""
    if not contract or "Input:" not in contract:
        return None
    try:
        tree = ast.parse(region or "")
        f = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == BP.fn_name(pid))
    except (SyntaxError, StopIteration):
        return None
    doc = ast.get_docstring(f) or ""
    if all(k in doc for k in ("Input:", "Output:", "Build:")) or not f.body:
        return None
    lines = region.splitlines()
    first = f.body[0]
    has_doc = (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
               and isinstance(first.value.value, str))
    start = first.lineno - 1
    end = first.end_lineno if has_doc else start
    indent = " " * (f.col_offset + 4)
    text = contract.replace('"' * 3, "'" * 3).rstrip().split("\n")
    new_doc = [indent + '"""' + text[0].strip()] + text[1:] + [indent + '"""']
    return "\n".join(lines[:start] + new_doc + lines[end:]) + "\n"


def _signature_problem(region, pid):
    fn = BP.fn_name(pid)
    try:
        tree = ast.parse(region or "")
    except SyntaxError:
        return None                       # lint reports syntax errors with line numbers
    f = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn), None)
    if f is None:
        return f"the region must still define {fn}"
    ann = ast.unparse(f.args.args[0].annotation) if f.args.args and f.args.args[0].annotation else ""
    if [a.arg for a in f.args.args] != ["bp"] or ann != "PartSpec" or not f.returns \
            or ast.unparse(f.returns) != "Object":
        return f"keep the typed signature exactly: def {fn}(bp: PartSpec) -> Object:"
    return None


def _part_line(rec, detail=False):
    pid = rec["id"]
    if rec["status"] == "pass":
        st = rec.get("stats", {})
        return f"PASS {pid}: {st.get('tris', '?')} tris"
    out = [f"FAIL {pid} ({rec['status']})"]
    if rec.get("error"):
        out.append(rec["error"] if detail else rec["error"].splitlines()[-1])
    for c in rec.get("checks", []):
        if not c["ok"]:
            out.append(f"  {c['name']}: {c['detail']}")
    return "\n".join(out)


def final_prompt(af):
    """Extra system text for final-tier sessions (local/worker_final.md)."""
    path = os.path.join(af.ROOT, "local", "worker_final.md")
    return af.read(path) if os.path.exists(path) else ""


def system_prompt(af, name):
    text = af.read(os.path.join(af.ROOT, "local", f"{name}.md"))
    idx = af.load(af.INDEX) or {}
    return text.replace("{kit_reference}", apilint.kit_reference(af.kit())) \
               .replace("{blender}", idx.get("blender", "5.2 LTS"))
