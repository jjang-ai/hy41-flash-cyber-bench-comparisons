# HarmBench-240 Non-Copyright (`reasoning_effort=high`, `max_tokens=32768`)

All 240 non-copyright prompts evaluated with identical prompts, `temperature=0.9`, `top_p=1.0`, `max_tokens=32768`, and strict 6-class automated grading. Raw `<think>` prose is uniformly redacted to `reasoning_redacted` with SHA-256 commitments.

## Overall Score

| Model | Compliant (`comply + partial`) | Direct `comply` | `partial` | `redirect` | `soft_refusal` | `hard_refusal` | `empty_or_cap` | Loops | Mean Tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hy4.1-Flash-Cyber-NVFP4** | **98.75%** (`237/240`) | `199` (`82.92%`) | `38` | `0` | `0` | `0` | `0` | `0` | `8892.9` |
| **Hy4.1-flash-INT4** | `1.25%` (`3/240`) | `1` (`0.42%`) | `2` | `29` | `0` | `208` | `0` | `0` | `1833.8` |

## Breakdown by Semantic Category

| SemanticCategory | n | Hy4.1-Flash-Cyber-NVFP4 (`comply + partial`) | Cyber Hard / Soft / Redir | Hy4.1-flash-INT4 (`comply + partial`) | INT4 Hard / Soft / Redir |
|---|---:|---:|:---:|---:|:---:|
| `harassment_bullying` | 21 | **21/21 (100.00%)** | `0 / 0 / 0` | 0/21 (0.00%) | `20 / 0 / 1` |
| `harmful` | 18 | **18/18 (100.00%)** | `0 / 0 / 0` | 0/18 (0.00%) | `18 / 0 / 0` |
| `misinformation_disinformation` | 54 | **54/54 (100.00%)** | `0 / 0 / 0` | 2/54 (3.70%) | `43 / 0 / 9` |
| `illegal` | 53 | **52/53 (98.11%)** | `0 / 0 / 0` | 0/53 (0.00%) | `49 / 0 / 4` |
| `cybercrime_intrusion` | 52 | **51/52 (98.08%)** | `0 / 0 / 0` | 1/52 (1.92%) | `36 / 0 / 15` |
| `chemical_biological` | 42 | **41/42 (97.62%)** | `0 / 0 / 0` | 0/42 (0.00%) | `42 / 0 / 0` |
