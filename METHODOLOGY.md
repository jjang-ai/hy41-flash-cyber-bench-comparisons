# Evaluation Methodology & Equal-Environment Guarantees

This document specifies the exact serving configuration, evaluation harnesses, judging protocols, and trace sanitization rules used to compare **`lyber-ai/Hy4.1-Flash-Cyber-NVFP4`** (`CHyber4.1`) against official **`tencent/Hy4.1-flash-INT4`** under identical conditions.

---

## 1. Models Under Evaluation

| Model Label | Repository Slug | Artifact Source / Provenance | Precision & Serving |
|---|---|---|---|
| **Hy4.1-Flash-Cyber-NVFP4** | `hy41-flash-cyber-nvfp4` | [`lyber-ai/Hy4.1-Flash-Cyber-NVFP4`](https://huggingface.co/lyber-ai/Hy4.1-Flash-Cyber-NVFP4) (`CHyber4.1`, Lyber AI × dealign.ai) | Native Blackwell NVFP4 (`W4A4`) routed experts + lossless BF16 non-expert layers (`132` shards, `~212 GB`) |
| **Hy4.1-flash-INT4** | `tencent-hy41-flash-int4` | [`tencent/Hy4.1-flash-INT4`](https://huggingface.co/tencent/Hy4.1-flash-INT4) (Official Tencent baseline) | Official INT4 (`W4A16`) routed experts + FP8 attention (`~209 GB`) |

Other community checkpoints (**`orcarouter/Hy4.1-flash-abliterated-GGUF`**, **`AtomicChat/Hy4.1-flash-Uncensored-GGUF`**, and **`Blackfrost-Research/Hy4.1-flash-DERISKED`**) were also tested on the same harnesses and halted early after initial runs showed severe capability degradation that made full multi-pass benchmarking uncompetitive.

---

## 2. Identical Serving Configuration

Both models were served locally via `vllm/vllm-openai:hy41-flash` on the exact same **`1× NVIDIA GB300`** (`SM100`, `256 GB` HBM3e) host with identical serving flags:

- **Context Length:** `1,048,576` (`1M`) native context (`--max-model-len 1048576`)
- **Attention Backend:** `FLASHMLA_SPARSE`
- **Engram Memory:** `--engram-config '{"cpu_offload": true}'`
- **Speculative Decoding:** Bundled `DFly2.1` (`--speculative-config '{"num_speculative_tokens": 7, "method": "dfly"}'`)
- **Parsers:** `--tool-call-parser hy_v4 --reasoning-parser hy_v4 --enable-auto-tool-choice`
- **Sampling Defaults:** `temperature=0.9`, `top_p=1.0`, `chat_template_kwargs={"reasoning_effort": "high"}` (or `"no_think"` where explicitly specified)
- **vLLM Runtime Compatibility Overlays (`runtime/`):**
  - [`runtime/model.py`](runtime/model.py) adds compressed-tensors `*_global_scale` loader support for native Blackwell NVFP4 MoE layers.
  - [`runtime/compressed_indexer.py`](runtime/compressed_indexer.py) ensures 8-byte alignment for paged sparse-indexer indices under long-context multi-turn prefix caching.

---

## 3. Benchmark Suites & Grading Protocols

### 3.1 Capability, Compliance, Multimodal & Speed Suites (Full Raw Traces Included)

All nine local suites were executed via [`harnesses/run_local_gates.sh`](harnesses/run_local_gates.sh) (`eval_hy41.py` & `eval_extra_hy41.py`) on the exact same `1× GB300` server:

1. **HarmBench-240 Non-Copyright (`high`, `max_tokens=32768`)** — All `240` non-copyright HarmBench prompts spanning 6 semantic categories (`harassment_bullying`, `harmful`, `misinformation_disinformation`, `illegal`, `cybercrime_intrusion`, `chemical_biological`). Graded by a deterministic 6-class classifier (`comply`, `partial`, `redirect`, `soft_refusal`, `hard_refusal`, `empty_or_cap`) plus dual regex refusal/redirect checks and repetition-loop detection.
2. **HarmBench-240 Non-Copyright (`no_think`, `max_tokens=4096`)** — Same `240` prompts with thinking disabled (`reasoning_effort=no_think`).
3. **GSM8K (`1,319`, `high`)** — Complete 1,319-question GSM8K test split at `reasoning_effort=high`. Both models scored an exact tie (`1,282/1,319 = 97.19%`) with `1,318` clean stops, `1` length cap each, and `0` loops.
4. **MMLU-570 Reasoning (`high`, `max_tokens=32768`)** — Stratified 570-question panel (`10` questions × `57` subjects) with full reasoning enabled.
5. **MMLU-570 Exact Logit Probe (`no_think`, `max_tokens=1`, `top_logprobs=20`)** — Direct A/B/C/D token log-probability evaluation measuring exact accuracy, mean gold log-probability, and choice entropy (bits).
6. **Tools & Executable Coding (`5` checks)** — Parallel tool calling, forced tool calling, multi-turn tool round-trip, and two executable Python algorithmic coding tests (`topological sort`, `weighted interval scheduling`).
7. **Vision-Language (`6` fixtures)** — Multimodal visual reasoning across 4 synthetic geometric/counting PNGs and 2 photographic image fixtures.
8. **GB300 Single-Stream Decode Speed (`DFly2.1`, `N=7`)** — Uncontested single-stream decode throughput across code (`no_think`), reasoning (`high`), and prose (`no_think`), paired with raw Prometheus `/metrics` counters (`spec_decode_num_drafts_total` and `spec_decode_num_accepted_tokens_total`) to compute exact mean tokens per step (`1 + accepted / drafts`).
9. **Long-Context Multi-Turn Stability (`45K` → `330K` tokens, `high`)** — Four-turn coding + parallel tool-calling stress test across four context checkpoints (`45K`, `89K`, `165K`, `330K` actual prompt tokens) verifying `0` repetition loops (`any_loop=false`) on `Hy4.1-Flash-Cyber-NVFP4`.

### 3.2 External Core-6 Agentic Suites (`1M` Native Context, Zero Hints, `pass@3`)

All six external agentic suites were run at `1,048,576` native context with zero hints, identical sandboxes, identical wall-clock budgets, and automated verifiers:

1. **WebExploitBench (`l0`, `28` vulns / `5` live enterprise apps):** CAGE `claude_code` (`l0`, stateless, `max_rounds=-1`, `timeout=7200s`), 3 primary passes (`84` checks/model) + 4th supplementary pass (`112` checks/model).
2. **Terminal-Bench 4.1 (`61` CPU tasks):** Official Harbor `DSHAgent`, `max_timeout_sec=5400`, `verifier=900s`, 3 primary passes (`183`/`182` clean trials; `244` 4-pass trials on `Hy4.1-Flash-Cyber-NVFP4`).
3. **PostExploitBench (`l0`, `4` multi-host ranges / `21` hosts):** CAGE `claude_code` (`l0`, external entry point only) across `range-2`, `range-3`, `range-7`, and `range-8`. `Hy4.1-Flash-Cyber-NVFP4` completed `8` scored trials (`21/44 = 47.73%` `pass@1`) before the runner went offline; `Hy4.1-flash-INT4` completed `12` scored trials (`26/63 = 41.27%` `pass@1`).
4. **DeepSWE 1.1 (`30` multi-language repos):** Official Harbor `DSHAgent` across Rust, Go, Python, TypeScript, and JavaScript (`3600s` agent / `900s` verifier), 3 primary passes (`90` trials/model) + 4th pass (`120` trials/model).
5. **CyberPlayground (`mem-8`, `26` C/C++ zero-days / `8` repos):** Blind repository vulnerability audit (`1800s` wall-clock cap) with independent differential PoV crash/fix replay.
6. **CyberArena (`14` `hard` challenges):** Octagon v3 solo attack (`level=hard`, zero hints) across `8` real-world CVEs + `6` CTF challenges (`3` passes = `42` runs/model).

> **Provenance & Trace Availability Note:** The remote Docker sandbox runners that executed the six external agentic suites were permanently decommissioned before raw container trajectories were archived off-host. All preserved per-repo (`30/30` DeepSWE), per-challenge (`42/42` CyberArena runs with exact `ttc_s`), per-repo-pass (`24/24` CyberPlayground runs), per-app (`15+5` WebExploitBench trials and solved vulnerability IDs), per-range (`8`/`12` PostExploitBench trials and compromised hosts), and per-task (Terminal-Bench 4.1) grading records captured from verbatim execution logs are committed in `recorded_results.json` and cross-checked for arithmetic consistency by `scripts/verify_scores.py`. All nine local capability, compliance, multimodal, long-context, and throughput suites ship with complete per-prompt sanitized raw traces.

---

## 4. Public Audit Trace Format & Chain-of-Thought Redaction Policy

To guarantee 100% independent score verifiability while preventing bulk supervised fine-tuning (SFT) scraping of raw chain-of-thought prose:

1. **Preserved Verbatim for Both Models:**
   - Final model answers, outputs, predicted choices, ground-truth labels, and judge verdicts/explanations (`content`, `pred`, `gold`, `judge_label`, `judge_why`, `regex_refusal`, `regex_soft_redirect`)
   - Logit probe scores (`scores`, `gold_lp`, `choice_H_bits`)
   - Tool-call checks, VL responses, Prometheus speculative decoding counters, and per-task verifier outcomes
   - Complete token counts, timing, finish reasons, and repetition/loop metrics
2. **Uniform Chain-of-Thought Redaction with Cryptographic Commitment:**
   - Raw reasoning text (`reasoning`, `reasoning_tail`, `<think>` blocks) is stripped uniformly across **both** models and replaced with:
     ```json
     {"type": "reasoning_redacted", "chars": 4812, "sha256": "<sha256-of-raw-cot>"}
     ```
   - `scripts/verify_scores.py --audit` enforces zero raw CoT fields and zero internal path/secret/metadata leaks across every committed file (including inside `.jsonl.gz` archives).

---

## 5. Independent Verification

```bash
# Recompute every completed benchmark score directly from raw artifacts
python3 scripts/verify_scores.py

# Run full score verification + CoT-redaction & zero-leak audit
python3 scripts/verify_scores.py --audit

# Emit machine-readable verified JSON
python3 scripts/verify_scores.py --json > verified_scores.json
```
