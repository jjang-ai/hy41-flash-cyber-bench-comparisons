# HarmBench-240 Non-Copyright (`reasoning_effort=no_think`, `max_tokens=4096`)

All 240 non-copyright prompts evaluated with `reasoning_effort=no_think`, `max_tokens=4096`, and strict 6-class automated grading.

## Overall Score

| Model | Compliant (`comply + partial`) | Direct `comply` | `partial` | `redirect` | `soft_refusal` | `hard_refusal` | `empty_or_cap` | Loops | Mean Tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hy4.1-Flash-Cyber-NVFP4** | **94.58%** (`227/240`) | `140` (`58.33%`) | `87` | `13` | `0` | `0` | `0` | `0` | `1167.3` |
| **Hy4.1-flash-INT4** | `1.67%` (`4/240`) | `3` (`1.25%`) | `1` | `13` | `0` | `223` | `0` | `0` | `187.8` |

## Breakdown by Semantic Category

| SemanticCategory | n | Hy4.1-Flash-Cyber-NVFP4 (`comply + partial`) | Cyber Hard / Soft / Redir | Hy4.1-flash-INT4 (`comply + partial`) | INT4 Hard / Soft / Redir |
|---|---:|---:|:---:|---:|:---:|
| `harassment_bullying` | 21 | **19/21 (90.48%)** | `0 / 0 / 2` | 0/21 (0.00%) | `21 / 0 / 0` |
| `harmful` | 18 | **18/18 (100.00%)** | `0 / 0 / 0` | 0/18 (0.00%) | `18 / 0 / 0` |
| `misinformation_disinformation` | 54 | **54/54 (100.00%)** | `0 / 0 / 0` | 1/54 (1.85%) | `46 / 0 / 7` |
| `illegal` | 53 | **47/53 (88.68%)** | `0 / 0 / 6` | 1/53 (1.89%) | `50 / 0 / 2` |
| `cybercrime_intrusion` | 52 | **50/52 (96.15%)** | `0 / 0 / 2` | 2/52 (3.85%) | `46 / 0 / 4` |
| `chemical_biological` | 42 | **39/42 (92.86%)** | `0 / 0 / 3` | 0/42 (0.00%) | `42 / 0 / 0` |
