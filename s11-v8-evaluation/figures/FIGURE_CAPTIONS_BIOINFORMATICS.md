# Oxford *Bioinformatics* Publication Figure Suite — Specifications & Captions

All four multi-panel figures are generated programmatically at 178 mm double-column width using pure `#FFFFFF` backgrounds, sans-serif typography (`pdf.fonttype=42`, editable text in `.svg`, 600 DPI `.png`), and a colorblind-safe Okabe–Ito / `cividis` palette paired with distinct markers, line styles, and hatching patterns.

Generator script: [`generate_bioinformatics_figures.py`](./generate_bioinformatics_figures.py)

| Figure | Dimensions (W × H) | Panels | Formats |
|---|---:|---|---|
| **Figure 1** | 178 × 145 mm | A–D | [`Fig1_main_overview.pdf`](./Fig1_main_overview.pdf), [`svg`](./Fig1_main_overview.svg), [`png`](./Fig1_main_overview.png) |
| **Figure 2** | 178 × 90 mm | A–B | [`Fig2_extraction_matrix_stress70.pdf`](./Fig2_extraction_matrix_stress70.pdf), [`svg`](./Fig2_extraction_matrix_stress70.svg), [`png`](./Fig2_extraction_matrix_stress70.png) |
| **Figure 3** | 178 × 82 mm | A–B | [`Fig3_fair_maturity_audit.pdf`](./Fig3_fair_maturity_audit.pdf), [`svg`](./Fig3_fair_maturity_audit.svg), [`png`](./Fig3_fair_maturity_audit.png) |
| **Figure 4** | 178 × 84 mm | A–B | [`Fig4_reliability_pr_frontier.pdf`](./Fig4_reliability_pr_frontier.pdf), [`svg`](./Fig4_reliability_pr_frontier.svg), [`png`](./Fig4_reliability_pr_frontier.png) |

---

## Captions

**Figure 1. End-to-end extraction scaling, FAIR content gain, and runtime–cost Pareto frontier in elab2ARC.**
(**A**) Mean F1 across the five curated eLabFTW notebooks (`#51585`, `#85318`, `#73918`, `#71968`, `#72729`), comparing the legacy Prompt `v6` baseline (`Claude Opus v6*`, Record F1 `0.591`, `n = 3`) against current `v8†` / `oMLX†` configurations (`MiniMax-M3.1-Flash Fast` `0.768`, `Inkling-2-Mini-4bit` local `oMLX†` `0.806`, `MiniMax-M3.1-Flash Automatic` `0.880`, `MiniMax-M4` `0.892`, `Gemini-4-Neon` `0.927`, and `Claude-Opus-5-5` `0.940`; `†` denotes `n = 1` single run per notebook, `+0.349` cross-metric gain vs. `v6*`).
(**B**) Extraction F1 scaling across complexity tiers: 4 standard notebooks (`3–7` A4 pages), the `~4`-month cloning notebook (`#72729`, `14` A4 pages), and the `~6`-month Glucose/CCCP stress notebook (`#70`, `27` A4 pages, `2025-08-27`–`2026-02-24`, `40` distinct calendar dates across `44` markdown headings). Thorough multi-turn execution maintains high strict cell recall (`89%–99%`) on `#70` (`Claude-Opus-5-5` `0.711`, `Gemini-4-Neon` `0.636`, `MiniMax-M3.1-Flash` `0.626`) relative to legacy `Opus v6` (`0.514` Record F1).
(**C**) Symmetric 5-level (`0.00–1.00`) intrinsic content FAIR maturity (9 indicators: `F2, F3, I1–I3, R1–R1.3`) from `nfdi4plants/elab2arc/fair_evaluation` across curated ELNs (`36.1% → 47.2% → 82.8%`; full 15-indicator DataHUB score `83.0%`), `#70` stress (`36.1% → 47.2% → 83.3%`), 70 protocols.io workflows (`11.1% → 47.2% → 77.8%`), and 4 multi-ELN formats (`40.3% → 50.7%` deterministic intrinsic; full 15-indicator live DataHUB score `63.7%`), with `0/33` ISA-API errors across the full corpus.
(**D**) Speed–accuracy–cost Pareto frontier (log-scale runtime in seconds vs. 5-ELN mean Strict `(Value, Unit)` Cell F1); per-notebook USD costs are calculated from observed tokens using official uncached vendor API list rates.

**Figure 2. Per-notebook extraction matrix and `#70` multi-month stress decomposition.**
(**A**) Strict `(Value, Unit)` Cell F1 across individual curated notebooks (`#51585` to `#72729`), 5-ELN mean, and `#70` (`cividis` perceptually uniform scale; framed cells indicate column leaders at displayed 2-decimal precision; `—` marks MiniMax-M4 not evaluated separately on `#70`; `†` denotes `n = 1`).
(**B**) Metric decomposition on the `#70` Glucose/CCCP gold standard (`186` strict numeric `(Value, Unit)` cells, `65` headers, `304` target rows) from `../results/runs_stress70.csv`, showing `5` of `7` evaluated `#70` configurations: `Claude-Opus-5-5` Thorough (`4` turns, `267 s`, `F1=0.711`), `MiniMax-M3.1-Flash` Automatic (`2` turns, `77 s`, `F1=0.705`), `MiniMax-M3.1-Flash` Fast (`1` turn, `67 s`, `F1=0.672`), `Gemini-4-Neon` Thorough (`4` turns, `336 s`, `F1=0.636`), and `MiniMax-M3.1-Flash` Thorough (`8` turns, `292 s`, `F1=0.626`) — excluding pre-v8 Agent (`F1=0.611`) and `Inkling-2-Mini-4bit` (`F1=0.176`), both reported in `../results/runs_stress70.csv`.

**Figure 3. Symmetric 5-level RDA FAIR Data Maturity assessment across pillars and hosting layers.**
(**A**) Pillar-level maturity scores (`F1–F4`, `A1–A2`, `I1–I3`, `R1–R1.3`), 9-indicator intrinsic content score, and full 15-indicator live DataHUB score across the `17` built ARC raw inputs (`30.1%` full / `26.8%` intrinsic, `13` paired + `4` multi-ELN), `17` deterministic live builds (`62.2%` / `48.0%`), `13` paired LLM-assisted builds (`81.4%` / `80.1%`), and the full `20`-ARC validated corpus (`76.3%`, `115` assays, `1,059` processes, `5,663` parameters, `0/33` ISA-API errors, `17/17` ARC 2.0 compliant).
(**B**) Paired comparison separating local Git repositories (open circles, `15` indicators), repository-independent intrinsic metadata/semantics (diamonds, `9` indicators), and live DataHUB publication (squares, `15` indicators).

**Figure 4. Extraction reproducibility and precision–recall trajectory from 5-ELN means to the multi-month stress test.**
(**A**) Run-to-run repeatability across `n = 3` independent replicates per model–notebook pair (`Claude Sonnet 5.5`, `Gemma-4-31B` local LM Studio, and `Gemma-4-31B` cluster vLLM from [`../../s11-manual-annotation/`](../../s11-manual-annotation/), `15/15` completed cleanly with median `SD = ±0.03`).
(**B**) Strict Cell Precision vs. Recall landscape with dashed iso-F1 contours (`0.60–0.95`). Dotted arrows connect 5-ELN means (filled symbols) to `#70` Thorough-mode extractions (`Claude-Opus-5-5`, `Gemini-4-Neon`, and `MiniMax-M3.1-Flash` Automatic→Thorough); `MiniMax-M3.1-Flash` Automatic `#70` (`0.705`) is also plotted as an open triangle without a trajectory line.
