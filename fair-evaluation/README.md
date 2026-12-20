# FAIR Self-Assessment Hub (Part A)

> **Canonical executable repository:** [`nfdi4plants/elab2arc/fair_evaluation`](https://github.com/nfdi4plants/elab2arc/tree/main/fair_evaluation)
> Because Layer 1 (`isatools` + ARCtrl ISA-JSON packaging), Layer 2 (`ARC 2.0` / `invenio@3.2.0` validation), and Layer 3 (`js/modules/fair-evaluator.js` live browser self-assessment) run directly on `elab2ARC`'s JavaScript modules, the executable benchmark suite and all `33` validated ISA-JSON packages are maintained in `nfdi4plants/elab2arc` and locked by **`6/6` JS↔Python unit tests** (`tests/unit/fair-evaluator.test.js`, enforcing exact `33/33` package parity).

---

## Direct Links to `nfdi4plants/elab2arc` FAIR Artifacts

| Artifact | Purpose | Link |
|---|---|---|
| FAIR Suite Overview | Quick start, corpus breakdown & summary | [`fair_evaluation/README.md`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/README.md) |
| Full 3-Layer Audit Report | Per-ARC table (`33` packages) & 15-indicator rubric breakdown | [`fair_evaluation/FAIR_EVALUATION_REPORT.md`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/FAIR_EVALUATION_REPORT.md) |
| Machine-Readable Results | Full JSON metrics across all `20` ARCs / `33` packages | [`fair_evaluation/fair_evaluation_results.json`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/fair_evaluation_results.json) |
| Python Validator & Scorer | Runs `isatools.isajson.validate` + ARC 2.0 + 5-level RDA scoring | [`fair_evaluation/evaluate_fair.py`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/evaluate_fair.py) |
| ISA-JSON Corpus Builder | Builds `17` deterministic + `13` paired LLM ARCs via Node + `jsdom` | [`fair_evaluation/build_and_evaluate.js`](https://github.com/nfdi4plants/elab2arc/blob/main/fair_evaluation/build_and_evaluate.js) |
| Generated ISA-JSON Packages | Exported `*_isa.json` artifacts & `manifest.json` | [`fair_evaluation/generated/`](https://github.com/nfdi4plants/elab2arc/tree/main/fair_evaluation/generated) |
| Browser↔Python Parity Tests | Verifies `33/33` exact metric parity against [`js/modules/fair-evaluator.js`](https://github.com/nfdi4plants/elab2arc/blob/main/js/modules/fair-evaluator.js) | [`tests/unit/fair-evaluator.test.js`](https://github.com/nfdi4plants/elab2arc/blob/main/tests/unit/fair-evaluator.test.js) |

---

## Summary of 3-Layer FAIR Evaluation Results

Evaluated across **20 distinct ARCs** (**115 assays**, **1,059 processes**, **5,663 parameter values**, **3,160 unit annotations** [`2,941` grounded UO/QUDT], **757 term annotations**, `13` paired deterministic baseline builds = **`33` ISA-JSON packages**):

- **Layer 1 (`isatools.isajson.validate`):** **`0` errors across all `33/33` ISA-JSON packages**.
- **Layer 2 (DataPLANT ARC 2.0 / `invenio@3.2.0`):** **`17/17`** newly built ARCs satisfy canonical ARC layout (`assays/`, `studies/`, `workflows/`, `runs/`), `.arc/validation_packages.yml`, `.arc/arc_summary.yml`, and linked protocol Markdown (`0/17` auto-include a repository `LICENSE`, leaving `R1.1` for author selection).
- **Layer 3 (Symmetric 5-level RDA FAIR Maturity: `0.00 / 0.25 / 0.50 / 0.75 / 1.00`):**

| Subset | Raw Input (Intrinsic / Live-15) | Det. ARC (Intrinsic / Local-15 / Live-15) | LLM ARC (Intrinsic / Local-15 / Live-15) |
|---|---:|---:|---:|
| **Curated 5 ELNs (`v8†`)** | 36.1% / 50.0% | 47.2% / 35.0% / 61.7% | **82.8%** / 54.7% / **83.0%** |
| **Stress `#70` Glucose/CCCP** | 36.1% / 50.0% | 47.2% / 35.0% / 61.7% | **83.3%** / 55.0% / **83.3%** |
| **protocols.io (`70` protocols)** | 11.1% / 10.0% | 47.2% / 35.0% / 61.7% | **77.8%** / 51.7% / **80.0%** |
| **4 Multi-ELN Formats** | 40.3% / 35.4% | 50.7% / 37.1% / 63.7% | — *(Det. only)* |
| **13 Paired LLM / 17 Built ARCs** | 26.8% intr. / 30.1% full *(17 built)* | 48.0% intr. / 35.5% loc. / 62.2% live *(17 built)* | **80.1% intr.** / 53.1% loc. / **81.4% live** *(13 paired)* |
| **Full 20-ARC Corpus** | — | — | **71.7% intr.** / 47.1% loc. / **76.3% live** |

---

## Benchmark Figure

![Benchmark Figure B3: Symmetric 5-level RDA FAIR maturity across pillars and hosting layers](../s11-v8-evaluation/figures/Fig3_fair_maturity_audit.png)
*Benchmark Figure B3: Symmetric 5-level RDA FAIR Data Maturity across pillars (`17` built raw/deterministic ARCs, `13` paired LLM ARCs, and full `20`-ARC corpus mean) and hosting layers ([PDF](../s11-v8-evaluation/figures/Fig3_fair_maturity_audit.pdf) · [SVG](../s11-v8-evaluation/figures/Fig3_fair_maturity_audit.svg) · [full captions](../s11-v8-evaluation/figures/FIGURE_CAPTIONS_BIOINFORMATICS.md)).*

For extraction accuracy benchmarks (`v8†`, `oMLX†`, and `#70` stress test), see [`../s11-v8-evaluation/README.md`](../s11-v8-evaluation/README.md).
