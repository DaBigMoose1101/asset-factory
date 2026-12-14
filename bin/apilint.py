"""Static checks on a generated part function, run before Blender ever starts.

Catches the failure classes the community keeps hitting with LLM-written bpy:
API drift (removed/renamed names), hallucinated kit functions and keyword
arguments, invalid enum strings, operator and context use that breaks headless
runs, and 2.7x idioms. Errors skip the Blender run and go straight to a patch.
"""
import ast
import difflib
import json
import re

ALLOWED_IMPORTS = {"math", "random", "bmesh", "bpy", "mathutils", "afkit"}
BANNED_CONTEXT = {"object", "active_object", "selected_objects", "selected_editable_objects",
                  "edit_object", "active"}
MODULE_ALIASES = {"math", "random", "K", "bmesh", "bpy", "Vector", "Matrix", "mathutils"}


def kit_signatures(kit_path):
    with open(kit_path) as fh:
        tree = ast.parse(fh.read())
    sigs = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            params = [a.arg for a in node.args.args]
            sigs[node.name] = {
                "params": params,
                "required": len(params) - len(node.args.defaults),
                "varargs": node.args.vararg is not None,
                "varkw": node.args.kwarg is not None,
                "doc": (ast.get_docstring(node) or "").strip(),
                "sig": f"K.{node.name}({', '.join(_fmt_args(node))})",
            }
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id.isupper():
                    sigs[t.id] = {"const": True}
    return sigs


def _fmt_args(fn):
    args = fn.args.args
    defaults = [None] * (len(args) - len(fn.args.defaults)) + list(fn.args.defaults)
    out = []
    for a, d in zip(args, defaults):
        out.append(a.arg if d is None else f"{a.arg}={ast.unparse(d)}")
    return out


def _dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def _str_arg(call, pos, kw):
    for k in call.keywords:
        if k.arg == kw and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str):
            return k.value.value
    if len(call.args) > pos and isinstance(call.args[pos], ast.Constant) and isinstance(call.args[pos].value, str):
        return call.args[pos].value
    return None


def _strip_comments(src):
    out = []
    for line in src.splitlines():
        code = line.split("#", 1)[0] if "#" in line and "'" not in line and '"' not in line else line
        out.append(code)
    return "\n".join(out)


def lint(src, fn, kit, drift=(), index=None):
    """Lint the source of one part region. Returns {"errors": [...], "warnings": [...]}."""
    errors, warnings = [], []
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return {"errors": [f"SyntaxError line {exc.lineno}: {exc.msg}"], "warnings": []}

    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fn]
    if not funcs:
        errors.append(f"the code must define {fn}(bp)")
        return {"errors": errors, "warnings": warnings}
    func = funcs[0]
    if not any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(func)):
        errors.append(f"{fn} never returns the object it builds")

    names = set(index["names"]) if index else None
    inner = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}  # not outermost
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mods = [a.name.split(".")[0] for a in node.names] if isinstance(node, ast.Import) \
                else [(node.module or "").split(".")[0]]
            for m in mods:
                if m not in ALLOWED_IMPORTS:
                    errors.append(f"line {node.lineno}: import {m} is not available. Allowed: "
                                  + ", ".join(sorted(ALLOWED_IMPORTS)))
        if isinstance(node, ast.Attribute) and id(node) not in inner:
            dotted = _dotted(node)
            if dotted and dotted.startswith("bpy.ops."):
                errors.append(f"line {node.lineno}: {dotted} - bpy.ops is not allowed in part functions "
                              "(it depends on UI context and breaks headless). Use K.* or bmesh.")
            if dotted and dotted.startswith("bpy.context.") and dotted.split(".")[2] in BANNED_CONTEXT:
                errors.append(f"line {node.lineno}: {dotted} - do not rely on selection/active object; "
                              "keep the objects you create in variables.")
            if dotted and dotted.startswith("bpy.context.view_layer.objects.active"):
                errors.append(f"line {node.lineno}: setting the active object is not allowed.")
            if isinstance(node.value, ast.Name) and node.value.id == "K" and node.attr not in kit:
                close = difflib.get_close_matches(node.attr, [k for k in kit if not kit[k].get("const")], 3)
                errors.append(f"line {node.lineno}: afkit has no {node.attr!r}"
                              + (f" (did you mean {', '.join('K.' + c for c in close)}?)" if close else ""))
            if names is not None and not (dotted or "").startswith("bpy.ops."):
                for sub in _chain(node):
                    base = sub.value
                    if isinstance(base, ast.Name) and base.id == "K":
                        continue                      # kit names are checked exactly above
                    if sub.attr not in names and not _module_attr(sub):
                        warnings.append(f"line {sub.lineno}: .{sub.attr} is not in the Blender "
                                        f"{index['blender']} API index (possible hallucination)")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            for side in (node.left, node.right):
                if isinstance(side, ast.Attribute) and side.attr.startswith("matrix_"):
                    errors.append(f"line {node.lineno}: use @ for matrix multiplication, not * (2.8+)")
        if isinstance(node, ast.Call):
            dotted = _dotted(node.func) or ""
            if dotted.startswith("K."):
                _check_kit_call(node, dotted[2:], kit, errors)
            if index:
                _check_enums(node, dotted, index, errors)

    clean = _strip_comments(src)
    for rule in drift:
        for m in re.finditer(rule["regex"], clean):
            line = clean[:m.start()].count("\n") + 1
            msg = f"line {line}: {rule['message']}"
            (errors if rule.get("severity") == "error" else warnings).append(msg)
    err_lines = {e.split(":")[0] for e in errors}
    warnings = [w for w in warnings if not ("API index" in w and w.split(":")[0] in err_lines)]
    return {"errors": sorted(_dedupe(errors), key=_line), "warnings": sorted(_dedupe(warnings), key=_line)}


def _line(msg):
    m = re.match(r"line (\d+)", msg)
    return int(m.group(1)) if m else 0


def _chain(node):
    out = []
    while isinstance(node, ast.Attribute):
        out.append(node)
        node = node.value
    return out


def _module_attr(node):
    base = node.value
    return isinstance(base, ast.Name) and base.id in MODULE_ALIASES and base.id not in ("bpy", "K")


def _check_kit_call(call, name, kit, errors):
    spec = kit.get(name)
    if not spec or spec.get("const"):
        return
    if len(call.args) > len(spec["params"]) and not spec["varargs"]:
        errors.append(f"line {call.lineno}: {spec['sig']} takes at most {len(spec['params'])} "
                      f"positional arguments, got {len(call.args)}")
    for kw in call.keywords:
        if kw.arg and kw.arg not in spec["params"] and not spec["varkw"]:
            close = difflib.get_close_matches(kw.arg, spec["params"], 1)
            errors.append(f"line {call.lineno}: K.{name} has no argument {kw.arg!r}"
                          + (f" (did you mean {close[0]!r}?)" if close else "")
                          + f". Signature: {spec['sig']}")
    given = len(call.args) + sum(1 for k in call.keywords if k.arg in spec["params"][:spec["required"]])
    if given < spec["required"] and not any(isinstance(a, ast.Starred) for a in call.args):
        errors.append(f"line {call.lineno}: missing required arguments. Signature: {spec['sig']}")


def _check_enums(call, dotted, index, errors):
    tail = dotted.split(".")[-2:] if dotted else []
    if tail == ["modifiers", "new"]:
        val = _str_arg(call, 1, "type")
        if val and val not in index["modifier_types"]:
            errors.append(f"line {call.lineno}: modifier type {val!r} does not exist in Blender "
                          f"{index['blender']}. Close: {difflib.get_close_matches(val, index['modifier_types'], 4)}")
    if tail == ["nodes", "new"]:
        val = _str_arg(call, 0, "type")
        if val and val not in index["node_types"]:
            errors.append(f"line {call.lineno}: node type {val!r} does not exist. "
                          f"Close: {difflib.get_close_matches(val, index['node_types'], 4)}")
    if dotted.startswith("bmesh.ops."):
        op = dotted.split(".")[2]
        if op not in index["bmesh_ops"]:
            errors.append(f"line {call.lineno}: bmesh.ops.{op} does not exist. "
                          f"Close: {difflib.get_close_matches(op, index['bmesh_ops'], 4)}")
    for kw in call.keywords:
        if kw.arg == "solver" and isinstance(kw.value, ast.Constant) and kw.value.value not in index["boolean_solvers"]:
            errors.append(f"line {call.lineno}: boolean solver {kw.value.value!r} is invalid. "
                          f"Valid: {index['boolean_solvers']}")


def _dedupe(items):
    seen, out = set(), []
    for i in items:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def load_drift(path):
    with open(path) as fh:
        return json.load(fh)


def kit_reference(kit):
    """Compact kit reference for prompts: one line per function."""
    lines = []
    for name, spec in kit.items():
        if spec.get("const"):
            continue
        doc = spec["doc"].split("\n") if spec["doc"] else [""]
        lines.append(f"{spec['sig']}  - {doc[0]}")
        lines += ["      " + d.strip() for d in doc[1:] if d.strip()]
    return "\n".join(lines)
