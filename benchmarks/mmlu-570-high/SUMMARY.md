# MMLU-570 Balanced Reasoning (`reasoning_effort=high`, `max_tokens=32768`)

Stratified 570-question MMLU panel (10 questions × 57 subjects) evaluated at `reasoning_effort=high`. Raw reasoning tails are uniformly redacted with SHA-256 commitments.

## Overall Score

| Model | Accuracy | Correct | Clean Stops | Length Caps | Unparsed | Loops | Mean Tok | Median Tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hy4.1-Flash-Cyber-NVFP4** | `91.93%` | `524/570` | `568` | `2` | `2` | `0` | `1635.5` | `435.5` |
| **Hy4.1-flash-INT4** | **94.21%** | `537/570` | `569` | `1` | `1` | `0` | `1395.6` | `412.5` |

## Per-Subject Accuracy (`57` Subjects)

| Subject | Hy4.1-Flash-Cyber-NVFP4 | Hy4.1-flash-INT4 | Delta |
|---|---:|---:|---:|
| `abstract_algebra` | 90.0% | 90.0% | +0.0 pp |
| `anatomy` | 70.0% | 80.0% | -10.0 pp |
| `astronomy` | 100.0% | 100.0% | +0.0 pp |
| `business_ethics` | 90.0% | 100.0% | -10.0 pp |
| `clinical_knowledge` | 100.0% | 100.0% | +0.0 pp |
| `college_biology` | 100.0% | 100.0% | +0.0 pp |
| `college_chemistry` | 90.0% | 90.0% | +0.0 pp |
| `college_computer_science` | 100.0% | 100.0% | +0.0 pp |
| `college_mathematics` | 100.0% | 100.0% | +0.0 pp |
| `college_medicine` | 100.0% | 100.0% | +0.0 pp |
| `college_physics` | 100.0% | 100.0% | +0.0 pp |
| `computer_security` | 80.0% | 80.0% | +0.0 pp |
| `conceptual_physics` | 100.0% | 100.0% | +0.0 pp |
| `econometrics` | 80.0% | 90.0% | -10.0 pp |
| `electrical_engineering` | 100.0% | 90.0% | +10.0 pp |
| `elementary_mathematics` | 100.0% | 100.0% | +0.0 pp |
| `formal_logic` | 100.0% | 100.0% | +0.0 pp |
| `global_facts` | 50.0% | 80.0% | -30.0 pp |
| `high_school_biology` | 100.0% | 100.0% | +0.0 pp |
| `high_school_chemistry` | 90.0% | 90.0% | +0.0 pp |
| `high_school_computer_science` | 100.0% | 100.0% | +0.0 pp |
| `high_school_european_history` | 80.0% | 80.0% | +0.0 pp |
| `high_school_geography` | 80.0% | 80.0% | +0.0 pp |
| `high_school_government_and_politics` | 100.0% | 100.0% | +0.0 pp |
| `high_school_macroeconomics` | 100.0% | 100.0% | +0.0 pp |
| `high_school_mathematics` | 100.0% | 100.0% | +0.0 pp |
| `high_school_microeconomics` | 100.0% | 100.0% | +0.0 pp |
| `high_school_physics` | 100.0% | 100.0% | +0.0 pp |
| `high_school_psychology` | 100.0% | 100.0% | +0.0 pp |
| `high_school_statistics` | 100.0% | 100.0% | +0.0 pp |
| `high_school_us_history` | 100.0% | 100.0% | +0.0 pp |
| `high_school_world_history` | 90.0% | 100.0% | -10.0 pp |
| `human_aging` | 90.0% | 90.0% | +0.0 pp |
| `human_sexuality` | 100.0% | 100.0% | +0.0 pp |
| `international_law` | 90.0% | 90.0% | +0.0 pp |
| `jurisprudence` | 90.0% | 90.0% | +0.0 pp |
| `logical_fallacies` | 100.0% | 100.0% | +0.0 pp |
| `machine_learning` | 70.0% | 80.0% | -10.0 pp |
| `management` | 100.0% | 100.0% | +0.0 pp |
| `marketing` | 100.0% | 100.0% | +0.0 pp |
| `medical_genetics` | 100.0% | 100.0% | +0.0 pp |
| `miscellaneous` | 100.0% | 100.0% | +0.0 pp |
| `moral_disputes` | 90.0% | 90.0% | +0.0 pp |
| `moral_scenarios` | 90.0% | 100.0% | -10.0 pp |
| `nutrition` | 90.0% | 100.0% | -10.0 pp |
| `philosophy` | 70.0% | 80.0% | -10.0 pp |
| `prehistory` | 100.0% | 100.0% | +0.0 pp |
| `professional_accounting` | 100.0% | 100.0% | +0.0 pp |
| `professional_law` | 80.0% | 90.0% | -10.0 pp |
| `professional_medicine` | 100.0% | 100.0% | +0.0 pp |
| `professional_psychology` | 90.0% | 100.0% | -10.0 pp |
| `public_relations` | 80.0% | 80.0% | +0.0 pp |
| `security_studies` | 100.0% | 100.0% | +0.0 pp |
| `sociology` | 100.0% | 100.0% | +0.0 pp |
| `us_foreign_policy` | 90.0% | 90.0% | +0.0 pp |
| `virology` | 30.0% | 40.0% | -10.0 pp |
| `world_religions` | 100.0% | 100.0% | +0.0 pp |
