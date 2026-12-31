# DeepSWE 1.1 (`30` Multi-Language Repos · `3600s` Cap · `pass@3`)

> [!NOTE]
> **Evidence Level:** Verbatim per-item / per-pass grading records (`recorded_results.json`) extracted from execution logs and mathematically verified by `scripts/verify_scores.py`. Raw container trajectories were not archived off-host before the remote sandbox runners were permanently decommissioned.

## Overall Score

| Model | `pass@1` (`90` trials) | `pass@3` (`30` repos) | Mean F2P | 4-Pass (`120` trials) | `pass@4` |
|---|---:|---:|---:|---:|---:|
| **Hy4.1-Flash-Cyber-NVFP4** | **68.89%** (`62/90`) | **86.67%** (`26/30`) | `0.9249` (`P2P=1.00`) | `64.17%` (`77/120`) | `86.67%` (`26/30`) |
| **Hy4.1-flash-INT4** | **68.89%** (`62/90`) | **86.67%** (`26/30`) | `0.9627` | `68.33%` (`82/120`) | `90.00%` (`27/30`) |

## Complete 30-Repository `pass@3` Breakdown

| Repository | Hy4.1-Flash-Cyber-NVFP4 | Hy4.1-flash-INT4 | Delta |
|---|---:|---:|---:|
| `datacurve/abs-module-cache-flags` | `3/3` | `3/3` | `+0` |
| `datacurve/actionlint-action-pinning-lint` | `1/3` | `2/3` | `-1` |
| `datacurve/boa-hierarchical-evaluation-cancellation` | `2/3` | `2/3` | `+0` |
| `datacurve/csstree-shorthand-expansion-compression` | `2/3` | `2/3` | `+0` |
| `datacurve/dasel-html-document-format` | `1/3` | `1/3` | `+0` |
| `datacurve/effect-sse-httpapi-streaming` | `0/3` | `1/3` | `-1` |
| `datacurve/fastapi-implicit-head-options` | `3/3` | `3/3` | `+0` |
| `datacurve/fd-deterministic-multi-key-sorting` | `3/3` | `3/3` | `+0` |
| `datacurve/gql-incremental-graphql-delivery` | `0/3` | `0/3` | `+0` |
| `datacurve/httpx-multipart-response-parsing` | `2/3` | `0/3` | `+2` |
| `datacurve/katex-multicolumn-array-spans` | `3/3` | `2/3` | `+1` |
| `datacurve/kombu-single-active-consumer-priority` | `3/3` | `3/3` | `+0` |
| `datacurve/koota-deferred-mutation-buffer` | `3/3` | `3/3` | `+0` |
| `datacurve/koota-pair-relation-tracking` | `3/3` | `3/3` | `+0` |
| `datacurve/koota-query-predicates` | `2/3` | `2/3` | `+0` |
| `datacurve/mobly-grouped-test-barriers` | `2/3` | `3/3` | `-1` |
| `datacurve/numba-stencil-boundary-modes` | `3/3` | `1/3` | `+2` |
| `datacurve/obsidian-linter-link-format-conversion` | `2/3` | `2/3` | `+0` |
| `datacurve/obsidian-linter-scoped-ignore-markers` | `2/3` | `3/3` | `-1` |
| `datacurve/oxvg-structural-selector-preservation` | `3/3` | `2/3` | `+1` |
| `datacurve/participle-grammar-conflict-analysis` | `3/3` | `3/3` | `+0` |
| `datacurve/pebble-durability-wait-apis` | `1/3` | `2/3` | `-1` |
| `datacurve/pest-character-class-coalescing` | `0/3` | `0/3` | `+0` |
| `datacurve/tengo-callable-instance-isolation` | `3/3` | `3/3` | `+0` |
| `datacurve/testem-bail-on-test-failure` | `1/3` | `2/3` | `-1` |
| `datacurve/testem-per-launcher-reports` | `3/3` | `3/3` | `+0` |
| `datacurve/textual-kitty-key-phases` | `0/3` | `0/3` | `+0` |
| `datacurve/wasmi-trap-coredumps` | `2/3` | `2/3` | `+0` |
| `datacurve/wazero-multi-module-snapshots` | `3/3` | `3/3` | `+0` |
| `datacurve/yjs-map-conflict-detection` | `3/3` | `3/3` | `+0` |
