# s11-v8-evaluation: elab2ARC Prompt v8, Automatic / Fast / Thorough Modes, and Multi-Month Stress Benchmarks

This folder complements [`../s11-manual-annotation/`](../s11-manual-annotation/) (October 2026 Prompt `v6` baseline) with the **December 2026 Prompt `v8†`** benchmarks across:
- **Five curated eLabFTW notebooks (`239` strict `(value, unit)` cells across `36` A4 pages: `3 + 7 + 6 + 6 + 14`):** `#85318` Bacteriophage sequencing, `#73918` BioLector cultivation, `#51585` Spot assay SDY1, `#71968` Plasmid generation pUX782–787, `#72729` Strain generation UX511–523
- **An extra-long ~6-month stress notebook (`#70`):** (`27` A4 pages, `~67k` characters / `72 KiB`, `2025-08-27`–`2026-02-24` with `44` markdown date headings spanning `40` distinct calendar dates; `186` strict `(value, unit)` cells, `65` parameter/factor headers, `304` gold rows)
- **Three conversion modes** (**Fast** 1-shot, **Automatic** 2-step `hybrid_fast` default, and **Thorough** multi-turn tool loop) plus **on-device Apple Silicon `oMLX`** (`Inkling-2-Mini-4bit`, `0` bytes uploaded)

> **Looking for the 20-ARC FAIR self-assessment (Part A)?**
> See [`../fair-evaluation/README.md`](../fair-evaluation/README.md) for the summary hub or open the canonical suite in [`nfdi4plants/elab2arc/fair_evaluation`](https://github.com/nfdi4plants/elab2arc/tree/main/fair_evaluation) ([`FAIR_EVALUATION_REPORT.md`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/FAIR_EVALUATION_REPORT.md) · [`fair_evaluation_results.json`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/fair_evaluation_results.json)), where unit tests enforce `33/33` exact parity with the browser evaluator.

---

## Visual Overview

![Benchmark Figure B1: Extraction accuracy per model and mode, accuracy by length of the entry, FAIR content score, runtime and cost](figures/Fig1_main_overview.png)
*Benchmark Figure B1 (prompt v8, one run per entry, n = 1; F1 = Strict Cell F1 over (value, unit) pairs): extraction accuracy per model and mode, accuracy by length of the entry, FAIR content score and runtime and cost. The prompt-v6 benchmark uses Record F1 and is not comparable ([PDF](figures/Fig1_main_overview.pdf) · [SVG](figures/Fig1_main_overview.svg) · [full caption](figures/FIGURE_CAPTIONS_BIOINFORMATICS.md)).*

---

## Verify All Tables Offline in 1 Minute

All sanitized predictions (`llm.json` + `isa.assay.xlsx` in `results/outputs/`) and de-identified curator workbooks can be re-scored and verified against every published CSV number without network access or API keys (**requires Python 3.12+**, tested on `3.13.9` with `openpyxl`):

```bash
cd s11-v8-evaluation
python3.13 scripts/verify_tables.py
python3.13 scripts/audit_sanitization.py
```

To regenerate [`results/summary_table1b.csv`](results/summary_table1b.csv), [`results/runs_5primary_v8.csv`](results/runs_5primary_v8.csv), and [`results/runs_stress70.csv`](results/runs_stress70.csv):

```bash
python3.13 scripts/score_v8_benchmark.py
```

---

## Table 1B Summary: Five Curated eLabFTW Entries (`239` Strict Cells)

All values below are recomputed offline by [`scripts/verify_tables.py`](scripts/verify_tables.py). `Values found` = Strict Cell Recall; `Values correct` = Strict Cell Precision; `Cost / entry` uses official uncached vendor API list prices (for CLI Fast runs on Claude/Gemini, normalized bare-HTTP input cost is shown alongside raw CLI totals in brackets). All `v8†` runs achieve **`0` ontology leaks**.

| Model | Mode (Commit) | `#85318` | `#73918` | `#51585` | `#71968` | `#72729` | Found (R) | Correct (P) | Mean Strict F1 | Col F1 | Rec F1 | Avg Time | Cost / entry |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Claude-Opus-5-5** | Fast (`v8†`, `eab1193`) | 0.927 | 0.957 | **1.000** | **0.940** | **0.878** | 98.6% | 90.2% | **0.940** | **0.648** | **0.576** | 128.4 s | ~$0.344 (raw $0.408) |
| **Gemini-4-Neon** | Fast (`v8†`, `eab1193`) | 0.927 | **0.965** | 0.968 | 0.911 | 0.866 | **99.1%** | 87.3% | **0.927** | 0.560 | 0.543 | 187.0 s | ~$0.487 (raw $0.536) |
| **MiniMax-M4** | Fast (`v8†`, `eab1193`) | 0.912 | 0.948 | 0.968 | 0.851 | 0.782 | 97.6% | 82.8% | **0.892** | 0.528 | 0.406 | 319.3 s | $0.141 |
| **MiniMax-M3.1-Flash** | **Automatic** (`v8†`, `7685766`) | 0.880 | 0.930 | 0.968 | 0.828 | 0.795 | 89.4% | 87.2% | **0.880** | 0.486 | 0.346 | 48.5 s | **$0.0085** |
| **Inkling-2-Mini-4bit** | Automatic (`oMLX†`, `2026-12-08`) | 0.648 | 0.964 | **1.000** | 0.719 | 0.697 | 72.4% | **95.1%** | **0.806** | 0.340 | 0.268 | 72.0 s | **$0** (local) |
| **MiniMax-M3.1-Flash** | Agent (`pre-v8`, `2026-12-10`)* | 0.918 | 0.711 | 0.933 | 0.853 | 0.843 | 85.7% | 87.5% | 0.852 | 0.464 | 0.301 | 234.2 s | $0.0292 |
| **MiniMax-M3.1-Flash** | Fast (`v8†`, `eab1193`) | 0.927 | 0.930 | 0.333 | 0.841 | 0.811 | 80.8% | 85.0% | 0.768 | 0.453 | 0.408 | **42.5 s** | $0.0088 |

*\† Replicate & provenance notes:* Each `v8†` and `oMLX†` configuration was evaluated once per notebook (**`n = 1`**, no run-to-run variance estimated; the `n = 3` repeatability benchmark in Benchmark Figure B4A applies to the October 2026 Prompt `v6` baseline in `../s11-manual-annotation/`). In `Claude-Opus-5-5` Fast `v8†`, `#85318`, `#73918`, and `#51585` ran via the `agy` bridge (`claude-opus-5-5-high`) while `#71968` and `#72729` ran via `claude -p` (`claude-opus-5-5`; per-entry transport is recorded in [`results/run_metadata.json`](results/run_metadata.json)). In `MiniMax-M3.1-Flash` Automatic `v8†`, `#72729` (`ux511`) had `validationOk = false` (`repairAccepted = true`, `0.795` F1, recorded in `validation_ok` in `results/runs_5primary_v8.csv`); both pre-v8 runs (`agent_dec10`, `omlx_automatic`) have `assay_metadata_count = 0`. In the 2026-12-10 `pre-v8` multi-turn Agent run on `#71968`, a transient upstream stream error triggered automatic `oneshot_fallback` cleanly; see [`results/run_metadata.json`](results/run_metadata.json).

---

## `#70` Glucose/CCCP Multi-Month Stress Test (`186` Strict Gold Cells / `304` Rows)

Source files in [`datasets/protocol_inputs/glucose.md`](datasets/protocol_inputs/glucose.md) and [`datasets/manual_annotations/glucose_manual_annotation_B_curator.xlsx`](datasets/manual_annotations/glucose_manual_annotation_B_curator.xlsx) were de-identified identically to [`../s11-manual-annotation/`](../s11-manual-annotation/) with **`0.0000` verified score drift** (`glucose_manual_annotation_B_curator.xlsx` also retains a `22.2%` / `54 of 243` sample-row date ambiguity in the raw eLabFTW source where R08 and R09 day-2/3 headings reuse earlier dates; see [`docs/METHODS.md`](docs/METHODS.md)).

| Model | Mode | Strict Cell P / R / F1 (`TP / Pred`) | Col F1 | Record F1 | Tables / Rows / Fac | Ont Acc (Leaks) | Time | Tokens (`In / Out`) | Uncached API Cost |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Claude-Opus-5-5** | Thorough (`4t`, `eab1193`) | 0.565 / 0.957 / **0.711** (`178 / 315`) | **0.608** | **0.584** | 13 / 400 / 1 | 1,678 (`0`) | 267.1 s | 258,212 / 35,972 | $1.752 (CLI cached $1.414) |
| **MiniMax-M3.1-Flash** | **Automatic** (`2t`, `7685766`) | 0.654 / 0.763 / **0.705** (`142 / 217`) | 0.414 | 0.281 | 30 / 244 / 5 | 1,263 (`0`) | 77.1 s | 61,025 / 21,418 | **$0.022** |
| **MiniMax-M3.1-Flash** | Fast (`1t`, `eab1193`) | 0.552 / 0.860 / **0.672** (`160 / 290`) | 0.458 | 0.465 | 16 / 331 / 4 | 2,427 (`0`) | **66.6 s** | 25,311 / 25,095 | **$0.019** |
| **Gemini-4-Neon** | Thorough (`4t`, `eab1193`) | 0.468 / **0.989** / **0.636** (`184 / 393`) | 0.462 | 0.581 | 11 / 344 / 1 | 2,367 (`0`) | 336.5 s | 280,424 / 57,650 | $1.706 |
| **MiniMax-M3.1-Flash** | Thorough (`8t`, `eab1193`) | 0.483 / 0.892 / **0.626** (`166 / 344`) | 0.478 | 0.422 | 10 / 398 / 1 | 4,469 (`0`) | 292.2 s | 386,560 / 70,435 | $0.100 |
| **MiniMax-M3.1-Flash** | Agent (`7t`, `pre-v8 Dec 10`) | 0.507 / 0.769 / 0.611 (`143 / 282`) | 0.503 | 0.404 | 24 / 386 / 1 | 1,689 (`0`) | 416.1 s | 420,460 / 78,167 | $0.110 |
| **Inkling-2-Mini-4bit** | Automatic (`3t`, `oMLX†`) | **1.000** / 0.097 / 0.176 (`18 / 18`) | 0.346 | 0.035 | 7 / 21 / 0 | 45 (`0`) | 68.8 s | 108,917 / 2,572 | **$0** (local) |

---

## Further Benchmark Figures (B2-B4)

![Benchmark Figure B2: Per-notebook strict cell F1 matrix and #70 multi-month stress decomposition](figures/Fig2_extraction_matrix_stress70.png)
*Benchmark Figure B2 (`†` `n = 1`): Per-notebook Strict `(Value, Unit)` Cell F1 (framed cells indicate column leaders at displayed 2-decimal precision) and metric decomposition on `#70` across 5 of 7 evaluated configurations ([PDF](figures/Fig2_extraction_matrix_stress70.pdf) · [SVG](figures/Fig2_extraction_matrix_stress70.svg) · [captions](figures/FIGURE_CAPTIONS_BIOINFORMATICS.md)).*

![Benchmark Figure B3: Symmetric 5-level RDA FAIR maturity across pillars and hosting layers](figures/Fig3_fair_maturity_audit.png)
*Benchmark Figure B3: Symmetric 5-level RDA FAIR Data Maturity across pillars (`17` built raw/deterministic ARCs, `13` paired LLM ARCs, and full `20`-ARC corpus mean, `0/33` ISA-API errors) and local Git vs. intrinsic vs. live DataHUB scores ([PDF](figures/Fig3_fair_maturity_audit.pdf) · [SVG](figures/Fig3_fair_maturity_audit.svg) · [captions](figures/FIGURE_CAPTIONS_BIOINFORMATICS.md)).*

![Benchmark Figure B4: v6 run-to-run reproducibility and precision–recall shift to #70 stress](figures/Fig4_reliability_pr_frontier.png)
*Benchmark Figure B4: Prompt `v6` run-to-run repeatability (`n = 3` replicates from [`../s11-manual-annotation/`](../s11-manual-annotation/), median `SD = ±0.03`) and Strict Cell Precision–Recall shift from 5-ELN means to `#70` Thorough extractions ([PDF](figures/Fig4_reliability_pr_frontier.pdf) · [SVG](figures/Fig4_reliability_pr_frontier.svg) · [captions](figures/FIGURE_CAPTIONS_BIOINFORMATICS.md)).*

---

## Layout

| Path | Contents |
|---|---|
| `datasets/` | De-identified `#70` input Markdown (`glucose.md`) and curator workbook (`glucose_manual_annotation_B_curator.xlsx`); the 5 primary inputs and curator workbooks are reused from [`../s11-manual-annotation/datasets/`](../s11-manual-annotation/datasets/) |
| `docs/` | [`METHODS.md`](docs/METHODS.md), [`REPRODUCE.md`](docs/REPRODUCE.md), and extracted Prompt `v8` system/one-shot templates in [`docs/prompts/`](docs/prompts/) |
| `results/` | Recomputed CSV tables, [`sampling_and_pricing.json`](results/sampling_and_pricing.json), [`run_metadata.json`](results/run_metadata.json), and 42 sanitized `outputs/<model_mode>/<case>/{llm.json,isa.assay.xlsx}` pairs |
| `scripts/` | [`score_v8_benchmark.py`](scripts/score_v8_benchmark.py), [`verify_tables.py`](scripts/verify_tables.py), [`audit_sanitization.py`](scripts/audit_sanitization.py), and portable [`run_v8_benchmark.mjs`](scripts/run_v8_benchmark.mjs) |
| `figures/` | Benchmark Figures B1-B4 (`.pdf`, `.svg`, `.png`), [`generate_bioinformatics_figures.py`](figures/generate_bioinformatics_figures.py), and [`FIGURE_CAPTIONS_BIOINFORMATICS.md`](figures/FIGURE_CAPTIONS_BIOINFORMATICS.md) |
