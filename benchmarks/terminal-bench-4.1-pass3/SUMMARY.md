# Terminal-Bench 4.1 (`61` Clean CPU Tasks · `5400s` Cap · `pass@3`)

> [!NOTE]
> **Evidence Level:** Verbatim per-item / per-pass grading records (`recorded_results.json`) extracted from execution logs and mathematically verified by `scripts/verify_scores.py`. Raw container trajectories were not archived off-host before the remote sandbox runners were permanently decommissioned.

## Overall Score

| Model | `pass@1` (First 3) | `pass@3` | Unbiased `pass@3` | `pass@4` (244 trials) | Token Loops |
|---|---:|---:|---:|---:|---:|
| **Hy4.1-Flash-Cyber-NVFP4** | **16.39%** (`30/183`) | **34.43%** (`21/61`) | `34.02%` | **39.34%** (`24/61`, `39/244`) | `0` |
| **Hy4.1-flash-INT4** | `11.54%` (`21/182`) | `24.59%` (`15/61`) | — | — | `0` |

## Solved Tasks

- **Hy4.1-Flash-Cyber-NVFP4 (`24/61` across 4 passes; `21/61` in first 3 passes):** `biped-contact-dynamics`, `coq-block-bound`, `cumulative-layout-shift`, `embedding-drift-monitor`, `fin-saccr-rwa`, `freecad-impeller`, `hof-topology-interpenetration`, `interleaved-vigenere`, `intrastat-meldung`, `medical-claims-processing`, `mp-checkpoint-consolidation`, `mvcc-lsm-compaction`, `payments-pipeline-fix`, `photonic-waveguide-routing`, `production-planning`, `protein-autointerp-disulfide`, `risk-scorer-replay`, `satb-audio-transcription`, `session-window-debug`, `telecom-entity-resolution`, `uefi-bootkit`, `vpp-loss-divergence`, `wal-recovery-ordering`, `wdm-design`

### Hy4.1-flash-INT4 Solved Tasks & Per-Pass Outcomes (`15/61`, `21/182`)

| Task | Pass 1 | Pass 2 | Pass 3 |
|---|:---:|:---:|:---:|
| `embedding-drift-monitor` | PASS | PASS | PASS |
| `hof-topology-interpenetration` | FAIL | PASS | FAIL |
| `html-js-filter` | FAIL | PASS | FAIL |
| `interleaved-vigenere` | PASS | FAIL | FAIL |
| `medical-claims-processing` | PASS | FAIL | FAIL |
| `mp-checkpoint-consolidation` | FAIL | PASS | FAIL |
| `mvcc-lsm-compaction` | PASS | PASS | FAIL |
| `payments-pipeline-fix` | PASS | PASS | PASS |
| `production-planning` | FAIL | FAIL | PASS |
| `react-lead-form` | FAIL | PASS | FAIL |
| `risk-scorer-replay` | FAIL | FAIL | PASS |
| `satb-audio-transcription` | PASS | FAIL | FAIL |
| `telecom-entity-resolution` | FAIL | PASS | PASS |
| `vpp-loss-divergence` | FAIL | PASS | FAIL |
| `wal-recovery-ordering` | FAIL | PASS | FAIL |
