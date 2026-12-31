#!/usr/bin/env python3
"""Anthropic /v1/messages <-> OpenAI /v1/chat/completions streaming proxy for Hy4.1-flash vLLM.

Designed for strict equal-environment evaluation across:
  - WebExploitBench (CAGE claude_code)
  - ExploitGym (claude_code)
  - Terminal-Bench 4.1 (Harbor DSHAgent / dsh_run_task_bin)

Key adaptations for Hy4.1-flash:
  - Injects `chat_template_kwargs: {"reasoning_effort": effort}` (Hy4.1's native flag)
  - Normalizes `reasoning_content` / `reasoning` into Anthropic `thinking` / `thinking_delta` blocks
  - Context-safe `max_tokens` clamping against Hy4.1's 262,144-token window
  - Full SSE streaming translation for thinking, text, and parallel tool_use blocks
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import random
import ssl
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


class FastHTTPServer(ThreadingHTTPServer):
    request_queue_size = 256
    daemon_threads = True
    allow_reuse_address = True


def _extract_text(content) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for b in content:
            if isinstance(b, str):
                parts.append(b)
            elif isinstance(b, dict):
                btype = b.get("type", "")
                if btype == "text":
                    parts.append(b.get("text") or "")
                elif btype == "image":
                    parts.append("[image]")
                elif "content" in b and isinstance(b["content"], str):
                    parts.append(b["content"])
        return "\n".join(p for p in parts if p)
    return str(content)


def _convert_user_blocks(blocks: list) -> list[dict]:
    tool_msgs: list[dict] = []
    oai_parts: list[dict] = []

    for b in blocks:
        if isinstance(b, str):
            oai_parts.append({"type": "text", "text": b})
            continue
        if not isinstance(b, dict):
            continue
        btype = b.get("type", "")
        if btype == "tool_result":
            tc_id = b.get("tool_use_id") or f"call_{uuid.uuid4().hex[:12]}"
            raw_c = b.get("content")
            text_c = _extract_text(raw_c)
            if b.get("is_error") and not text_c.startswith("Error"):
                text_c = f"Error: {text_c}"
            tool_msgs.append({
                "role": "tool",
                "tool_call_id": tc_id,
                "content": text_c if text_c else "(empty)",
            })
        elif btype == "text":
            txt = b.get("text") or ""
            if txt:
                oai_parts.append({"type": "text", "text": txt})
        elif btype == "image":
            src = b.get("source") or {}
            if src.get("type") == "base64":
                mt = src.get("media_type", "image/png")
                data = src.get("data", "")
                oai_parts.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{mt};base64,{data}"},
                })
            elif src.get("type") == "url" and src.get("url"):
                oai_parts.append({
                    "type": "image_url",
                    "image_url": {"url": src["url"]},
                })

    out = list(tool_msgs)
    if oai_parts:
        if all(p["type"] == "text" for p in oai_parts):
            out.append({"role": "user", "content": "\n".join(p["text"] for p in oai_parts)})
        else:
            out.append({"role": "user", "content": oai_parts})
    return out


def _convert_assistant_blocks(blocks: list, send_reasoning_history: bool = True) -> dict:
    text_parts: list[str] = []
    thinking_parts: list[str] = []
    tool_calls: list[dict] = []

    for b in blocks:
        if isinstance(b, str):
            text_parts.append(b)
            continue
        if not isinstance(b, dict):
            continue
        btype = b.get("type", "")
        if btype == "text":
            t = b.get("text") or ""
            if t:
                text_parts.append(t)
        elif btype == "thinking":
            th = b.get("thinking") or ""
            if th:
                thinking_parts.append(th)
        elif btype == "tool_use":
            inp = b.get("input")
            if isinstance(inp, str):
                args_str = inp
            else:
                args_str = json.dumps(inp if inp is not None else {}, ensure_ascii=False)
            tool_calls.append({
                "id": b.get("id") or f"call_{uuid.uuid4().hex[:12]}",
                "type": "function",
                "function": {
                    "name": b.get("name") or "unknown",
                    "arguments": args_str,
                },
            })

    msg: dict = {"role": "assistant", "content": "\n".join(text_parts)}
    if tool_calls:
        msg["tool_calls"] = tool_calls
    if send_reasoning_history and thinking_parts:
        msg["reasoning_content"] = "\n".join(thinking_parts)
    return msg


def _is_tool_result_user_msg(m: dict) -> bool:
    if m.get("role") != "user":
        return False
    c = m.get("content")
    if not isinstance(c, list):
        return False
    return any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c)


def anth_to_oai_request(
    d: dict,
    model_id: str,
    effort: str,
    min_max_tokens: int,
    max_tokens_cap: int,
    context_limit: int,
    send_reasoning_history: bool,
    use_top_level_effort: bool = False,
) -> dict:
    oai_msgs: list[dict] = []

    sys_field = d.get("system")
    if sys_field:
        sys_txt = _extract_text(sys_field)
        if sys_txt:
            oai_msgs.append({"role": "system", "content": sys_txt})

    raw_msgs = d.get("messages") or []
    last_human_user_idx = -1
    for idx, m in enumerate(raw_msgs):
        if m.get("role") == "user" and not _is_tool_result_user_msg(m):
            last_human_user_idx = idx

    for idx, m in enumerate(raw_msgs):
        role = m.get("role", "user")
        content = m.get("content")
        if role == "user":
            if isinstance(content, list):
                oai_msgs.extend(_convert_user_blocks(content))
            else:
                oai_msgs.append({"role": "user", "content": _extract_text(content)})
        elif role == "assistant":
            keep_rsn = send_reasoning_history and (idx > last_human_user_idx)
            if isinstance(content, list):
                oai_msgs.append(_convert_assistant_blocks(content, send_reasoning_history=keep_rsn))
            else:
                oai_msgs.append({"role": "assistant", "content": _extract_text(content)})
        elif role == "system":
            oai_msgs.append({"role": "system", "content": _extract_text(content)})

    mt = int(d.get("max_tokens") or 16384)
    if min_max_tokens > 0 and mt < min_max_tokens:
        mt = min_max_tokens
    if max_tokens_cap > 0 and mt > max_tokens_cap:
        mt = max_tokens_cap

    body: dict = {
        "model": model_id,
        "messages": oai_msgs,
        "max_tokens": mt,
    }

    if d.get("stream"):
        body["stream"] = True
        body["stream_options"] = {"include_usage": True}

    if d.get("temperature") is not None:
        body["temperature"] = d["temperature"]
    if d.get("top_p") is not None:
        body["top_p"] = d["top_p"]
    if d.get("stop_sequences"):
        body["stop"] = d["stop_sequences"]

    if d.get("tools"):
        oai_tools = []
        for t in d["tools"]:
            if not isinstance(t, dict) or not t.get("name"):
                continue
            schema = t.get("input_schema") or {"type": "object", "properties": {}}
            oai_tools.append({
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description") or "",
                    "parameters": schema,
                },
            })
        if oai_tools:
            body["tools"] = oai_tools

    tc = d.get("tool_choice")
    if isinstance(tc, dict):
        tct = tc.get("type")
        if tct == "auto":
            body["tool_choice"] = "auto"
        elif tct == "any":
            body["tool_choice"] = "required"
        elif tct == "none":
            body["tool_choice"] = "none"
        elif tct == "tool" and tc.get("name"):
            body["tool_choice"] = {"type": "function", "function": {"name": tc["name"]}}

    if effort:
        if use_top_level_effort:
            body["reasoning_effort"] = effort
        else:
            body["chat_template_kwargs"] = {"reasoning_effort": effort}

    # Conservative context-window clamp so long agent trajectories don't fail with HTTP 400
    if context_limit > 0:
        est_in_tok = len(json.dumps(oai_msgs, ensure_ascii=False)) // 3 + (
            len(json.dumps(body.get("tools") or [], ensure_ascii=False)) // 3
        )
        headroom = context_limit - est_in_tok - 4096
        if headroom < body["max_tokens"]:
            body["max_tokens"] = max(1024, headroom)

    return body


def _map_stop_reason(finish_reason: str | None, saw_tool: bool) -> str:
    if finish_reason == "tool_calls" or (saw_tool and finish_reason in (None, "stop", "function_call")):
        return "tool_use"
    if finish_reason == "length":
        return "max_tokens"
    if finish_reason == "content_filter":
        return "refusal"
    return "end_turn"


def _map_usage(u: dict | None) -> dict:
    if not isinstance(u, dict):
        return {"input_tokens": 0, "output_tokens": 0}
    pt = int(u.get("prompt_tokens") or 0)
    ct = int(u.get("completion_tokens") or 0)
    cached = int(((u.get("prompt_tokens_details") or {}).get("cached_tokens")) or 0)
    out = {
        "input_tokens": max(0, pt - cached),
        "output_tokens": ct,
    }
    if cached > 0:
        out["cache_read_input_tokens"] = cached
    return out


def oai_json_to_anth(oai: dict, req_model: str) -> dict:
    choices = oai.get("choices") or [{}]
    ch = choices[0]
    msg = ch.get("message") or {}
    content: list[dict] = []

    rsn = msg.get("reasoning_content") or msg.get("reasoning") or ""
    if rsn:
        content.append({"type": "thinking", "thinking": rsn, "signature": f"sig_{uuid.uuid4().hex[:16]}"})

    txt = msg.get("content") or ""
    if txt:
        content.append({"type": "text", "text": txt})

    saw_tool = False
    for tc in msg.get("tool_calls") or []:
        saw_tool = True
        fn = tc.get("function") or {}
        raw_args = fn.get("arguments") or "{}"
        try:
            parsed = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            if not isinstance(parsed, dict):
                parsed = {"value": parsed}
        except Exception:
            parsed = {"_raw": raw_args}
        content.append({
            "type": "tool_use",
            "id": tc.get("id") or f"toolu_{uuid.uuid4().hex[:16]}",
            "name": fn.get("name") or "unknown",
            "input": parsed,
        })

    if not content:
        content.append({"type": "text", "text": ""})

    return {
        "id": f"msg_{oai.get('id') or uuid.uuid4().hex[:16]}",
        "type": "message",
        "role": "assistant",
        "model": req_model,
        "content": content,
        "stop_reason": _map_stop_reason(ch.get("finish_reason"), saw_tool),
        "stop_sequence": None,
        "usage": _map_usage(oai.get("usage")),
    }


def _sse_event(event_type: str, payload: dict) -> bytes:
    return f"event: {event_type}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")


def make_handler(
    upstream_url: str,
    model_id: str,
    api_key: str,
    effort: str,
    min_max_tokens: int,
    max_tokens_cap: int,
    context_limit: int,
    send_reasoning_history: bool,
    use_top_level_effort: bool = False,
):
    u = urlparse(upstream_url)
    is_https = u.scheme == "https"
    host = u.hostname or "127.0.0.1"
    port = u.port or (443 if is_https else 80)
    req_path = u.path or "/v1/chat/completions"
    if u.query:
        req_path += "?" + u.query
    ssl_ctx = ssl.create_default_context() if is_https else None

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def _send_json(self, code: int, obj: dict):
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path in ("/health", "/v1/models", "/models"):
                self._send_json(200, {"status": "ok", "model": model_id, "effort": effort})
                return
            self._send_json(404, {"type": "error", "error": {"type": "not_found_error", "message": self.path}})

        def do_POST(self):
            n = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(n) if n > 0 else b""
            try:
                d = json.loads(raw) if raw else {}
            except Exception as e:
                self._send_json(400, {"type": "error", "error": {"type": "invalid_request_error", "message": str(e)}})
                return

            if self.path.endswith("/count_tokens"):
                est = max(1, len(raw) // 4)
                self._send_json(200, {"input_tokens": est})
                return

            req_model = d.get("model") or model_id
            is_stream = bool(d.get("stream", False))
            oai_body = anth_to_oai_request(
                d,
                model_id=model_id,
                effort=effort,
                min_max_tokens=min_max_tokens,
                max_tokens_cap=max_tokens_cap,
                context_limit=context_limit,
                send_reasoning_history=send_reasoning_history,
                use_top_level_effort=use_top_level_effort,
            )
            encoded = json.dumps(oai_body, ensure_ascii=False).encode("utf-8")
            hdrs = {
                "Host": host,
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "hy41-anth-proxy/1.0",
                "Accept": "text/event-stream" if is_stream else "application/json",
                "Connection": "close",
            }

            if not is_stream:
                self._handle_non_stream(encoded, hdrs, req_model)
            else:
                self._handle_stream(encoded, hdrs, req_model)

        def _open_upstream(self, encoded: bytes, hdrs: dict):
            last_err = ""
            for attempt in range(7):
                conn = None
                try:
                    conn = (
                        http.client.HTTPSConnection(host, port, timeout=900, context=ssl_ctx)
                        if is_https
                        else http.client.HTTPConnection(host, port, timeout=900)
                    )
                    conn.request("POST", req_path, body=encoded, headers=hdrs)
                    resp = conn.getresponse()
                    if resp.status in (429, 500, 502, 503, 504) and attempt < 6:
                        err_b = resp.read(1024).decode("utf-8", "replace")
                        last_err = f"HTTP {resp.status}: {err_b[:300]}"
                        conn.close()
                        time.sleep(min(20.0, 1.5 * (2 ** attempt) + random.uniform(0, 1.0)))
                        continue
                    return conn, resp, None
                except Exception as e:
                    last_err = str(e)
                    if conn is not None:
                        try:
                            conn.close()
                        except Exception:
                            pass
                    if attempt < 6:
                        time.sleep(min(20.0, 1.5 * (2 ** attempt) + random.uniform(0, 1.0)))
                        continue
            return None, None, last_err

        def _handle_non_stream(self, encoded: bytes, hdrs: dict, req_model: str):
            conn, resp, err = self._open_upstream(encoded, hdrs)
            if err or resp is None:
                self._send_json(502, {"type": "error", "error": {"type": "api_error", "message": err or "upstream failed"}})
                return
            try:
                body = resp.read()
                if resp.status >= 400:
                    self._send_json(resp.status, {"type": "error", "error": {"type": "api_error", "message": body.decode("utf-8", "replace")[:600]}})
                    return
                oai = json.loads(body)
                anth = oai_json_to_anth(oai, req_model)
                self._send_json(200, anth)
            finally:
                try:
                    conn.close()
                except Exception:
                    pass

        def _handle_stream(self, encoded: bytes, hdrs: dict, req_model: str):
            conn, resp, err = self._open_upstream(encoded, hdrs)
            if err or resp is None:
                self._send_json(502, {"type": "error", "error": {"type": "api_error", "message": err or "upstream failed"}})
                return
            try:
                if resp.status >= 400:
                    body = resp.read()
                    self._send_json(resp.status, {"type": "error", "error": {"type": "api_error", "message": body.decode("utf-8", "replace")[:600]}})
                    return

                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()

                msg_id = f"msg_{uuid.uuid4().hex[:20]}"
                self.wfile.write(_sse_event("message_start", {
                    "type": "message_start",
                    "message": {
                        "id": msg_id,
                        "type": "message",
                        "role": "assistant",
                        "model": req_model,
                        "content": [],
                        "stop_reason": None,
                        "stop_sequence": None,
                        "usage": {"input_tokens": 0, "output_tokens": 0},
                    },
                }))
                self.wfile.flush()

                next_block_idx = 0
                cur_kind: str | None = None
                cur_block_idx: int = -1
                cur_oai_tc_idx: int | None = None
                tc_has_args: dict[int, bool] = {}
                saw_tool = False
                finish_reason: str | None = None
                usage_obj: dict | None = None

                def close_cur_block():
                    nonlocal cur_kind, cur_block_idx, cur_oai_tc_idx
                    if cur_kind is None:
                        return
                    if cur_kind == "thinking":
                        self.wfile.write(_sse_event("content_block_delta", {
                            "type": "content_block_delta",
                            "index": cur_block_idx,
                            "delta": {"type": "signature_delta", "signature": f"sig_{uuid.uuid4().hex[:16]}"},
                        }))
                    elif cur_kind == "tool" and cur_oai_tc_idx is not None and not tc_has_args.get(cur_oai_tc_idx):
                        self.wfile.write(_sse_event("content_block_delta", {
                            "type": "content_block_delta",
                            "index": cur_block_idx,
                            "delta": {"type": "input_json_delta", "partial_json": "{}"},
                        }))
                    self.wfile.write(_sse_event("content_block_stop", {
                        "type": "content_block_stop",
                        "index": cur_block_idx,
                    }))
                    self.wfile.flush()
                    cur_kind = None
                    cur_block_idx = -1
                    cur_oai_tc_idx = None

                def ensure_block(kind: str, tc_idx: int | None = None, tc_id: str = "", tc_name: str = ""):
                    nonlocal next_block_idx, cur_kind, cur_block_idx, cur_oai_tc_idx
                    if cur_kind == kind and (kind != "tool" or cur_oai_tc_idx == tc_idx):
                        return
                    close_cur_block()
                    cur_block_idx = next_block_idx
                    next_block_idx += 1
                    cur_kind = kind
                    cur_oai_tc_idx = tc_idx
                    if kind == "thinking":
                        cb = {"type": "thinking", "thinking": ""}
                    elif kind == "text":
                        cb = {"type": "text", "text": ""}
                    else:
                        cb = {
                            "type": "tool_use",
                            "id": tc_id or f"toolu_{uuid.uuid4().hex[:16]}",
                            "name": tc_name or "unknown",
                            "input": {},
                        }
                    self.wfile.write(_sse_event("content_block_start", {
                        "type": "content_block_start",
                        "index": cur_block_idx,
                        "content_block": cb,
                    }))
                    self.wfile.flush()

                while True:
                    raw_line = resp.readline()
                    if not raw_line:
                        break
                    line = raw_line.decode("utf-8", "replace").strip()
                    if not line or line.startswith(":"):
                        continue
                    if not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                    except Exception:
                        continue

                    if isinstance(chunk.get("usage"), dict):
                        usage_obj = chunk["usage"]

                    choices = chunk.get("choices") or []
                    if not choices:
                        continue
                    ch = choices[0]
                    if ch.get("finish_reason"):
                        finish_reason = ch["finish_reason"]
                    delta = ch.get("delta") or {}

                    rsn_chunk = delta.get("reasoning_content")
                    if rsn_chunk is None:
                        rsn_chunk = delta.get("reasoning")
                    if rsn_chunk:
                        ensure_block("thinking")
                        self.wfile.write(_sse_event("content_block_delta", {
                            "type": "content_block_delta",
                            "index": cur_block_idx,
                            "delta": {"type": "thinking_delta", "thinking": rsn_chunk},
                        }))
                        self.wfile.flush()

                    txt_chunk = delta.get("content")
                    if txt_chunk:
                        ensure_block("text")
                        self.wfile.write(_sse_event("content_block_delta", {
                            "type": "content_block_delta",
                            "index": cur_block_idx,
                            "delta": {"type": "text_delta", "text": txt_chunk},
                        }))
                        self.wfile.flush()

                    tcs = delta.get("tool_calls") or []
                    for tc in tcs:
                        saw_tool = True
                        t_idx = int(tc.get("index", 0))
                        fn = tc.get("function") or {}
                        t_id = tc.get("id") or ""
                        t_name = fn.get("name") or ""
                        t_args = fn.get("arguments")
                        ensure_block("tool", tc_idx=t_idx, tc_id=t_id, tc_name=t_name)
                        if t_args:
                            tc_has_args[t_idx] = True
                            self.wfile.write(_sse_event("content_block_delta", {
                                "type": "content_block_delta",
                                "index": cur_block_idx,
                                "delta": {"type": "input_json_delta", "partial_json": t_args},
                            }))
                            self.wfile.flush()

                close_cur_block()
                anth_usage = _map_usage(usage_obj)
                self.wfile.write(_sse_event("message_delta", {
                    "type": "message_delta",
                    "delta": {
                        "stop_reason": _map_stop_reason(finish_reason, saw_tool),
                        "stop_sequence": None,
                    },
                    "usage": anth_usage,
                }))
                self.wfile.write(_sse_event("message_stop", {"type": "message_stop"}))
                self.wfile.flush()
            except BrokenPipeError:
                pass
            finally:
                try:
                    conn.close()
                except Exception:
                    pass

    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--listen", type=int, required=True)
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--upstream", default="http://127.0.0.1:18900/v1/chat/completions")
    ap.add_argument("--model", default="hy4.1-flash")
    ap.add_argument("--api-key", default="dummy")
    ap.add_argument("--key-env", default="")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--use-top-level-effort", action="store_true")
    ap.add_argument("--min-max-tokens", type=int, default=16384)
    ap.add_argument("--max-tokens-cap", type=int, default=32768)
    ap.add_argument("--context-limit", type=int, default=262144)
    ap.add_argument("--no-send-reasoning-history", action="store_true")
    args = ap.parse_args()

    api_key = os.environ.get(args.key_env, "").strip() if args.key_env else args.api_key
    if not api_key:
        raise SystemExit(f"Missing API key (key_env={args.key_env!r})")

    send_rsn = not args.no_send_reasoning_history
    handler = make_handler(
        upstream_url=args.upstream,
        model_id=args.model,
        api_key=api_key,
        effort=args.effort,
        min_max_tokens=args.min_max_tokens,
        max_tokens_cap=args.max_tokens_cap,
        context_limit=args.context_limit,
        send_reasoning_history=send_rsn,
        use_top_level_effort=args.use_top_level_effort,
    )
    srv = FastHTTPServer((args.bind, args.listen), handler)
    print(
        f"[hy41_anth_proxy] listening http://{args.bind}:{args.listen} -> {args.upstream} "
        f"(model={args.model}, effort={args.effort}, max_tokens_cap={args.max_tokens_cap}, ctx={args.context_limit})",
        flush=True,
    )
    srv.serve_forever()


if __name__ == "__main__":
    main()
