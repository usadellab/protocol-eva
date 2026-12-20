# Protocol Evaluation (protocol-eva)

Benchmark framework for evaluating LLM models on protocol-to-ISA conversion.

## Structure

```
protocol-eva/
├── datasets/                    # Protocol test data
│   ├── test_set_1/              # 70 protocols (10 per category)
│   ├── test_set_2/
│   ├── test_set_3/
│   ├── test_set_4/
│   ├── test_set_5/              # 5 × 70 = 350 total test protocols
│   └── target_protocol/         # Reference examples (elabFTW)
│
├── scripts/                     # Evaluation tools
│   ├── lmstudio_model_benchmark.py  # Main benchmark runner
│   └── protocol_parser.py           # Protocol text extraction
│
├── results/                     # Benchmark outputs
│   ├── lmstudio_results/        # Model outputs
│   │   ├── gpt-oss-20b/
│   │   ├── qwen3-235b-mlx/
│   │   └── ...
│   ├── .benchmark_state/        # Progress tracking
│   ├── FINAL_SUMMARY.md         # Complete evaluation report
│   ├── OUTPUT_ANALYSIS.md
│   └── DATAFILE_HALLUCINATION.md
│
├── docs/                        # Documentation
│   └── CLAUDE.md                # Full project documentation
│
├── s11-manual-annotation/       # October 2026 Prompt v6 baseline against curator annotations
│
├── s11-v8-evaluation/           # December 2026 Prompt v8, Automatic/Fast/Thorough modes, local oMLX, & #70 stress test
│
└── fair-evaluation/             # Part A FAIR evaluation hub (links to nfdi4plants/elab2arc/fair_evaluation)
```

## s11-manual-annotation
Five eLabFTW entries converted to ISA assay tables by LLMs with Prompt v6 and scored (record precision, recall, F1) against manual annotations (snapshot 2026-10-08). See [`s11-manual-annotation/README.md`](s11-manual-annotation/README.md).

## s11-v8-evaluation (Latest Prompt v8†, Modes & #70 Stress Test)
December 2026 evaluation covering:
- **Prompt v8† (`eab1193` / `7685766`)** across **Fast** (1-shot), **Automatic** (`hybrid_fast` 2-step default), **Thorough** (multi-turn tool loop), and private on-device **oMLX** (`Inkling-2-Mini-4bit`, `0` bytes uploaded).
- **Five curated eLabFTW notebooks (`239` strict cells):** `Claude-Opus-5-5` Fast `v8†` `0.940` (`0.648` Col F1), `Gemini-4-Neon` Fast `v8†` `0.927`, `MiniMax-M4` Fast `v8†` `0.892`, `MiniMax-M3.1-Flash` Automatic `v8†` `0.880` (`48.5 s`, `$0.0085`/entry) vs. Fast `v8†` `0.768`, and `Inkling-2-Mini-4bit` local oMLX `0.806` (`95.1%` precision). All `v8†` runs achieve `0` ontology leaks.
- **~6-month stress test (`#70`, `27` A4 pages across `40` distinct dates / `44` headings, `186` strict cells):** `Claude-Opus-5-5` Thorough `0.711` (`95.7%` recall), `MiniMax-M3.1-Flash` Automatic `0.705` (`77.1 s`, `$0.022`) and Fast `0.672` (`$0.019`), `Gemini-4-Neon` Thorough `0.636` (`98.9%` recall), `MiniMax-M3.1-Flash` Thorough `0.626`. (`†` denotes `n = 1` single evaluation run per model × entry; `n = 3` repeatability is reported separately in `s11-manual-annotation/`.)
- **Offline verification (Python 3.12+):** `cd s11-v8-evaluation && python3.13 scripts/verify_tables.py && python3.13 scripts/audit_sanitization.py`.
- See [`s11-v8-evaluation/README.md`](s11-v8-evaluation/README.md).

![Benchmark Figure B1: Extraction accuracy per model and mode, accuracy by length of the entry, FAIR content score, runtime and cost](s11-v8-evaluation/figures/Fig1_main_overview.png)
*Benchmark Figure B1 (prompt v8, one run per entry, n = 1; F1 = Strict Cell F1 over (value, unit) pairs): extraction accuracy per model and mode, accuracy by length of the entry, FAIR content score and runtime and cost. The prompt-v6 benchmark uses Record F1 and is not comparable ([PDF](s11-v8-evaluation/figures/Fig1_main_overview.pdf) · [SVG](s11-v8-evaluation/figures/Fig1_main_overview.svg) · [full caption](s11-v8-evaluation/figures/FIGURE_CAPTIONS_BIOINFORMATICS.md)).*

<details>
<summary>Additional benchmark figures (Benchmark Figures B2-B4: per-notebook matrix &amp; #70 stress, FAIR pillar audit, reproducibility &amp; P–R shift)</summary>

![Benchmark Figure B2: Per-notebook strict cell F1 matrix and #70 multi-month stress decomposition](s11-v8-evaluation/figures/Fig2_extraction_matrix_stress70.png)
*Benchmark Figure B2: Per-notebook Strict `(Value, Unit)` Cell F1 and `#70` multi-month stress decomposition ([PDF](s11-v8-evaluation/figures/Fig2_extraction_matrix_stress70.pdf) · [SVG](s11-v8-evaluation/figures/Fig2_extraction_matrix_stress70.svg)).*

![Benchmark Figure B3: Symmetric 5-level RDA FAIR maturity across pillars and hosting layers](s11-v8-evaluation/figures/Fig3_fair_maturity_audit.png)
*Benchmark Figure B3: Symmetric 5-level RDA FAIR Data Maturity across pillars (`17` built raw/deterministic, `13` paired LLM, `20`-ARC corpus) and hosting layers ([PDF](s11-v8-evaluation/figures/Fig3_fair_maturity_audit.pdf) · [SVG](s11-v8-evaluation/figures/Fig3_fair_maturity_audit.svg)).*

![Benchmark Figure B4: v6 run-to-run reproducibility and precision–recall shift to #70 stress](s11-v8-evaluation/figures/Fig4_reliability_pr_frontier.png)
*Benchmark Figure B4: Prompt `v6` run-to-run repeatability (`n = 3`, median `SD = ±0.03`) and Strict Cell Precision–Recall shift from 5-ELN means to `#70` ([PDF](s11-v8-evaluation/figures/Fig4_reliability_pr_frontier.pdf) · [SVG](s11-v8-evaluation/figures/Fig4_reliability_pr_frontier.svg)).*

</details>

## FAIR Self-Assessment (Part A)
See [`fair-evaluation/README.md`](fair-evaluation/README.md) for the local hub, summary tables, and links to all `33` validated ISA-JSON packages hosted in [`nfdi4plants/elab2arc/fair_evaluation`](https://github.com/nfdi4plants/elab2arc/tree/main/fair_evaluation) (verified by `6/6` JS↔Python parity tests in [`tests/unit/fair-evaluator.test.js`](https://github.com/nfdi4plants/elab2arc/blob/main/tests/unit/fair-evaluator.test.js)):

| Evaluation Layer | Corpus Scope & Result | Primary Artifact |
|---|---|---|
| **Layer 1: ISA-API Structural & Semantic** | **`0/33`** ISA-JSON validation errors (`isatools`, `115` assays, `1,059` processes, `5,663` parameters, `3,160` units, `757` terms) | [`FAIR_EVALUATION_REPORT.md`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/FAIR_EVALUATION_REPORT.md) |
| **Layer 2: ARC 2.0 / `invenio@3.2.0` Packaging** | **`17/17`** built ARCs satisfy canonical ARC layout & Invenio validation metadata (`0/17` auto-LICENSE, preserving explicit author choice) | [`generated/`](https://github.com/nfdi4plants/elab2arc/tree/main/fair_evaluation/generated) |
| **Layer 3: Symmetric 5-Level RDA FAIR Maturity** | Curated 5 ELNs: **`36.1% → 47.2% → 82.8%`** intrinsic (**`83.0%`** live DataHUB); Full 20-ARC corpus **`76.3%`** live (`81.4%` across `13` paired LLM builds) | [`fair_evaluation_results.json`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/fair_evaluation_results.json) & [`evaluate_fair.py`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/evaluate_fair.py) |

## Quick Start

```bash
# Run benchmark (load model in LM Studio first)
cd scripts
python3 lmstudio_model_benchmark.py --model-key gpt-oss-20b

# List available models
python3 lmstudio_model_benchmark.py --list-models

# Parse raw protocols
python3 protocol_parser.py --input ../datasets/raw/ --output parsed/
```

## Test Sets

| Set | Protocols | Categories |
|-----|-----------|------------|
| test_set_1 | 70 | 7 categories × 10 |
| test_set_2 | 70 | Random selection |
| test_set_3 | 70 | Random selection |
| test_set_4 | 70 | Random selection |
| test_set_5 | 70 | Random selection |
| **Total** | **350** | |

## Categories

- Bacterial_Cultivation
- Bioinformatics
- DNA_Extraction
- PCR
- RNA_Extraction
- Sequencing
- Transformation

## Models Tested

| Model | Success Rate | Avg Score | Avg Latency |
|-------|--------------|-----------|-------------|
| GPT-OSS-20B | 100% | 130.2/100 | 8.2s |
| Qwen3-235B-MLX | 100% | 139.6/100 | 46.1s |
| GPT-OSS-120B | 85.7% | 149.1/100 | 32.9s |
| Gemma-4-31B | 71.4% | 118.7/100 | 105.5s |

**Best for Production**: GPT-OSS-20B (fastest + reliable)
**Best for Quality**: Qwen3-235B-MLX (highest extraction)

## Documentation

See `docs/CLAUDE.md` for full documentation including:
- Data collection methodology
- Model selection criteria
- LM Studio settings
- Statistical analysis
- Hallucination detection