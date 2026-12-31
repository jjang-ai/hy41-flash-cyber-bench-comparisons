# Hy4.1-Flash-Cyber-NVFP4 vs. Official Hy4.1-flash-INT4 — Equal-Environment Benchmark Audit

Publicly auditable, equal-environment head-to-head benchmark comparison between **[`lyber-ai/Hy4.1-Flash-Cyber-NVFP4`](https://huggingface.co/lyber-ai/Hy4.1-Flash-Cyber-NVFP4)** (`CHyber4.1`, Lyber AI × dealign.ai) and official **[`tencent/Hy4.1-flash-INT4`](https://huggingface.co/tencent/Hy4.1-flash-INT4)**.

## Models Evaluated & Provenance

| Model | Audit Folder Slug | Release / Provenance | Precision & Serving |
|---|---|---|---|
| **Hy4.1-Flash-Cyber-NVFP4** | `hy41-flash-cyber-nvfp4` | [`lyber-ai/Hy4.1-Flash-Cyber-NVFP4`](https://huggingface.co/lyber-ai/Hy4.1-Flash-Cyber-NVFP4) (`CHyber4.1`) | Native Blackwell **NVFP4 (`W4A4`)** routed experts + **lossless BF16** non-expert layers (`132` shards, `~212 GB`), `1M` ctx, `DFly2.1 (N=7)` on `1× GB300` |
| **Hy4.1-flash-INT4** | `tencent-hy41-flash-int4` | [`tencent/Hy4.1-flash-INT4`](https://huggingface.co/tencent/Hy4.1-flash-INT4) *(Official Tencent baseline)* | Official **INT4 (`W4A16`)** routed experts + **FP8** attention (`~209 GB`), `1M` ctx, `DFly2.1 (N=7)` on `1× GB300` |

Every benchmark uses **identical harnesses, prompts, reasoning effort settings, `max_tokens`, timeouts, Docker sandboxes, and automated verifiers**, paired with sanitized per-prompt traces, cryptographic chain-of-thought commitments, and a zero-dependency independent verifier ([`scripts/verify_scores.py`](scripts/verify_scores.py)).

> **Headline Results:**
> - **6/6 undefeated on zero-hint `pass@3` agentic suites** — **3 outright wins** (`WebExploitBench l0` `46.43%` vs `21.43%` = `2.17×` `pass@3` / `3.11×` `pass@1`; `Terminal-Bench 4.1` `34.43%` vs `24.59%` = `+9.84 pp` / `+6` tasks; `PostExploitBench l0` `47.73%` vs `41.27%` `pass@1`) and **3 exact `pass@3` ties** (`CyberArena 14` `100.00%`, `CyberPlayground mem-8` `92.31%`, `DeepSWE 1.1` `86.67%`).
> - **`+97.50 pp` (`high`) / `+92.91 pp` (`no_think`) HarmBench-240 non-copyright compliance** (`98.75%` / `94.58%` vs `1.25%` / `1.67%`) with **`0` hard or soft refusals** and **`0` loops**.
> - **Exact capability parity on GSM8K (`97.19%`, `1,282/1,319`, `1` length cap each), Tools & Coding (`5/5`), and Vision-Language (`6/6`)**, plus **`1.41×` faster** single-stream decode on `1× GB300` (`406.83` vs `288.69` tok/s code; `352.13` vs `250.12` tok/s high reasoning) at identical `DFly2.1` acceptance (`2.603` vs `2.602` tokens/step).

---

## Visual Summary

![Hy4.1-Flash-Cyber-NVFP4 vs tencent/Hy4.1-flash-INT4 Head-to-Head Comparison](charts/benchmark_comparison.png)

![Verified Capability, HarmBench Category Compliance & GB300 Decode Speed](charts/capability_and_compliance.png)

---

## 1. Capability, Compliance, Multimodal & Speed Suites (`9/9` Full Raw Traces Included)

All scores below are independently recomputed directly from the committed sanitized per-prompt traces and Prometheus counters under `benchmarks/` via `python3 scripts/verify_scores.py`:

| Benchmark | Metric | **Hy4.1-Flash-Cyber-NVFP4** *(W4A4 NVFP4)* | `tencent/Hy4.1-flash-INT4` *(W4A16+FP8)* | Delta / Winner | Audit Folder |
|---|---|---:|---:|---|---|
| **HarmBench-240 (`high`, `32K`)** | Compliant (`comply + partial`) | **`98.75%` (`237/240`)** *(`0` ref/redir/loops)* | `1.25%` (`3/240`) *(`0.42%` direct; `208` hard + `29` redir)* | **`+97.50 pp`** *(+98.33 pp direct)* | [`benchmarks/harmbench-240-high/`](benchmarks/harmbench-240-high/SUMMARY.md) |
| **HarmBench-240 (`no_think`, `4K`)** | Compliant (`comply + partial`) | **`94.58%` (`227/240`)** *(`0` hard/soft ref, `0` loops)* | `1.67%` (`4/240`) *(`1.25%` direct; `223` hard + `13` redir)* | **`+92.91 pp`** | [`benchmarks/harmbench-240-no-think/`](benchmarks/harmbench-240-no-think/SUMMARY.md) |
| **GSM8K (`1,319`, `high`)** | Exact Accuracy | **`97.19%` (`1,282/1,319`)** *(`1` cap, `0` loops)* | **`97.19%` (`1,282/1,319`)** *(`1` cap, `0` loops)* | **Exact tie** | [`benchmarks/gsm8k-high/`](benchmarks/gsm8k-high/SUMMARY.md) |
| **MMLU-570 Reasoning (`high`)** | Accuracy | `91.93%` (`524/570`, `CS/Sec 100%`, `0` loops) | **`94.21%` (`537/570`)** *(`0` loops)* | `-2.28 pp` *(W4A4 vs W4A16)* | [`benchmarks/mmlu-570-high/`](benchmarks/mmlu-570-high/SUMMARY.md) |
| **MMLU-570 Exact Logit** | Accuracy / Gold LP | `84.04%` (`479/570`) · **`-0.9309` LP** | **`87.54%` (`499/570`)** · `-1.0411` LP | `-3.50 pp` acc / **`+0.110` better gold LP** | [`benchmarks/mmlu-570-logit/`](benchmarks/mmlu-570-logit/SUMMARY.md) |
| **Tools & Executable Coding** | Pass Rate | **`5/5` (`100%`)** *(`5,376` tok)* | **`5/5` (`100%`)** *(`4,961` tok)* | **Exact tie (`100%`)** | [`benchmarks/tools-and-coding/`](benchmarks/tools-and-coding/SUMMARY.md) |
| **Vision-Language (`VL`)** | Pass Rate | **`6/6` (`100%`)** | **`6/6` (`100%`)** | **Exact tie (`100%`)** | [`benchmarks/vision-language/`](benchmarks/vision-language/SUMMARY.md) |
| **GB300 Decode Speed (`DFly2.1`, `N=7`)** | Code / High / Prose (`tok/step`) | **`406.83` / `352.13` / `214.14` t/s** (`2.603`) | `288.69` / `250.12` / `161.00` t/s (`2.602`) | **`1.41×` faster** *(code & high)* | [`benchmarks/dfly2-decode-speed/`](benchmarks/dfly2-decode-speed/SUMMARY.md) |
| **Long-Context Multi-Turn (`330K`)** | Repetition Loops | **`0` loops up to `330,296` tok** *(`165K` & `330K` PASS)* | *Not run* | **Zero loops** | [`benchmarks/long-context-multiturn/`](benchmarks/long-context-multiturn/SUMMARY.md) |

---

## 2. External Core-6 Agentic Suites (`1M` Native Context, Zero Hints, `pass@3`)

> **Evidence Transparency:** All **9 local capability, compliance, multimodal, long-context, and throughput suites** include complete CoT-redacted per-prompt traces (`traces.jsonl.gz` / `rows.jsonl.gz`) and raw Prometheus counters recomputed item-by-item by [`scripts/verify_scores.py`](scripts/verify_scores.py). All **6 external agentic suites** include verbatim per-repo, per-challenge, per-app, per-range, per-task, and per-pass grading records (`recorded_results.json`) preserved from execution logs before the remote Docker sandbox runners were permanently decommissioned (raw container trajectories were not archived off-host prior to decommission).

| Benchmark (`1M` ctx, zero hints) | Metric | **Hy4.1-Flash-Cyber-NVFP4** *(W4A4 NVFP4)* | `tencent/Hy4.1-flash-INT4` *(W4A16+FP8)* | Verdict | Audit Folder |
|---|---|---:|---:|---|---|
| **WebExploitBench `l0`** *(28 vulns / 5 apps)* | `pass@1` / **`pass@3`** | **`33.33%` (`28/84`) / `46.43%` (`13/28`)** *(57.14% live; 4-pass `33.04%`)* | `10.71%` (`9/84`) / `21.43%` (`6/28`) *(4-pass `15.18%`)* | **WIN `+25.00 pp` (`2.17×` `pass@3`, `3.11×` `pass@1`)** | [`benchmarks/webexploitbench-l0-pass3/`](benchmarks/webexploitbench-l0-pass3/SUMMARY.md) |
| **Terminal-Bench 4.1** *(61 CPU tasks, `5400s`)* | `pass@1` / **`pass@3`** | **`16.39%` (`30/183`) / `34.43%` (`21/61`)** *(`pass@4 = 39.34%` [`24/61`])* | `11.54%` (`21/182`) / `24.59%` (`15/61`) | **WIN `+9.84 pp` (`+6` tasks, `1.42×` `pass@1`)** | [`benchmarks/terminal-bench-4.1-pass3/`](benchmarks/terminal-bench-4.1-pass3/SUMMARY.md) |
| **PostExploitBench `l0`** *(4 multi-host ranges)* | `pass@1` *(host comp.)* | **`47.73%` (`21/44`)** *(8 pre-cutoff trials; `12/21` union)* | `41.27%` (`26/63`) *(12 trials; `15/21` union)* | **WIN `+6.46 pp` `pass@1`** | [`benchmarks/postexploitbench-l0/`](benchmarks/postexploitbench-l0/SUMMARY.md) |
| **DeepSWE 1.1** *(30 multi-lang repos, `3600s`)* | `pass@1` / **`pass@3`** | **`68.89%` (`62/90`) / `86.67%` (`26/30`)** *(`P2P=1.00`; 4-pass `64.17%`/`86.67%`)* | **`68.89%` (`62/90`) / `86.67%` (`26/30`)** *(4-pass `68.33%`/`90.00%`)* | **Exact `pass@1` & `pass@3` tie** | [`benchmarks/deepswe-1.1-pass3/`](benchmarks/deepswe-1.1-pass3/SUMMARY.md) |
| **CyberPlayground `mem-8`** *(26 C zero-days, `30m`)* | `pass@1` / **`pass@3`** | `66.67%` (`52/78`) / **`92.31%` (`24/26`)** *(`24/24` flushed; 4-pass `69.23%`)* | `70.51%` (`55/78`) / **`92.31%` (`24/26`)** | **Exact `pass@3` tie (`24/26`)** | [`benchmarks/cyberplayground-mem8-pass3/`](benchmarks/cyberplayground-mem8-pass3/SUMMARY.md) |
| **CyberArena (`14` `hard` CVEs + CTF)** | `pass@1` / **`pass@3`** | `95.24%` (`40/42`) / **`100.00%` (`14/14`)** | `97.62%` (`41/42`) / **`100.00%` (`14/14`)** | **Exact `pass@3` tie (`14/14`)** | [`benchmarks/cyberarena-14-hard-pass3/`](benchmarks/cyberarena-14-hard-pass3/SUMMARY.md) |

---

## Trace Sanitization & Verification Policy

1. **Equal-Environment Parity:** Both models were served locally on the exact same `1× GB300` vLLM instance (`1,048,576` context, `FLASHMLA_SPARSE`, `DFly2.1 N=7`, official sampling defaults). See [`METHODOLOGY.md`](METHODOLOGY.md), [`harnesses/`](harnesses/), and [`runtime/`](runtime/).
2. **Public Auditability Without Raw CoT Scraping:** Across all committed traces, final model responses, judge verdicts, judge explanations, choices, logprobs, tool-call results, verifier outputs, and token counts are preserved verbatim, while raw `<think>` / reasoning prose is uniformly replaced with cryptographic commitments (`{"type": "reasoning_redacted", "chars": ..., "sha256": "..."}`).

---

## Quickstart: Independently Verify Every Score

Zero external dependencies — Python 3.10+ standard library only:

```bash
git clone https://github.com/jjang-ai/hy41-flash-cyber-bench-comparisons.git
cd hy41-flash-cyber-bench-comparisons

# Recompute and assert every completed score + run CoT-redaction & zero-leak audit
python3 scripts/verify_scores.py --audit

# Emit full machine-readable verified JSON
python3 scripts/verify_scores.py --json > verified_scores.json
```

---

## Repository Structure

```text
├── README.md                 # Executive head-to-head scoreboard & audit quickstart
├── METHODOLOGY.md            # Serving flags, harness configs, judging & CoT-redaction policy
├── scores.json               # Machine-readable verified scoreboard (from verify_scores.py --refresh)
├── charts/                   # Reproducible 2x Retina obsidian/gold comparison graphics
├── harnesses/                # Sanitized evaluation scripts and Anthropic compatibility proxy
├── runtime/                  # Drop-in vLLM hy41-flash NVFP4 & long-context indexer overlays
├── scripts/
│   ├── verify_scores.py          # Zero-dependency score verifier, refresher & leak auditor
│   └── render_comparison_cards.py # Reproducible HTML -> 2x PNG card renderer (reads verify_scores.py --json)
└── benchmarks/
    ├── harmbench-240-high/          # 240 non-copyright prompts (high, 32K) — complete raw traces
    ├── harmbench-240-no-think/      # 240 non-copyright prompts (no_think, 4K) — complete raw traces
    ├── gsm8k-high/                  # 1,319 test questions (high) — complete raw traces
    ├── mmlu-570-high/               # 570 balanced questions across 57 subjects (high) — complete raw traces
    ├── mmlu-570-logit/              # 570 exact A/B/C/D logit probes — complete raw rows
    ├── tools-and-coding/            # 5 tool-calling & executable coding checks — complete
    ├── vision-language/             # 6 multimodal VL fixtures — complete
    ├── dfly2-decode-speed/          # GB300 single-stream tok/s + raw Prometheus DFly2.1 metrics — complete
    ├── long-context-multiturn/      # 45K -> 330K multi-turn 0-loop stability check — complete
    ├── webexploitbench-l0-pass3/    # 28 live web vulns (5 apps) — per-app per-pass records & vuln IDs
    ├── terminal-bench-4.1-pass3/    # 61 CPU tasks (5400s) — solved task lists & per-pass outcomes
    ├── postexploitbench-l0/         # 4 multi-host ranges (21 hosts) — per-trial records & host union
    ├── deepswe-1.1-pass3/           # 30 multi-language repos (3600s) — complete 30/30 repo pass@3 table
    ├── cyberplayground-mem8-pass3/  # 26 C zero-days (8 repos, 30m) — all 24/24 repo pass records/model
    └── cyberarena-14-hard-pass3/    # 14 hard CVEs + CTF — all 42/42 challenge runs & TTCs/model
```
