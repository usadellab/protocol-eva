# Reproducing `s11-v8-evaluation`

## 1. Offline Score & Table Verification (Recommended, < 30 seconds)

Requires **Python 3.12+** (tested on `3.13.9`; the imported [`../../s11-manual-annotation/scripts/28_score_extraction.py`](../../s11-manual-annotation/scripts/28_score_extraction.py) uses PEP 701 f-string syntax, so older Python versions such as macOS default `3.9` or `3.10`/`3.11` fail with `SyntaxError`) with `openpyxl` (plus `scipy` if installed, or the pure-Python Hungarian fallback in `28_score_extraction.py`):

```bash
cd s11-v8-evaluation

# 1. Verify all CSV tables and Table 1B / #70 scores directly from sanitized outputs
python3.13 scripts/verify_tables.py

# 2. Verify zero PII, API keys, local user paths, or leftover harness keys
python3.13 scripts/audit_sanitization.py

# 3. Regenerate results CSVs from outputs/ and run_metadata.json
python3.13 scripts/score_v8_benchmark.py
```

## 2. Regenerate Publication Figures

Requires `matplotlib` and `numpy`:

```bash
cd s11-v8-evaluation/figures
python3 generate_bioinformatics_figures.py
```

This writes `Fig1_main_overview`, `Fig2_extraction_matrix_stress70`, `Fig3_fair_maturity_audit`, and `Fig4_reliability_pr_frontier` in vector `.pdf`, editable `.svg`, and 600 DPI `.png`.

## 3. Re-Run Live LLM Extraction (Optional)

Live extraction requires a local clone of [`nfdi4plants/elab2arc`](https://github.com/nfdi4plants/elab2arc) with `tests/unit/node_modules/jsdom` installed:

```bash
# Syntax check
node --check s11-v8-evaluation/scripts/run_v8_benchmark.mjs

# Automatic mode (hybrid_fast default) via DataPLANT community endpoint (no key needed; 150k/day per IP)
node s11-v8-evaluation/scripts/run_v8_benchmark.mjs \
  --elab2arc-dir /path/to/elab2arc \
  --mode automatic \
  --provider dataplan \
  --model MiniMax-M3.1-Flash

# Direct vendor API Fast mode (API key from environment only)
MINIMAX_API_KEY=... node s11-v8-evaluation/scripts/run_v8_benchmark.mjs \
  --elab2arc-dir /path/to/elab2arc \
  --mode fast \
  --provider minimaxi \
  --model MiniMax-M4
```

*Note:* `run_v8_benchmark.mjs` writes raw `<out-dir>/<model>__<mode>/<caseId>/llm.json` extractions (plus local run telemetry) for inspection; generating sanitized `isa.assay.xlsx` workbooks (`conversion-metadata.js`) and `run_metadata.json` requires the elab2ARC web/test workbook serializer, and live LLM outputs vary stochastically across re-runs. The exact sanitized outputs behind all published tables are preserved in `results/outputs/` for deterministic offline auditing.
