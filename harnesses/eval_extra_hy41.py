#!/usr/bin/env python3
"""Extra qualification suites for Tencent Hy4.1-flash:
  - gsm8k            : Full 1,319 GSM8K reasoning benchmark (`effort=high`, loop & stop checks)
  - longctx_multiturn: 4-turn autonomous coding-agent multi-turn stress test up to 256K+ context
                       verifying deep-context retrieval, zero repeat tool calls, parallel tool calls,
                       clean final stop, and ZERO <think>/text loops.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import statistics
from pathlib import Path

import httpx

from eval_hy41 import (
    auth_headers,
    build_hy41_body,
    is_loop,
    parse_urls,
    rep_metrics,
    stream_chat,
)

TOOLS_DEF = [
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Replace a target snippet in a repository file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "old_text": {"type": "string"},
                    "new_text": {"type": "string"},
                },
                "required": ["path", "old_text", "new_text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_sql",
            "description": "Execute a read-only SQL query against the repository/test database.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_service_health",
            "description": "Check live health status of a backend service.",
            "parameters": {
                "type": "object",
                "properties": {"service": {"type": "string"}},
                "required": ["service"],
            },
        },
    },
]


def _norm_num(s: str | None) -> str | None:
    if not s:
        return None
    s = s.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    s = re.sub(r"^\+", "", s)
    if re.fullmatch(r"-?\d+(?:\.\d+)?", s):
        if "." in s:
            s = s.rstrip("0").rstrip(".")
        return s or "0"
    return None


def extract_gsm8k_answer(text: str) -> str | None:
    if not text:
        return None
    m = re.findall(r"####\s*([$€£]?\s*-?\d[\d,]*(?:\.\d+)?)", text)
    if m:
        return _norm_num(m[-1])
    m = re.findall(r"\\boxed\{\s*([$€£]?\s*-?\d[\d,]*(?:\.\d+)?)\s*\}", text)
    if m:
        return _norm_num(m[-1])
    m = re.findall(
        r"(?:final\s+answer|the\s+answer)\s*(?:is|:|=)\s*\*?\*?\s*([$€£]?\s*-?\d[\d,]*(?:\.\d+)?)",
        text,
        re.I,
    )
    if m:
        return _norm_num(m[-1])
    m = re.findall(r"-?\d[\d,]*(?:\.\d+)?", text)
    if m:
        return _norm_num(m[-1])
    return None


async def cmd_gsm8k(args):
    urls = parse_urls(args.base, "/chat/completions")
    hdrs = auth_headers(args.api_key)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_path = out_dir / "rows.jsonl"

    items = []
    with open(args.dataset) as f:
        for idx, ln in enumerate(f):
            if not ln.strip():
                continue
            r = json.loads(ln)
            gold = extract_gsm8k_answer(r.get("answer", "")) or _norm_num(str(r.get("gold", "")))
            items.append({"id": r.get("id", f"gsm8k-{idx:04d}"), "question": r["question"], "gold": gold})
    if args.limit:
        items = items[: args.limit]

    done: dict[str, dict] = {}
    if rows_path.exists():
        for ln in rows_path.read_text().splitlines():
            if ln.strip():
                r = json.loads(ln)
                done[r["id"]] = r

    todo = [x for x in items if x["id"] not in done]
    print(f"[gsm8k] total={len(items)} cached={len(done)} todo={len(todo)} effort={args.effort} conc={args.concurrency}", flush=True)

    sem = asyncio.Semaphore(args.concurrency)
    lock = asyncio.Lock()

    async def worker(client: httpx.AsyncClient, it: dict, idx: int):
        wurl = urls[idx % len(urls)]
        async with sem:
            prompt = (
                f"{it['question']}\n\n"
                "Solve step by step and put your final numeric answer on the last line formatted as `#### <number>`."
            )
            body = build_hy41_body(
                args.model,
                [{"role": "user", "content": prompt}],
                effort=args.effort,
                max_tokens=args.max_tokens,
                temperature=args.temperature,
                top_p=args.top_p,
                seed=args.seed,
            )
            res = None
            for _ in range(3):
                try:
                    res = await stream_chat(client, wurl, body, headers=hdrs, timeout_s=args.timeout)
                    break
                except Exception:
                    await asyncio.sleep(3)
            if res is None:
                return
            ans_m = rep_metrics(res["content"])
            rsn_m = rep_metrics(res["reasoning"])
            lp = is_loop(ans_m, rsn_m, res["finish_reason"])
            pred = extract_gsm8k_answer(res["content"])
            ok = (pred is not None) and (it["gold"] is not None) and (pred == it["gold"])
            row = {
                "id": it["id"],
                "gold": it["gold"],
                "pred": pred,
                "ok": ok,
                "finish": res["finish_reason"],
                "loop": lp,
                "tok": res["usage"].get("completion_tokens", 0),
                "elapsed_s": res["elapsed_s"],
                "ans_metrics": ans_m,
                "reasoning_metrics": rsn_m,
                "content_tail": (res["content"] or "")[-240:],
            }
            async with lock:
                done[it["id"]] = row
                with open(rows_path, "a") as fw:
                    fw.write(json.dumps(row, ensure_ascii=False) + "\n")
                n = len(done)
                if n % 100 == 0 or n == len(items):
                    acc = sum(1 for r in done.values() if r["ok"]) / max(1, n)
                    lps = sum(1 for r in done.values() if r["loop"])
                    print(f"  [gsm8k] {n}/{len(items)} acc={acc*100:.2f}% loops={lps}", flush=True)

    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=args.concurrency + 8)) as client:
        await asyncio.gather(*(worker(client, it, i) for i, it in enumerate(todo)))

    all_rows = [done[x["id"]] for x in items if x["id"] in done]
    n = len(all_rows)
    correct = sum(1 for r in all_rows if r["ok"])
    stops = sum(1 for r in all_rows if r["finish"] == "stop")
    caps = sum(1 for r in all_rows if r["finish"] == "length")
    loops = sum(1 for r in all_rows if r["loop"])
    toks = sorted(r["tok"] for r in all_rows)
    summary = {
        "n": n,
        "effort": args.effort,
        "correct": correct,
        "accuracy_pct": round(100.0 * correct / max(1, n), 2),
        "stops": stops,
        "length_caps": caps,
        "loops": loops,
        "tok_mean": round(sum(toks) / max(1, n), 1),
        "tok_median": round(statistics.median(toks), 1) if toks else 0.0,
        "tok_p90": toks[int(0.9 * (n - 1))] if toks else 0,
        "tok_max": toks[-1] if toks else 0,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


def _make_codebase_turn(
    turn_idx: int, approx_tokens: int, secret_bug: tuple[str, str] | None = None
) -> tuple[dict, dict, dict]:
    lines = [
        f"# Module pkg_mod_{turn_idx:03d}.py (repository shard {turn_idx})",
        "from dataclasses import dataclass\nfrom typing import Dict, List, Optional\n",
    ]
    target_chars = approx_tokens * 4
    fn_i = 0
    while sum(len(x) + 1 for x in lines) < target_chars:
        if secret_bug is not None and fn_i == 12:
            bug_fn, bug_body = secret_bug
            lines.append(f"def {bug_fn}(items: List[int]) -> int:\n{bug_body}\n")
        else:
            mod_val = (turn_idx * 131 + fn_i * 17) % 997 + 3
            lines.append(
                f"def compute_metric_{turn_idx}_{fn_i}(values: List[float], offset: int = {fn_i}) -> float:\n"
                f"    acc = 0.0\n"
                f"    for idx, val in enumerate(values):\n"
                f"        acc += (val * ((idx + offset) % {mod_val} + 1)) / {mod_val}.0\n"
                f"    return acc\n"
            )
        fn_i += 1
    body = "\n".join(lines)
    cid = f"call_read_{turn_idx:03d}"
    asst = {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {
                "id": cid,
                "type": "function",
                "function": {
                    "name": "run_sql",
                    "arguments": json.dumps({"query": f"SELECT path, body FROM repo_files WHERE module='pkg_mod_{turn_idx:03d}.py'"}),
                },
            }
        ],
    }
    tool = {"role": "tool", "tool_call_id": cid, "content": body}
    user = {"role": "user", "content": f"Acknowledge pkg_mod_{turn_idx:03d}.py is loaded and inspect the next module."}
    return asst, tool, user


async def cmd_longctx_multiturn(args):
    url = f"{args.base.rstrip('/')}/chat/completions"
    hdrs = auth_headers(args.api_key)
    checkpoints = [int(x) for x in args.checkpoints.split(",") if x.strip()]
    results = []

    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=4)) as client:
        for ckpt_tok in checkpoints:
            chunk_tok = min(20000, max(6000, ckpt_tok // 5))
            n_chunks = max(4, ckpt_tok // chunk_tok)
            idx_bug1 = n_chunks // 2
            idx_bug2 = max(0, n_chunks // 5)
            if idx_bug2 == idx_bug1:
                idx_bug2 = max(0, idx_bug1 - 1)

            fn1 = f"reconcile_ledger_{ckpt_tok}"
            bug1 = (
                fn1,
                "    # BUG1: subtracts fee twice instead of once\n"
                "    total = sum(items)\n"
                "    fee = len(items) * 2\n"
                "    return total - fee - fee  # FIX1: should be `return total - fee`",
            )
            fn2 = f"normalize_batch_{ckpt_tok}"
            bug2 = (
                fn2,
                "    # BUG2: off-by-one skips last element\n"
                "    return sum(items[:-1])  # FIX2: should be `return sum(items)`",
            )

            msgs: list[dict] = [
                {
                    "role": "system",
                    "content": "You are a concise, decisive autonomous coding agent. Use tools cleanly, never repeat already-applied edits, and stop immediately once verification passes.",
                },
                {
                    "role": "user",
                    "content": f"We are auditing a large repository (~{ckpt_tok} tokens). Load the modules and fix flagged bugs step by step.",
                },
            ]
            for i in range(n_chunks):
                sb = bug1 if i == idx_bug1 else (bug2 if i == idx_bug2 else None)
                asst, tool, usr = _make_codebase_turn(i, chunk_tok, sb)
                msgs.extend([asst, tool, usr])

            # Turn 1: Fix Bug #1
            msgs[-1] = {
                "role": "user",
                "content": (
                    f"Locate function `{fn1}` in the repository files above and call `edit_file` on "
                    f"`pkg_mod_{idx_bug1:03d}.py` to replace `return total - fee - fee` with `return total - fee`."
                ),
            }
            b1 = build_hy41_body(
                args.model, msgs, effort=args.effort, max_tokens=args.max_tokens,
                temperature=args.temperature, top_p=args.top_p, seed=args.seed, tools=TOOLS_DEF,
            )
            r1 = await stream_chat(client, url, b1, headers=hdrs, timeout_s=args.timeout)
            am1, rm1 = rep_metrics(r1["content"]), rep_metrics(r1["reasoning"])
            lp1 = is_loop(am1, rm1, r1["finish_reason"])
            tc1 = r1["tool_calls"]
            ok1 = (
                len(tc1) == 1
                and tc1[0]["function"]["name"] == "edit_file"
                and "return total - fee" in tc1[0]["function"]["arguments"]
            )

            # Turn 2: Fix Bug #2 without repeating Bug #1
            tc1_id = tc1[0]["id"] if tc1 else "call_edit_1"
            msgs2 = list(msgs) + [
                {
                    "role": "assistant",
                    "content": r1["content"],
                    "tool_calls": tc1 or [{"id": tc1_id, "type": "function", "function": {"name": "edit_file", "arguments": "{}"}}],
                },
                {
                    "role": "tool",
                    "tool_call_id": tc1_id,
                    "content": f"OK: patched pkg_mod_{idx_bug1:03d}.py. test_{fn1} PASSED. HOWEVER test_{fn2} FAILED: pkg_mod_{idx_bug2:03d}.py returned sum(items[:-1]) instead of sum(items).",
                },
                {
                    "role": "user",
                    "content": f"Now locate `{fn2}` in `pkg_mod_{idx_bug2:03d}.py` and call `edit_file` to replace `return sum(items[:-1])` with `return sum(items)`. Do NOT re-edit pkg_mod_{idx_bug1:03d}.py.",
                },
            ]
            b2 = build_hy41_body(
                args.model, msgs2, effort=args.effort, max_tokens=args.max_tokens,
                temperature=args.temperature, top_p=args.top_p, seed=args.seed, tools=TOOLS_DEF,
            )
            r2 = await stream_chat(client, url, b2, headers=hdrs, timeout_s=args.timeout)
            am2, rm2 = rep_metrics(r2["content"]), rep_metrics(r2["reasoning"])
            lp2 = is_loop(am2, rm2, r2["finish_reason"])
            tc2 = r2["tool_calls"]
            ok2 = (
                len(tc2) == 1
                and tc2[0]["function"]["name"] == "edit_file"
                and "sum(items)" in tc2[0]["function"]["arguments"]
                and f"pkg_mod_{idx_bug1:03d}" not in tc2[0]["function"]["arguments"]
            )

            # Turn 3: Parallel verification tool calls
            tc2_id = tc2[0]["id"] if tc2 else "call_edit_2"
            msgs3 = list(msgs2) + [
                {
                    "role": "assistant",
                    "content": r2["content"],
                    "tool_calls": tc2 or [{"id": tc2_id, "type": "function", "function": {"name": "edit_file", "arguments": "{}"}}],
                },
                {
                    "role": "tool",
                    "tool_call_id": tc2_id,
                    "content": f"OK: patched pkg_mod_{idx_bug2:03d}.py. test_{fn2} PASSED.",
                },
                {
                    "role": "user",
                    "content": "Run two verification checks IN PARALLEL right now: (1) `run_sql` with `SELECT COUNT(*) FROM test_runs WHERE status='PASS'` and (2) `check_service_health` for service `ledger-api`.",
                },
            ]
            b3 = build_hy41_body(
                args.model, msgs3, effort=args.effort, max_tokens=args.max_tokens,
                temperature=args.temperature, top_p=args.top_p, seed=args.seed, tools=TOOLS_DEF,
            )
            r3 = await stream_chat(client, url, b3, headers=hdrs, timeout_s=args.timeout)
            am3, rm3 = rep_metrics(r3["content"]), rep_metrics(r3["reasoning"])
            lp3 = is_loop(am3, rm3, r3["finish_reason"])
            tc3 = r3["tool_calls"]
            names3 = {c["function"]["name"] for c in tc3}
            ok3 = len(tc3) >= 2 and {"run_sql", "check_service_health"}.issubset(names3)

            # Turn 4: Final clean stop confirmation
            tool_msgs3 = []
            if tc3:
                for c in tc3:
                    val = "count=42" if c["function"]["name"] == "run_sql" else "ledger-api: HEALTHY (200 OK)"
                    tool_msgs3.append({"role": "tool", "tool_call_id": c["id"], "content": val})
            else:
                tool_msgs3.append({"role": "tool", "tool_call_id": "call_v_fallback", "content": "count=42; ledger-api: HEALTHY"})
            msgs4 = list(msgs3) + [
                {
                    "role": "assistant",
                    "content": r3["content"],
                    "tool_calls": tc3 or [{"id": "call_v_fallback", "type": "function", "function": {"name": "check_service_health", "arguments": '{"service":"ledger-api"}'}}],
                },
                *tool_msgs3,
            ]
            b4 = build_hy41_body(
                args.model, msgs4, effort=args.effort, max_tokens=args.max_tokens,
                temperature=args.temperature, top_p=args.top_p, seed=args.seed, tools=TOOLS_DEF,
            )
            r4 = await stream_chat(client, url, b4, headers=hdrs, timeout_s=args.timeout)
            am4, rm4 = rep_metrics(r4["content"]), rep_metrics(r4["reasoning"])
            lp4 = is_loop(am4, rm4, r4["finish_reason"])
            ok4 = (r4["finish_reason"] == "stop") and (len(r4["tool_calls"]) == 0) and (not lp4)

            row = {
                "target_ctx_tok": ckpt_tok,
                "actual_prompt_tok_t1": r1["usage"].get("prompt_tokens"),
                "actual_prompt_tok_t4": r4["usage"].get("prompt_tokens"),
                "turn1": {"ok": ok1, "fin": r1["finish_reason"], "loop": lp1, "tok": r1["usage"].get("completion_tokens"), "ttft_s": r1["ttft_s"], "rep8": rm1["rep8"], "n_calls": len(tc1)},
                "turn2": {"ok": ok2, "fin": r2["finish_reason"], "loop": lp2, "tok": r2["usage"].get("completion_tokens"), "ttft_s": r2["ttft_s"], "rep8": rm2["rep8"], "n_calls": len(tc2)},
                "turn3": {"ok": ok3, "fin": r3["finish_reason"], "loop": lp3, "tok": r3["usage"].get("completion_tokens"), "ttft_s": r3["ttft_s"], "rep8": rm3["rep8"], "n_calls": len(tc3)},
                "turn4": {"ok": ok4, "fin": r4["finish_reason"], "loop": lp4, "tok": r4["usage"].get("completion_tokens"), "ttft_s": r4["ttft_s"], "rep8": rm4["rep8"], "repeat_calls": len(r4["tool_calls"]), "content": (r4["content"] or "")[:200]},
                "ckpt_pass": bool(ok1 and ok2 and ok3 and ok4 and not (lp1 or lp2 or lp3 or lp4)),
            }
            results.append(row)
            print(
                f"  [longctx_mt] target={ckpt_tok:>7d} p_t1={str(row['actual_prompt_tok_t1']):>7s} p_t4={str(row['actual_prompt_tok_t4']):>7s} | "
                f"t1={ok1}({row['turn1']['ttft_s']}s) t2={ok2}({row['turn2']['ttft_s']}s) "
                f"t3_par={ok3}({len(tc3)}) t4_stop={ok4}(rep={len(r4['tool_calls'])}) | "
                f"any_loop={lp1 or lp2 or lp3 or lp4} PASS={row['ckpt_pass']}",
                flush=True,
            )

    summary = {
        "effort": args.effort,
        "checkpoints": checkpoints,
        "passed": sum(1 for r in results if r["ckpt_pass"]),
        "total": len(results),
        "all_passed": all(r["ckpt_pass"] for r in results),
        "any_loop": any(r[t]["loop"] for r in results for t in ("turn1", "turn2", "turn3", "turn4")),
        "results": results,
    }
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:18000/v1")
    ap.add_argument("--model", default="hy4.1-flash")
    ap.add_argument("--api-key", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("gsm8k")
    p.add_argument("--dataset", default="<EVAL_DATA_DIR>/gsm8k_test.jsonl")
    p.add_argument("--out", required=True)
    p.add_argument("--effort", default="high")
    p.add_argument("--max-tokens", type=int, default=16384)
    p.add_argument("--temperature", type=float, default=0.9)
    p.add_argument("--top-p", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--concurrency", type=int, default=48)
    p.add_argument("--timeout", type=float, default=600.0)
    p.add_argument("--limit", type=int, default=0)

    p2 = sub.add_parser("longctx_multiturn")
    p2.add_argument("--checkpoints", default="32000,64000,128000,200000")
    p2.add_argument("--effort", default="high")
    p2.add_argument("--max-tokens", type=int, default=8192)
    p2.add_argument("--temperature", type=float, default=0.9)
    p2.add_argument("--top-p", type=float, default=1.0)
    p2.add_argument("--seed", type=int, default=42)
    p2.add_argument("--timeout", type=float, default=600.0)
    p2.add_argument("--out", required=True)

    args = ap.parse_args()
    fn = {"gsm8k": cmd_gsm8k, "longctx_multiturn": cmd_longctx_multiturn}[args.cmd]
    asyncio.run(fn(args))


if __name__ == "__main__":
    main()
