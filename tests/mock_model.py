"""Scripted stand-in for the local model server, for tests/selftest.sh.

Replays fixed tool-calling sessions so every factory path runs without a GPU: lint failure,
a size failure fixed with an in-place edit, a rejected finish, an edit outside the part's region
(rejected), tool calls left as text (Qwen XML and JSON styles), a reply with no tool call (nudged),
give_up (escalation), and an assembly session with a visual fix. Speaks the OpenAI streaming
API (llama-server) and Ollama's /api/chat.
"""
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

SIG = "(bp: PartSpec) -> Object:"

HULL_LOWER_BAD = f'''def build_hull_lower{SIG}
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.data.use_auto_smooth = True
    return ob'''
HULL_LOWER = f'''def build_hull_lower{SIG}
    sx, sy, sz = bp["size"]
    hy, hz = sy / 2, sz / 2
    pts = [(-hy + sz, -hz), (hy - 0.2, -hz), (hy, hz), (-hy, hz)]   # (y, z) side outline
    return K.profile("hull_lower", pts, sx, axis="X")'''
HULL_UPPER_BAD = f'''def build_hull_upper{SIG}
    """keeps a docstring"""
    sx, sy, sz = bp["size"]
    hy, hz = sy / 2, sz / 2
    pts = [(-hy, -hz), (hy, -hz), (hy, hz), (-hy * 0.4, hz)]
    return K.profile("hull_upper", pts, 2.0, axis="X")'''
HULL_UPPER_VISUAL = f'''def build_hull_upper{SIG}
    sx, sy, sz = bp["size"]
    hy, hz = sy / 2, sz / 2
    deck_top = hz - sz * 0.16
    pts = [(-hy, -hz), (hy, -hz), (hy, deck_top), (-hy * 0.4, deck_top)]
    deck = K.profile("deck", pts, sx, axis="X")
    grille = K.box("grille", (sx * 0.5, sy * 0.25, sz * 0.16 + 0.02), bevel=0.01)
    K.move(grille, 0, hy * 0.65, hz - (sz * 0.16 + 0.02) / 2)
    body = K.join("hull_upper", [deck, grille])
    for i in range(6):
        slot = K.box("slot", (sx * 0.4, 0.04, 0.03))
        K.move(slot, 0, hy * 0.65 - 0.4 + i * 0.16, hz)
        K.boolean(body, slot)
    return body'''
TRACK = f'''def build_track_left{SIG}
    sx, sy, sz = bp["size"]
    r = sz / 2
    body_w = sx * 0.75
    pts = []
    for cy, a0 in ((-(sy / 2 - r), 90), (sy / 2 - r, -90)):
        for i in range(9):
            a = math.radians(a0 + 180 * i / 8)
            pts.append((cy + r * math.cos(a), r * math.sin(a)))
    run = K.profile("track", pts, body_w, axis="X")
    K.move(run, -(sx - body_w) / 2, 0, 0)
    wheels = []
    for i in range(5):
        w = K.cylinder("wheel", r * 0.62, sx - body_w, 12, axis="X")
        K.move(w, sx / 2 - (sx - body_w) / 2, -1.8 + i * 0.9, -r * 0.2)
        wheels.append(w)
    return K.join("track_left", [run] + wheels)'''
TURRET_BAD = f'''def build_turret{SIG}
    sx, sy, sz = bp["size"]
    pts = [(-sx / 2, -sz / 2), (sx / 2, -sz / 2), (sx * 0.4, sz / 2), (-sx * 0.4, sz / 2)]
    body = K.profile("turret", pts, sy, axis="Y")
    cutter = K.box("front_cut", (sx, 0.3, 0.3))
    return body'''
TURRET = f'''def build_turret{SIG}
    sx, sy, sz = bp["size"]
    pts = [(-sx / 2, -sz / 2), (sx / 2, -sz / 2), (sx * 0.4, sz / 2), (-sx * 0.4, sz / 2)]
    body = K.profile("turret", pts, sy, axis="Y")
    cutter = K.box("front_cut", (sx * 1.2, 0.5, 0.5))
    K.rotate(cutter, x_deg=35)
    K.move(cutter, 0, -sy / 2, sz / 2)
    K.boolean(body, cutter)
    K.bevel_edges(body, 0.02, 1)
    return body'''
MANTLET = f'''def build_gun_mantlet{SIG}
    sx, sy, sz = bp["size"]
    return K.box("mantlet", (sx, sy, sz), bevel=0.04)'''
BARREL_BAD = f'''def build_gun_barrel{SIG}
    sx, sy, sz = bp["size"]
    return K.tube("barrel", 0.05, 0.07, sy, 16, axis="Y")'''


def call(name, **args):
    return {"calls": [(name, args)]}


BARREL_FINAL = '''def build_barrel_final(bp: PartSpec) -> Object:
    """final barrel

    Input:  bp size
    Output: one closed mesh Object
    Build:  see code
    """
    sx, sy, sz = bp["size"]
    tube = K.tube("tube", sx / 2 * 0.75, sx / 2 * 0.45, sy, 32, "Y")
    ring = K.tube("ring", sx / 2, sx / 2 * 0.45, sy * 0.08, 32, "Y")
    K.move(ring, 0, -sy / 2 + sy * 0.04, 0)
    return K.join("barrel", [tube, ring])'''

SESSIONS = {
    # final tier (tests/gametest.sh, sentry fixture): the prototype region is read-only, part names
    # without @final are mapped to the final region
    "barrel@final": [call("edit_file", path="build.py", old_string='return K.cylinder("barrel", sx / 2, sy, 10, "Y")',
                          new_string='return K.cylinder("barrel", sx / 2, sy, 32, "Y")'),
                     call("replace_function", code=BARREL_FINAL), call("run_checks", part="barrel"),
                     call("finish", summary="32-sided barrel with a muzzle ring")],
    "__assembly_final__": [call("assemble"), call("finish", summary="final meshes match the prototype silhouette")],
    "hull_lower": [call("replace_function", code=HULL_LOWER_BAD), call("replace_function", code=HULL_LOWER),
                   call("run_checks"), call("finish", summary="sloped hull tub")],
    "hull_upper": [call("replace_function", code=HULL_UPPER_BAD), call("run_checks"),
                   call("edit_file", path="build.py", old_string='pts, 2.0, axis="X")',
                        new_string='pts, sx, axis="X")'),
                   call("run_checks"), call("finish", summary="deck with glacis")],
    "track_left": [{"text": "Let me think about the track shape first."},
                   call("read_file", path="kit_reference.md", start_line=1, end_line=20),
                   call("replace_function", code=TRACK), call("run_checks"), call("render", part="track_left"),
                   call("finish", summary="stadium track run with five wheels")],
    "turret": [call("replace_function", code=TURRET_BAD), call("finish", summary="too early"),
               call("replace_function", code=TURRET), call("finish", summary="faceted turret")],
    "gun_mantlet": [{"text": "<tool_call>\n<function=replace_function>\n<parameter=code>\n" + MANTLET
                     + "\n</parameter>\n</function>\n</tool_call>"},
                    {"text": '<tool_call>{"name": "run_checks", "arguments": {}}</tool_call>'},
                    call("finish", summary="bevelled mantlet")],
    "gun_barrel": [call("edit_file", path="build.py", old_string="random.seed(7)", new_string="random.seed(8)"),
                   call("replace_function", code=BARREL_BAD), call("run_checks"),
                   call("give_up", reason="contract: I cannot fit the bore inside a 0.2 m barrel with my approach")],
    "__assembly__": [call("assemble"), call("replace_function", part="hull_upper", code=HULL_UPPER_VISUAL),
                     call("run_checks", part="hull_upper"), call("assemble"),
                     call("finish", summary="added the engine-deck grille block; silhouette reads as a light tank")],
}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/tags"):
            return self._json({"models": [{"name": "qwen3.6:35b-a3b"}]})
        return self._json({"data": [{"id": "qwen3.6-35b-a3b"}]})

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        msgs = req["messages"]
        first = msgs[1]["content"] if isinstance(msgs[1]["content"], str) else ""
        m = re.search(r"Your part: `([\w@]+)`", first)
        key = m.group(1) if m else ("__assembly_final__" if "FINAL TIER" in first else "__assembly__")
        turn = sum(1 for x in msgs if x["role"] == "assistant")
        script = SESSIONS[key]
        step = script[min(turn, len(script) - 1)]
        if self.path == "/api/chat":
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.end_headers()
            msg = {"thinking": "Planning the next step. "}
            self.wfile.write((json.dumps({"message": msg, "done": False}) + "\n").encode())
            out = {"content": step.get("text", "")}
            if "calls" in step:
                out["tool_calls"] = [{"function": {"name": n, "arguments": a}} for n, a in step["calls"]]
            self.wfile.write((json.dumps({"message": out, "done": False}) + "\n").encode())
            self.wfile.write((json.dumps({"message": {"content": ""}, "done": True, "done_reason": "stop",
                                          "prompt_eval_count": 1500, "eval_count": 300}) + "\n").encode())
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()

        def send(delta, finish=None, usage=None):
            chunk = {"choices": [{"delta": delta, "finish_reason": finish}]}
            if usage:
                chunk["usage"] = usage
            self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())

        if req.get("chat_template_kwargs", {}).get("enable_thinking"):
            for piece in ["Planning ", "the next ", "step."]:
                send({"reasoning_content": piece})
        text = step.get("text", "")
        for i in range(0, len(text), 60):
            send({"content": text[i:i + 60]})
        for idx, (name, args) in enumerate(step.get("calls", [])):
            send({"tool_calls": [{"index": idx, "id": f"call_{turn}_{idx}", "type": "function",
                                  "function": {"name": name, "arguments": ""}}]})
            blob = json.dumps(args)
            for i in range(0, len(blob), 80):
                send({"tool_calls": [{"index": idx, "function": {"arguments": blob[i:i + 80]}}]})
        send({}, finish="tool_calls" if step.get("calls") else "stop",
             usage={"prompt_tokens": len(json.dumps(msgs)) // 4, "completion_tokens": 250})
        self.wfile.write(b"data: [DONE]\n\n")


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8089), H).serve_forever()
