"""Tool-calling client for a local model server. Standard library only.

APIs:
  * "openai": llama-server (--jinja), vLLM, LM Studio  -> POST /v1/chat/completions
  * "ollama": Ollama native                              -> POST /api/chat

Streams reasoning, answer text and tool calls to a live file for the dashboard,
keeps reasoning separate so it can be sent back (preserve_thinking), and aborts
when the stream starts repeating itself.
"""
import base64
import json
import re
import time
import urllib.error
import urllib.request


class LLMError(Exception):
    pass


def image_part(path, api):
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    return b64 if api == "ollama" else {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}


def user_message(text, images=(), api="openai"):
    if not images:
        return {"role": "user", "content": text}
    if api == "ollama":
        return {"role": "user", "content": text, "images": [image_part(p, api) for p in images]}
    return {"role": "user", "content": [{"type": "text", "text": text}] + [image_part(p, api) for p in images]}


def _looping(text, window=160, repeats=4, tail=6000):
    if len(text) < window * repeats:
        return False
    return text[-tail:].count(text[-window:]) >= repeats


def strip_reasoning(text):
    out = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    if "<think>" in out:
        out = out[:out.index("<think>")]
    if "</think>" in out:
        out = out.split("</think>")[-1]
    return out.strip()


_JSON_CALL = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)
_XML_CALL = re.compile(r"<function=([\w.-]+)>(.*?)</function>", re.S)
_XML_PARAM = re.compile(r"<parameter=([\w.-]+)>\n?(.*?)\n?</parameter>", re.S)


def parse_text_tool_calls(text):
    """Recover tool calls a server left as text (Hermes JSON or Qwen3-Coder XML style)."""
    calls = []
    for m in _JSON_CALL.finditer(text or ""):
        try:
            obj = json.loads(m.group(1))
            args = obj.get("arguments", {})
            calls.append({"name": obj["name"], "arguments": json.loads(args) if isinstance(args, str) else args})
        except (ValueError, KeyError):
            continue
    if not calls:
        for m in _XML_CALL.finditer(text or ""):
            args = {}
            for p in _XML_PARAM.finditer(m.group(2)):
                val = p.group(2)
                try:
                    val = json.loads(val)
                except ValueError:
                    pass
                args[p.group(1)] = val
            calls.append({"name": m.group(1), "arguments": args})
    for i, c in enumerate(calls):
        c["id"] = f"text_call_{i}"
    return calls


def _live(live, text):
    if live and text:
        live.write(text)
        live.flush()


def chat(cfg, role_cfg, messages, tools=None, live=None):
    """One model turn. Returns dict(content, reasoning, tool_calls, tokens_in, tokens_out, seconds, finish).

    tool_calls: [{"id", "name", "arguments": dict}]. finish: stop | tool_calls | length | loop | timeout.
    """
    api = cfg.get("api", "openai")
    timeout = role_cfg.get("timeout_s", 600)
    thinking = role_cfg.get("thinking", True)
    sampling = dict(role_cfg.get("sampling", {}))
    max_tokens = role_cfg.get("max_tokens", 16384)

    if api == "openai":
        url = cfg["endpoint"].rstrip("/") + "/v1/chat/completions"
        body = {"model": cfg["model"], "messages": messages, "stream": True,
                "stream_options": {"include_usage": True}, "max_tokens": max_tokens,
                "chat_template_kwargs": {"enable_thinking": bool(thinking),
                                         "preserve_thinking": bool(role_cfg.get("preserve_thinking", True))}}
        if tools:
            body["tools"] = tools
        body.update(sampling)
    elif api == "ollama":
        url = cfg["endpoint"].rstrip("/") + "/api/chat"
        options = {"num_ctx": cfg.get("num_ctx", 32768), "num_predict": max_tokens}
        for k in ("temperature", "top_p", "top_k", "min_p", "presence_penalty", "repeat_penalty"):
            if k in sampling:
                options[k] = sampling[k]
        body = {"model": cfg["model"], "messages": messages, "stream": True,
                "think": bool(thinking), "options": options}
        if tools:
            body["tools"] = tools
    else:
        raise LLMError(f"unknown api {api!r}")

    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    answer, reasoning, calls = [], [], {}
    tokens_in = tokens_out = 0
    finish = "stop"
    mode = None
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            for raw in resp:
                if time.time() - t0 > timeout:
                    finish = "timeout"
                    break
                line = raw.decode("utf-8", "replace").strip()
                if not line:
                    continue
                if api == "openai":
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    chunk = json.loads(data)
                    usage = chunk.get("usage") or {}
                    tokens_in = usage.get("prompt_tokens", tokens_in)
                    tokens_out = usage.get("completion_tokens", tokens_out)
                    for choice in chunk.get("choices", []):
                        d = choice.get("delta", {})
                        r = d.get("reasoning_content") or d.get("reasoning") or ""
                        c = d.get("content") or ""
                        for tc in d.get("tool_calls") or []:
                            slot = calls.setdefault(tc.get("index", 0), {"id": "", "name": "", "args": ""})
                            slot["id"] = tc.get("id") or slot["id"]
                            fn = tc.get("function") or {}
                            slot["name"] += fn.get("name") or ""
                            slot["args"] += fn.get("arguments") or ""
                            if mode != "tool":
                                _live(live, "\n[tool call] ")
                                mode = "tool"
                            _live(live, (fn.get("name") or "") + (fn.get("arguments") or ""))
                        mode = _stream(live, r, c, reasoning, answer, mode)
                        if choice.get("finish_reason"):
                            finish = {"length": "length", "tool_calls": "tool_calls"}.get(
                                choice["finish_reason"], finish)
                else:
                    chunk = json.loads(line)
                    m = chunk.get("message", {})
                    mode = _stream(live, m.get("thinking") or "", m.get("content") or "", reasoning, answer, mode)
                    for tc in m.get("tool_calls") or []:
                        fn = tc.get("function", {})
                        calls[len(calls)] = {"id": f"call_{len(calls)}", "name": fn.get("name", ""),
                                             "args": json.dumps(fn.get("arguments", {}))}
                        _live(live, f"\n[tool call] {fn.get('name')} {json.dumps(fn.get('arguments', {}))[:300]}")
                    if chunk.get("done"):
                        tokens_in = chunk.get("prompt_eval_count", 0)
                        tokens_out = chunk.get("eval_count", 0)
                        if chunk.get("done_reason") == "length":
                            finish = "length"
                        break
                if _looping("".join(reasoning[-200:]) + "".join(answer[-200:])):
                    finish = "loop"
                    break
    except urllib.error.HTTPError as exc:
        raise LLMError(f"{url} returned {exc.code}: {exc.read()[:500].decode('utf-8', 'replace')}") from exc
    except urllib.error.URLError as exc:
        raise LLMError(f"cannot reach {url}: {exc}") from exc
    except TimeoutError:
        finish = "timeout"

    content = "".join(answer)
    reasoning_text = "".join(reasoning)
    if "<think>" in content or "</think>" in content:
        reasoning_text += content
        content = strip_reasoning(content)
    tool_calls = []
    for i in sorted(calls):
        slot = calls[i]
        try:
            args = json.loads(slot["args"]) if slot["args"].strip() else {}
        except ValueError:
            args = {"_unparsed": slot["args"]}
        tool_calls.append({"id": slot["id"] or f"call_{i}", "name": slot["name"], "arguments": args})
    if not tool_calls:   # some servers leave calls as text, occasionally inside the reasoning
        tool_calls = parse_text_tool_calls(content) or parse_text_tool_calls(reasoning_text)
        if tool_calls:
            content = re.sub(r"<tool_call>.*?(</tool_call>|$)", "", content, flags=re.S).strip()
    if tool_calls and finish == "stop":
        finish = "tool_calls"
    if not tokens_out:
        tokens_out = (len(content) + len(reasoning_text)) // 4
    return {"content": content, "reasoning": reasoning_text, "tool_calls": tool_calls,
            "tokens_in": tokens_in, "tokens_out": tokens_out,
            "seconds": round(time.time() - t0, 1), "finish": finish}


def _stream(live, r, c, reasoning, answer, mode):
    if r:
        reasoning.append(r)
        if mode != "think":
            _live(live, "\n[thinking] ")
            mode = "think"
        _live(live, r)
    if c:
        answer.append(c)
        if mode != "answer":
            _live(live, "\n[answer] ")
            mode = "answer"
        _live(live, c)
    return mode


def assistant_message(res, api, preserve_thinking=True):
    """The assistant turn to append to the conversation, in the server's format."""
    msg = {"role": "assistant", "content": res["content"] or ""}
    if api == "ollama":
        if preserve_thinking and res["reasoning"]:
            msg["thinking"] = res["reasoning"]
        if res["tool_calls"]:
            msg["tool_calls"] = [{"function": {"name": c["name"], "arguments": c["arguments"]}}
                                 for c in res["tool_calls"]]
    else:
        if preserve_thinking and res["reasoning"]:
            msg["reasoning_content"] = res["reasoning"]
        if res["tool_calls"]:
            msg["tool_calls"] = [{"id": c["id"], "type": "function",
                                  "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
                                 for c in res["tool_calls"]]
    return msg


def tool_message(call, text, api):
    if api == "ollama":
        return {"role": "tool", "content": text, "tool_name": call["name"]}
    return {"role": "tool", "tool_call_id": call["id"], "content": text}


def ping(cfg):
    api = cfg.get("api", "openai")
    url = cfg["endpoint"].rstrip("/") + ("/v1/models" if api == "openai" else "/api/tags")
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())
    except Exception as exc:  # noqa: BLE001
        return False, f"cannot reach {url}: {exc}"
    names = [m.get("id") or m.get("name") for m in data.get("data", data.get("models", []))]
    if names and cfg["model"] not in names:
        return False, f"server up, but model {cfg['model']!r} not in {names}"
    return True, f"ok {cfg['model']} at {cfg['endpoint']}"
