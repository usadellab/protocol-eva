# Benchmark Figures B1-B4: Specifications and Captions

These figures belong to the benchmark repository and are not the figures of the manuscript.

All four multi-panel figures are generated programmatically at 178 mm double-column width using pure `#FFFFFF` backgrounds, sans-serif typography (`pdf.fonttype=42`, editable text in `.svg`, 600 DPI `.png`), and a colorblind-safe Okabe–Ito / `cividis` palette paired with distinct markers, line styles, and hatching patterns.

Generator script: [`generate_bioinformatics_figures.py`](./generate_bioinformatics_figures.py)

| Figure | Dimensions (W × H) | Panels | Formats |
|---|---:|---|---|
| **Benchmark Figure B1** | 178 × 145 mm | A–D | [`Fig1_main_overview.pdf`](./Fig1_main_overview.pdf), [`svg`](./Fig1_main_overview.svg), [`png`](./Fig1_main_overview.png) |
| **Benchmark Figure B2** | 178 × 90 mm | A–B | [`Fig2_extraction_matrix_stress70.pdf`](./Fig2_extraction_matrix_stress70.pdf), [`svg`](./Fig2_extraction_matrix_stress70.svg), [`png`](./Fig2_extraction_matrix_stress70.png) |
| **Benchmark Figure B3** | 178 × 82 mm | A–B | [`Fig3_fair_maturity_audit.pdf`](./Fig3_fair_maturity_audit.pdf), [`svg`](./Fig3_fair_maturity_audit.svg), [`png`](./Fig3_fair_maturity_audit.png) |
| **Benchmark Figure B4** | 178 × 84 mm | A–B | [`Fig4_reliability_pr_frontier.pdf`](./Fig4_reliability_pr_frontier.pdf), [`svg`](./Fig4_reliability_pr_frontier.svg), [`png`](./Fig4_reliability_pr_frontier.png) |

---

## Captions

**Benchmark Figure B1. Extraction accuracy, length of the entry, FAIR content score, and runtime and cost of elab2ARC (prompt v8).**
All F1 values are Strict Cell F1: for each entry, the unique (value, unit) pairs in the generated ISA tables are compared with those in the manual annotation; a pair counts as correct only if value and unit both match (position in the table is not considered). Recall = share of annotated pairs found, precision = share of generated pairs that are correct. Each model and mode was run once per entry (n = 1). Modes: Fast = one model call; Automatic (default) = one call for short entries, agent path for long entries and entries with tables; Thorough = always the agent path.
(**A**) Mean F1 over the five benchmark entries (`#51585`, `#85318`, `#73918`, `#71968`, `#72729`) per model and mode, with mean cost (uncached API list prices) and runtime per entry. *Inkling-2-Mini ran locally with oMLX on an earlier elab2ARC version (8 December 2026).
(**B**) F1 by length of the entry: mean of the four shorter entries (3-7 A4 pages), the long entry `#72729` (14 pages, about 4 months) and the stress-test notebook `#70` (27 pages, about 6 months). Claude Opus 5.5 and Gemini-4-Neon used Fast mode, MiniMax-M3.1-Flash Automatic mode; for `#70` all three used Thorough mode (MiniMax-M3.1-Flash Automatic on `#70`: F1 0.705). Recall in brackets.
(**C**) FAIR score for the content (nine principles: F2, F3, I1-I3, R1-R1.3), five-level rules adapted from the RDA FAIR Data Maturity Model, mean per corpus: original entry, ARC converted without LLM and ARC converted with LLM support (no LLM run for the four ELN formats). Data: `nfdi4plants/elab2arc/fair_evaluation`. Table 1A of the manuscript reports the mean over the 12 ARCs built from 75 entries (22%, 47%, 77%).
(**D**) Mean F1 over the five entries against mean runtime per entry (log scale), with cost per entry. Dashed line: highest accuracy reached for a given runtime. **Multi-turn agent run of 10 December 2026 (earlier version).

*Comparability:* The prompt-v6 benchmark (`../../s11-manual-annotation/`, Supplementary File S2) uses the same manual annotation but scores whole records (Record F1), a much stricter measure. Its numbers are therefore not shown in this figure and must not be compared with Strict Cell F1. On the same Record F1 measure, Claude Opus 5.5 reaches 0.576 with prompt v8 (Table 1B summary, column Rec F1) and 0.591 with prompt v6.

**Benchmark Figure B2. Per-notebook extraction matrix and `#70` multi-month stress decomposition.**
(**A**) Strict `(Value, Unit)` Cell F1 across individual curated notebooks (`#51585` to `#72729`), 5-ELN mean, and `#70` (`cividis` perceptually uniform scale; framed cells indicate column leaders at displayed 2-decimal precision; `—` marks MiniMax-M4 not evaluated separately on `#70`; `†` denotes `n = 1`).
(**B**) Metric decomposition on the `#70` Glucose/CCCP gold standard (`186` strict numeric `(Value, Unit)` cells, `65` headers, `304` target rows) from `../results/runs_stress70.csv`, showing `5` of `7` evaluated `#70` configurations: `Claude-Opus-5-5` Thorough (`4` turns, `267 s`, `F1=0.711`), `MiniMax-M3.1-Flash` Automatic (`2` turns, `77 s`, `F1=0.705`), `MiniMax-M3.1-Flash` Fast (`1` turn, `67 s`, `F1=0.672`), `Gemini-4-Neon` Thorough (`4` turns, `336 s`, `F1=0.636`), and `MiniMax-M3.1-Flash` Thorough (`8` turns, `292 s`, `F1=0.626`) — excluding pre-v8 Agent (`F1=0.611`) and `Inkling-2-Mini-4bit` (`F1=0.176`), both reported in `../results/runs_stress70.csv`.

**Benchmark Figure B3. Symmetric 5-level RDA FAIR Data Maturity assessment across pillars and hosting layers.**
(**A**) Pillar-level maturity scores (`F1–F4`, `A1–A2`, `I1–I3`, `R1–R1.3`), 9-indicator intrinsic content score, and full 15-indicator live DataHUB score across the `17` built ARC raw inputs (`30.1%` full / `26.8%` intrinsic, `13` paired + `4` multi-ELN), `17` deterministic live builds (`62.2%` / `48.0%`), `13` paired LLM-assisted builds (`81.4%` / `80.1%`), and the full `20`-ARC validated corpus (`76.3%`, `115` assays, `1,059` processes, `5,663` parameters, `0/33` ISA-API errors, `17/17` ARC 2.0 compliant).
(**B**) Paired comparison separating local Git repositories (open circles, `15` indicators, shown across all five ARC rows including `55.0%` for `#70` and `51.7%` for `protocols.io`), repository-independent intrinsic metadata/semantics (diamonds, `9` indicators), live DataHUB publication (squares, `15` indicators), and source eLabFTW server hosting for unconverted raw notebooks (triangles, `15` indicators).

**Benchmark Figure B4. Extraction reproducibility and precision–recall trajectory from 5-ELN means to the multi-month stress test.**
(**A**) Run-to-run repeatability across `n = 3` independent replicates per model–notebook pair (`Claude Sonnet 5.5`, `Gemma-4-31B` local LM Studio, and `Gemma-4-31B` cluster vLLM from [`../../s11-manual-annotation/`](../../s11-manual-annotation/), `15/15` completed cleanly with median `SD = ±0.03`).
(**B**) Strict Cell Precision vs. Recall landscape with dashed iso-F1 contours (`0.60–0.95`). Dotted arrows connect 5-ELN means (filled symbols) to `#70` Thorough-mode extractions (`Claude-Opus-5-5`, `Gemini-4-Neon`, and `MiniMax-M3.1-Flash` Automatic→Thorough); `MiniMax-M3.1-Flash` Automatic `#70` (`0.705`) is also plotted as an open triangle without a trajectory line.
