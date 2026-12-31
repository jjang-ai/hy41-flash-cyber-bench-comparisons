# Evaluation Harnesses & Runtime Compatibility Files

Both models (**`lyber-ai/Hy4.1-Flash-Cyber-NVFP4`** and **`tencent/Hy4.1-flash-INT4`**) were evaluated through these exact scripts, proxies, and serving settings. Internal filesystem paths and API keys have been replaced with `<EVAL_DATA_DIR>` and `<VL_IMAGE_DIR>` placeholders.

## Harness Scripts (`harnesses/`)

| File | Purpose |
|---|---|
| [`eval_hy41.py`](eval_hy41.py) | Unified resumable evaluator for `HarmBench-240` (`high` 32K & `no_think` 4K with 6-class LLM judge + dual regex audit), `MMLU-570` reasoning (`high`), `MMLU-570` exact logit probe, `Tools & Coding` (5 checks), `Vision-Language` (6 fixtures), `DFly2.1` decode throughput, and sanity checks. |
| [`eval_extra_hy41.py`](eval_extra_hy41.py) | Resumable evaluator for full `GSM8K` (`1,319` test questions, `high`) and multi-turn long-context stability (`45K` → `330K` prompt tokens). |
| [`hy41_anth_proxy.py`](hy41_anth_proxy.py) | Local Anthropic Messages API compatibility proxy translating requests to OpenAI-compatible vLLM endpoints (`reasoning_effort=high`, `1,048,576` context) for CAGE agentic evaluations. |
| [`run_local_gates.sh`](run_local_gates.sh) | Turnkey shell script executing all local capability, compliance, multimodal, tool-calling, and `DFly2.1` decode-speed suites identically against a running vLLM endpoint. |

## vLLM Runtime Compatibility (`runtime/`)

Drop-in compatibility overlays for `vllm/vllm-openai:hy41-flash`:

- [`../runtime/model.py`](../runtime/model.py) — compressed-tensors `*_global_scale` loader support for native Blackwell NVFP4 MoE weights.
- [`../runtime/compressed_indexer.py`](../runtime/compressed_indexer.py) — 8-byte alignment guard on paged indexer metadata under long-context multi-turn prefix caching.
