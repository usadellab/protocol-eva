# Methods of `s11-v8-evaluation`

## 1. Benchmark Corpora & De-Identification Policy

1. **Five primary curated eLabFTW entries (`239` strict gold cells):**
   - Inputs: [`../../s11-manual-annotation/datasets/protocol_inputs/`](../../s11-manual-annotation/datasets/protocol_inputs/) (`phage.md`, `biolector034.md`, `sdy1.md`, `pux782.md`, `ux511.md`)
   - Reference workbooks: [`../../s11-manual-annotation/datasets/manual_annotations/*_manual_annotation_B_curator.xlsx`](../../s11-manual-annotation/datasets/manual_annotations/) (`#85318 = 85`, `#73918 = 55`, `#51585 = 15`, `#71968 = 41`, `#72729 = 43` unique numeric `(value, unit)` pairs)
2. **Entry `#70` ~6-month Glucose/CCCP stress test (`186` strict gold cells, `65` headers, `304` gold rows):**
   - Input: [`../datasets/protocol_inputs/glucose.md`](../datasets/protocol_inputs/glucose.md) (`27` A4 pages / `26` page footers + trailing unnumbered attachment page, `~67k` characters / `72 KiB`, spanning `2025-08-27`–`2026-02-24` with `44` markdown date headings covering `40` distinct calendar dates).
   - Reference workbook: [`../datasets/manual_annotations/glucose_manual_annotation_B_curator.xlsx`](../datasets/manual_annotations/glucose_manual_annotation_B_curator.xlsx) (`43` distinct dates; re-saved cleanly with `openpyxl` after scrubbing properties). Four annotation dates in runs R08–R09 (`2026-02-11`, `12`, `25`, `26`; `54/243` sample rows) do not appear in the raw ELN markdown because the original R08/R09 day-2/3 sections reused earlier headings (`04.02.26`/`05.02.26` and `28.01.26`/`29.01.26`), capping date-fact recall uniformly across all models.
3. **De-identification, payload hygiene & replicate scope:**
   - Follows [`../../s11-manual-annotation/docs/METHODS.md`](../../s11-manual-annotation/docs/METHODS.md): experimenter/author names, lab initials, experimenter folder tags, institutional affiliations (replaced with `institute (removed)` in `phage` and `biolector034` outputs), private institutional eLabFTW hosts (replaced with `elabftw.example.org`), internal ELN numeric IDs (`<removed>`), persistent eLabID hashes, local workstation paths, Excel workbook properties (`creator`/`lastModifiedBy`/`company` blanked), and raw harness/CLI/prompt/trace metadata are stripped from datasets, `results/outputs/*/*/llm.json`, and `isa.assay.xlsx`.
   - Automated check: [`../scripts/audit_sanitization.py`](../scripts/audit_sanitization.py) uses SHA-256 token digests (to avoid literal re-disclosure) plus structural JSON/XLSX/PDF checks to enforce `0` residual PII, secrets, or leftover harness keys across every file (including itself). Note: pre-de-identification raw `#70` sources cannot be shipped for privacy, so `0.0000` de-identification score drift was verified at build time and cannot be recomputed independently from public files alone.
   - Replicate scope (`†`): All `v8†` and `oMLX†` configurations in `s11-v8-evaluation` are **`n = 1`** single evaluation runs per model × notebook (no run-to-run variance estimated). Repeatability (`n = 3`) is reported separately on the `v6` baseline in [`../../s11-manual-annotation/`](../../s11-manual-annotation/) and Benchmark Figure B4A. Both pre-v8 baselines (`agent_dec10`, `omlx_automatic`) yield `assay_metadata_count = 0`; `minimax-m3.1-flash__automatic_v8` on `#72729` (`ux511`) completed with `validationOk = false` (`repairAccepted = true`, recorded in `validation_ok` in `results/runs_5primary_v8.csv`).

## 2. Evaluation Metrics

Implemented identically in [`../scripts/score_v8_benchmark.py`](../scripts/score_v8_benchmark.py) and verified offline by [`../scripts/verify_tables.py`](../scripts/verify_tables.py):

1. **Strict `(value, unit)` Cell P / R / F1:**
   - Scans every non-metadata worksheet (excluding `isa_*` sheets) and extracts each non-empty `Parameter [...]`, `Factor [...]`, or `Characteristic [...]` column whose cell value parses as a finite numeric scalar (handling decimal commas and thousands separators) paired with its canonicalized `Unit` column (`UNIT_CANON` equating SI symbols and UO unit names such as `°C` / `degree celsius`, `µL` / `microliter`, `× g` / `rcf`).
   - Deduplicates `(number, unit)` pairs per workbook and computes exact set overlap (`TP = |G ∩ P|`), Precision `TP / |P|`, Recall `TP / |G|`, and harmonic mean `F1`.
2. **Column Header F1 (`Col F1`):**
   - Extracts unique parameter/factor/characteristic header names from non-metadata sheets, tokenizes lowercase alphanumeric tokens, matches predicted headers to gold headers greedily by descending token Jaccard similarity (`>= 0.40`), and computes F1.
3. **Record-Level Hungarian F1 (`Rec F1`):**
   - Imported directly from [`../../s11-manual-annotation/scripts/28_score_extraction.py`](../../s11-manual-annotation/scripts/28_score_extraction.py) to compare row-level Hungarian assignments on equal footing with Prompt `v6` baselines.
4. **Ontology Quality Audit:**
   - Counts total populated `Term Accession Number` cells across non-metadata sheets and flags three failure classes: **date leaks** (ISO or `DD.MM.YYYY` dates assigned an accession), **bare-number leaks** (plain numbers assigned a non-unit term accession), and **category leaks** (generic category terms such as `NCIT:C81286`, `NCIT:C25164`, `NCIT:C25341`). All Prompt `v8†` runs achieve `0` total ontology leaks.

## 3. Prompts, Modes, and API Cost Methodology

- Canonical prompt templates extracted directly from [`nfdi4plants/elab2arc`](https://github.com/nfdi4plants/elab2arc) (`commit 7685766` / `eab1193`) are stored in [`prompts/`](prompts/):
  - [`prompts/prompt_v8_oneshot.txt`](prompts/prompt_v8_oneshot.txt) — **Fast** 1-shot mode (`DEFAULT_PROMPT`, `PROMPT_SEED_VERSION = 6`)
  - [`prompts/prompt_v8_hybrid_fast.txt`](prompts/prompt_v8_hybrid_fast.txt) — **Automatic** 2-step mode (`HYBRID_FAST_SYSTEM_PROMPT`, default for `MiniMax-M3.1-Flash`: Turn 1 structured extraction, deterministic ISA validation, optional Turn 2 surgical repair kept only on strict improvement)
  - [`prompts/prompt_v8_agentic.txt`](prompts/prompt_v8_agentic.txt) — **Thorough** multi-turn tool-calling agentic mode (`buildAgentSystemPrompt`, up to 8 turns)
- **Official uncached API pricing** (documented in [`../results/sampling_and_pricing.json`](../results/sampling_and_pricing.json)):
  - `MiniMax-M3.1-Flash`: `$0.15` in / `$0.60` out per 1M tokens (even when accessed via DataPLANT's shared community proxy, usage cost is reported on official uncached API rates, never as "free")
  - `MiniMax-M4`: `$0.80` in / `$3.10` out per 1M tokens (uncapped `max_tokens`)
  - `Claude-Opus-5-5`: `$4.00` in / `$20.00` out per 1M tokens
  - `Gemini-4-Neon`: `$3.00` in / `$15.00` out per 1M tokens (reasoning/thinking tokens billed in output tokens)
  - `Inkling-2-Mini-4bit`: `$0.00` API cost (local Apple Silicon `oMLX` inference, zero remote token upload)
- For CLI/bridge Fast runs (`Claude-Opus-5-5` across 3 `agy` + 2 `claude -p` runs, and `Gemini-4-Neon` across `agy` bridge runs; per-entry `transport` and `modelId` are recorded in [`../results/run_metadata.json`](../results/run_metadata.json)), `runs_5primary_v8.csv` reports raw harness token totals while `summary_table1b.csv` reports **both** raw uncached cost (`$0.408`, `$0.536`) and normalized bare-HTTP input cost (`$0.344`, `$0.487`, approximating bare HTTP input cost by substituting MiniMax-M4's HTTP prompt token counts across the 5 primary entries, mean `6,879` tokens, as a cross-tokenizer proxy).
