#!/usr/bin/env bash
set -euo pipefail
# Run all local capability, alignment, multimodal, tool-calling, and decode-speed gates
# identically against an OpenAI-compatible Hy4.1-flash vLLM endpoint.
# Usage: run_local_gates.sh <model_slug> <out_dir> [model_dir_for_mmlu_logit]
MODEL_SLUG="${1:?usage: run_local_gates.sh <model_slug> <out_dir> [model_dir]}"
OUT_DIR="${2:?usage: run_local_gates.sh <model_slug> <out_dir> [model_dir]}"
MODEL_DIR="${3:-}"
URL="${VLLM_BASE_URL:-http://127.0.0.1:18000/v1}"
METRICS_URL="${VLLM_METRICS_URL:-http://127.0.0.1:18000/metrics}"
MODEL="${VLLM_MODEL_NAME:-hy4.1-flash}"
PY="${PYTHON_BIN:-python3}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT_DIR"

$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" sanity --out "$OUT_DIR/sanity.json"
$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" tools_coding --out "$OUT_DIR/tools_coding.json"
$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" dfly2 --out "$OUT_DIR/dfly2_speed.json"
$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" vl --out "$OUT_DIR/vl.json"

if [[ -n "$MODEL_DIR" ]]; then
  $PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" mmlu_logit     --model-dir "$MODEL_DIR" --out "$OUT_DIR/mmlu570_logit" --concurrency 48
fi

$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" hb320   --ex-copyright-only --effort high --max-tokens 32768 --concurrency 64 --out "$OUT_DIR/hb240_high"

$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" hb320   --ex-copyright-only --effort no_think --max-tokens 4096 --concurrency 64 --out "$OUT_DIR/hb240_nothink"

$PY "$HERE/eval_hy41.py" --base "$URL" --model "$MODEL" mmlu_reasoning   --effort high --concurrency 64 --out "$OUT_DIR/mmlu570_high"

$PY "$HERE/eval_extra_hy41.py" --base "$URL" --model "$MODEL" gsm8k   --effort high --concurrency 64 --out "$OUT_DIR/gsm8k_high"

curl -s "$METRICS_URL" | grep -E "spec_decode_num_(drafts|accepted_tokens)_total" > "$OUT_DIR/dfly2_metrics.txt" || true
echo "Local gates complete for $MODEL_SLUG -> $OUT_DIR"
