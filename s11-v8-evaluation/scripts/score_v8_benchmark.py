#!/usr/bin/env python3
"""Unified offline scorer for elab2ARC Prompt v8 / Automatic / Fast / Thorough / oMLX benchmarks.

Computes per-run and aggregate:
  - Strict unique normalized (value, unit) Cell P / R / F1 (UO <-> SI canonicalized)
  - Column Header Jaccard F1 (threshold >= 0.40)
  - Record-level Hungarian F1 via ../../s11-manual-annotation/scripts/28_score_extraction.py
  - Factor column count & assayMetadata population check
  - Ontology quality audit (total accessions, date leaks, category leaks, bare-number leaks)
  - Token usage & official uncached API list cost accounting

Usage:
  python3 scripts/score_v8_benchmark.py
"""
import csv
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
if sys.version_info < (3, 12):
    raise SystemExit(
        f"Error: Python 3.12+ is required (found {sys.version_info.major}.{sys.version_info.minor}); "
        "the imported s11-manual-annotation/scripts/28_score_extraction.py uses PEP 701 f-strings."
    )

import openpyxl

SCRIPT_DIR = Path(__file__).resolve().parent
EVAL_DIR = SCRIPT_DIR.parent
REPO_ROOT = EVAL_DIR.parent
LEGACY_GOLD_DIR = REPO_ROOT / "s11-manual-annotation" / "datasets" / "manual_annotations"
S28_PATH = REPO_ROOT / "s11-manual-annotation" / "scripts" / "28_score_extraction.py"
OUTPUTS_DIR = EVAL_DIR / "results" / "outputs"
RUN_META_PATH = EVAL_DIR / "results" / "run_metadata.json"
PRICING_PATH = EVAL_DIR / "results" / "sampling_and_pricing.json"

spec_s28 = importlib.util.spec_from_file_location("s28_score", S28_PATH)
s28 = importlib.util.module_from_spec(spec_s28)
spec_s28.loader.exec_module(s28)

PRIMARY_CASES = [
    ("phage", "#85318 Phage Seq.", LEGACY_GOLD_DIR / "phage_manual_annotation_B_curator.xlsx", 85),
    ("biolector034", "#73918 BioLector-034", LEGACY_GOLD_DIR / "biolector034_manual_annotation_B_curator.xlsx", 55),
    ("sdy1", "#51585 SDY1 Pheno.", LEGACY_GOLD_DIR / "sdy1_manual_annotation_B_curator.xlsx", 15),
    ("pux782", "#71968 pUX782-787", LEGACY_GOLD_DIR / "pux782_manual_annotation_B_curator.xlsx", 41),
    ("ux511", "#72729 UX511-523", LEGACY_GOLD_DIR / "ux511_manual_annotation_B_curator.xlsx", 43),
]
STRESS70_CASE = (
    "glucose",
    "#70 Glucose/CCCP",
    EVAL_DIR / "datasets" / "manual_annotations" / "glucose_manual_annotation_B_curator.xlsx",
    186,
)

PRIMARY_MODEL_SPECS = [
    ("claude-opus-5-5__fast_v8", "Claude-Opus-5-5", "Fast (v8†)", "5-primary (eab1193)"),
    ("gemini-4-neon__fast_v8", "Gemini-4-Neon", "Fast (v8†)", "5-primary (eab1193)"),
    ("minimax-m4__fast_v8", "MiniMax-M4", "Fast (v8†)", "5-primary (eab1193)"),
    ("minimax-m3.1-flash__automatic_v8", "MiniMax-M3.1-Flash", "Automatic (v8†)", "5-primary + #70 (7685766)"),
    ("minimax-m3.1-flash__fast_v8", "MiniMax-M3.1-Flash", "Fast (v8†)", "5-primary + #70 (eab1193)"),
    ("minimax-m3.1-flash__agent_dec10", "MiniMax-M3.1-Flash", "Agent (pre-v8 Dec 10)", "5-primary + #70 (pre-v8)"),
    ("inkling-2-mini-4bit__omlx_automatic", "Inkling-2-Mini-4bit", "Automatic (oMLX†)", "5-primary + #70 (2026-12-08)"),
]

STRESS70_MODEL_SPECS = [
    ("claude-opus-5-5__thorough_stress70", "Claude-Opus-5-5", "Thorough (4t, eab1193)"),
    ("gemini-4-neon__thorough_stress70", "Gemini-4-Neon", "Thorough (4t, eab1193)"),
    ("minimax-m3.1-flash__automatic_v8", "MiniMax-M3.1-Flash", "Automatic (2t, 7685766)"),
    ("minimax-m3.1-flash__fast_v8", "MiniMax-M3.1-Flash", "Fast (1t, eab1193)"),
    ("minimax-m3.1-flash__thorough_stress70", "MiniMax-M3.1-Flash", "Thorough (8t, eab1193)"),
    ("minimax-m3.1-flash__agent_dec10", "MiniMax-M3.1-Flash", "Agent (7t, pre-v8 Dec 10)"),
    ("inkling-2-mini-4bit__omlx_automatic", "Inkling-2-Mini-4bit", "Automatic (3t, oMLX†)"),
]

UNIT_CANON = {
    "degree celsius": "c", "degrees celsius": "c", "°c": "c", "℃": "c", "c": "c", "celsius": "c",
    "microliter": "ul", "microlitre": "ul", "µl": "ul", "μl": "ul", "ul": "ul",
    "milliliter": "ml", "millilitre": "ml", "ml": "ml",
    "liter": "l", "litre": "l", "l": "l",
    "nanogram per microliter": "ng/ul", "ng/µl": "ng/ul", "ng/μl": "ng/ul", "ng/ul": "ng/ul",
    "microgram per milliliter": "ug/ml", "µg/ml": "ug/ml", "μg/ml": "ug/ml", "ug/ml": "ug/ml",
    "milligram per milliliter": "mg/ml", "mg/ml": "mg/ml",
    "gram per liter": "g/l", "gram per litre": "g/l", "g/l": "g/l",
    "millimolar": "mm", "mm": "mm",
    "micromolar": "um", "µm": "um", "μm": "um", "um": "um",
    "nanomolar": "nm", "nm": "nm",
    "molar": "m", "m": "m",
    "minute": "min", "minutes": "min", "min": "min", "mins": "min",
    "hour": "h", "hours": "h", "hr": "h", "hrs": "h", "h": "h",
    "second": "s", "seconds": "s", "sec": "s", "secs": "s", "s": "s",
    "day": "d", "days": "d", "d": "d",
    "milligram": "mg", "mg": "mg",
    "microgram": "ug", "µg": "ug", "μg": "ug", "ug": "ug",
    "nanogram": "ng", "ng": "ng",
    "gram": "g", "g": "g",
    "kilobase": "kb", "kb": "kb", "kbp": "kb",
    "gigabase": "gb", "gb": "gb", "gbp": "gb",
    "megabase": "mb", "mb": "mb", "mbp": "mb",
    "base pair": "bp", "base pairs": "bp", "bp": "bp",
    "percent": "%", "percentage": "%", "%": "%",
    "rpm": "rpm", "revolution per minute": "rpm", "revolutions per minute": "rpm",
    "rcf": "xg", "× g": "xg", "x g": "xg", "xg": "xg", "g-force": "xg",
    "x (fold concentration)": "x", "x": "x", "fold": "x",
    "million reads": "m reads", "m reads": "m reads",
    "volt": "v", "v": "v", "millivolt": "mv", "mv": "mv",
    "nanometer": "nm_len", "nanometre": "nm_len",
    "watt": "w", "w": "w",
}

BLOCKED_CATEGORY_ACCESSIONS = {
    "NCIT:C81286", "NCIT:C25164", "NCIT:C25341",
    "http://purl.obolibrary.org/obo/NCIT_C81286",
    "http://purl.obolibrary.org/obo/NCIT_C25164",
    "http://purl.obolibrary.org/obo/NCIT_C25341",
}
DATE_RE = re.compile(r"^(?:\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[-/.]\d{1,2}[-/.](?:19|20)?\d{2})$")
NUM_RE = re.compile(r"^[+-]?\d+(?:[.,]\d+)?$")


def canon_unit(u) -> str:
    s = str(u or "").strip().lower().replace("μ", "µ")
    s = re.sub(r"\s+", " ", s)
    return UNIT_CANON.get(s, s)


def canon_num(v):
    s = str(v or "").strip()
    if not s:
        return None
    s_clean = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    if re.fullmatch(r"[+-]?\d+,\d+", s_clean):
        s_clean = s_clean.replace(",", ".")
    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", s_clean):
        try:
            f = float(s_clean)
            return str(int(f)) if f.is_integer() else f"{f:g}"
        except Exception:
            return None
    return None


def extract_strict_cells(xlsx_path: Path):
    """Extract unique normalized (number, unit) tuples across all non-metadata process sheets."""
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    cells = set()
    headers = set()
    factor_cols = 0
    tables_count = 0
    total_rows = 0
    for name in wb.sheetnames:
        nl = name.lower()
        if nl.startswith("isa_") or nl == "isa_assay":
            continue
        tables_count += 1
        ws = wb[name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        total_rows += max(0, len(rows) - 1)
        hdr = [str(c or "").strip() for c in rows[0]]
        for ci, h in enumerate(hdr):
            m = re.match(r"^(Parameter|Factor|Characteristic)\s*\[(.+?)\]$", h)
            if not m:
                continue
            if m.group(1) == "Factor":
                factor_cols += 1
            headers.add(m.group(2).strip())
            has_unit = ci + 1 < len(hdr) and hdr[ci + 1] == "Unit"
            for r in rows[1:]:
                val = r[ci] if ci < len(r) else None
                uval = r[ci + 1] if (has_unit and ci + 1 < len(r)) else ""
                if val is None or str(val).strip() == "":
                    continue
                n = canon_num(str(val).strip())
                u = canon_unit(uval)
                if n is not None:
                    cells.add((n, u))
    return cells, headers, factor_cols, tables_count, total_rows


def col_f1(pred_hdrs, gold_hdrs) -> float:
    def toks(h):
        return set(re.findall(r"[a-z0-9]+", h.lower()))

    pairs = []
    for p in pred_hdrs:
        tp = toks(p)
        for g in gold_hdrs:
            tg = toks(g)
            if not tp or not tg:
                continue
            j = len(tp & tg) / len(tp | tg)
            if j >= 0.4:
                pairs.append((j, p, g))
    pairs.sort(reverse=True)
    used_p, used_g = set(), set()
    tp_cnt = 0
    for _, p, g in pairs:
        if p not in used_p and g not in used_g:
            used_p.add(p)
            used_g.add(g)
            tp_cnt += 1
    pr = tp_cnt / len(pred_hdrs) if pred_hdrs else 0.0
    rc = tp_cnt / len(gold_hdrs) if gold_hdrs else 0.0
    return (2 * pr * rc / (pr + rc)) if (pr + rc) else 0.0


def audit_xlsx_ontologies(xlsx_path: Path):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    total_acc = 0
    date_leaks = 0
    cat_leaks = 0
    bare_num_leaks = 0
    for name in wb.sheetnames:
        if name.lower().startswith("isa_"):
            continue
        rows = list(wb[name].iter_rows(values_only=True))
        if not rows:
            continue
        hdr = [str(c or "").strip() for c in rows[0]]
        for ci, h in enumerate(hdr):
            if not h.startswith("Term Accession Number"):
                continue
            is_unit_acc = ci >= 2 and hdr[ci - 2] == "Unit"
            val_ci = ci - 2
            if val_ci < 0:
                continue
            for r in rows[1:]:
                acc = str(r[ci] or "").strip()
                if not acc:
                    continue
                total_acc += 1
                if is_unit_acc:
                    continue
                val = str(r[val_ci] or "").strip()
                if DATE_RE.match(val):
                    date_leaks += 1
                if NUM_RE.match(val):
                    bare_num_leaks += 1
                if acc in BLOCKED_CATEGORY_ACCESSIONS:
                    cat_leaks += 1
    return {
        "total_acc": total_acc,
        "date_leaks": date_leaks,
        "cat_leaks": cat_leaks,
        "bare_num_leaks": bare_num_leaks,
    }


def score_single_run(model_mode: str, model_label: str, mode_label: str, case_spec, run_meta: dict, pricing: dict):
    case_id, case_label, gold_path, expected_gold = case_spec
    rdir = OUTPUTS_DIR / model_mode / case_id
    xpath = rdir / "isa.assay.xlsx"
    jpath = rdir / "llm.json"
    if not xpath.exists() or not jpath.exists():
        raise FileNotFoundError(f"Missing sanitized output pair for {model_mode}/{case_id}")

    g_cells, g_hdrs, _, _, _ = extract_strict_cells(gold_path)
    assert len(g_cells) == expected_gold, f"Gold cell mismatch for {case_id}: {len(g_cells)} != {expected_gold}"

    p_cells, p_hdrs, factor_cols, tables_cnt, rows_cnt = extract_strict_cells(xpath)
    tp = len(g_cells & p_cells)
    cell_p = tp / len(p_cells) if p_cells else 0.0
    cell_r = tp / len(g_cells) if g_cells else 0.0
    cell_f1 = (2 * cell_p * cell_r / (cell_p + cell_r)) if (cell_p + cell_r) else 0.0
    col_val = col_f1(p_hdrs, g_hdrs)

    g_facts = s28.facts(gold_path)
    g_recs = s28.records(gold_path)
    s28_res = s28.full_score(xpath, gold_path, g_facts, g_recs)
    rec_all = s28_res["record"]["all"]

    ont_audit = audit_xlsx_ontologies(xpath)
    ont_leaks = ont_audit["date_leaks"] + ont_audit["cat_leaks"] + ont_audit["bare_num_leaks"]

    llm_obj = json.loads(jpath.read_text(encoding="utf-8"))
    am = (llm_obj.get("llmData") or {}).get("assayMetadata") or {}
    has_am = bool(
        isinstance(am, dict)
        and (
            ((am.get("measurementType") or {}).get("name") if isinstance(am.get("measurementType"), dict) else am.get("measurementType"))
            or ((am.get("technologyType") or {}).get("name") if isinstance(am.get("technologyType"), dict) else am.get("technologyType"))
        )
    )

    rm = (run_meta.get(model_mode) or {}).get(case_id) or {}
    in_tok = int(rm.get("promptTokens") or 0)
    out_tok = int(rm.get("completionTokens") or 0)
    rates = pricing["official_uncached_pricing_usd_per_1m_tokens"][model_label]
    uncached_cost = (in_tok * rates["input"] + out_tok * rates["output"]) / 1_000_000.0

    # For CLI fast_v8 runs (Claude/Gemini), normalized_cost replaces CLI harness input tokens with bare HTTP prompt tokens (~6,879 avg across the 5 primary entries)
    http_equiv_in = None
    if model_mode in ("claude-opus-5-5__fast_v8", "gemini-4-neon__fast_v8"):
        http_equiv_in = (run_meta.get("minimax-m4__fast_v8") or {}).get(case_id, {}).get("promptTokens", in_tok)
    norm_in = int(http_equiv_in) if http_equiv_in is not None else in_tok
    normalized_cost = (norm_in * rates["input"] + out_tok * rates["output"]) / 1_000_000.0

    return {
        "model_mode": model_mode,
        "model": model_label,
        "mode": mode_label,
        "case_id": case_id,
        "case_label": case_label,
        "cell_p": round(cell_p, 4),
        "cell_r": round(cell_r, 4),
        "cell_f1": round(cell_f1, 4),
        "tp": tp,
        "pred_cells": len(p_cells),
        "gold_cells": len(g_cells),
        "col_f1": round(col_val, 4),
        "rec_p": round(rec_all["precision"], 4),
        "rec_r": round(rec_all["recall"], 4),
        "rec_f1": round(rec_all["f1"], 4),
        "tables": tables_cnt,
        "rows": rows_cnt,
        "factor_cols": factor_cols,
        "has_assay_metadata": has_am,
        "ont_total_acc": ont_audit["total_acc"],
        "ont_leaks": ont_leaks,
        "duration_sec": rm.get("durationSec", 0.0),
        "turns": rm.get("turns", 1),
        "tool_calls": rm.get("toolCalls", 0) if rm.get("toolCalls") is not None else 0,
        "validation_ok": rm.get("validationOk"),
        "prompt_tokens": in_tok,
        "completion_tokens": out_tok,
        "uncached_cost_usd": round(uncached_cost, 5),
        "normalized_cost_usd": round(normalized_cost, 5),
        "cli_cached_cost_usd": rm.get("cliCachedCostUsd"),
        "commit": rm.get("commit", ""),
    }


def compute_all_tables():
    run_meta = json.loads(RUN_META_PATH.read_text(encoding="utf-8"))
    pricing = json.loads(PRICING_PATH.read_text(encoding="utf-8"))

    primary_rows = []
    summary_rows = []
    for model_mode, model_label, mode_label, scope_label in PRIMARY_MODEL_SPECS:
        case_rows = []
        for cs in PRIMARY_CASES:
            r = score_single_run(model_mode, model_label, mode_label, cs, run_meta, pricing)
            primary_rows.append(r)
            case_rows.append(r)

        by_cid = {r["case_id"]: r for r in case_rows}
        # Also include glucose_f1 if evaluated in this configuration
        g70_path = OUTPUTS_DIR / model_mode / "glucose" / "isa.assay.xlsx"
        glucose_f1 = ""
        if g70_path.exists():
            g70_res = score_single_run(model_mode, model_label, mode_label, STRESS70_CASE, run_meta, pricing)
            glucose_f1 = f"{g70_res['cell_f1']:.4f}"

        summary_rows.append({
            "model_mode": model_mode,
            "model": model_label,
            "mode": mode_label,
            "scope": scope_label,
            "n_ok": len(case_rows),
            "n_total": len(PRIMARY_CASES),
            "phage_f1": f"{by_cid['phage']['cell_f1']:.4f}",
            "biolector034_f1": f"{by_cid['biolector034']['cell_f1']:.4f}",
            "sdy1_f1": f"{by_cid['sdy1']['cell_f1']:.4f}",
            "pux782_f1": f"{by_cid['pux782']['cell_f1']:.4f}",
            "ux511_f1": f"{by_cid['ux511']['cell_f1']:.4f}",
            "glucose_f1": glucose_f1,
            "mean_cell_p": round(sum(r["cell_p"] for r in case_rows) / 5.0, 4),
            "mean_cell_r": round(sum(r["cell_r"] for r in case_rows) / 5.0, 4),
            "mean_cell_f1": round(sum(r["cell_f1"] for r in case_rows) / 5.0, 4),
            "mean_col_f1": round(sum(r["col_f1"] for r in case_rows) / 5.0, 4),
            "mean_rec_f1": round(sum(r["rec_f1"] for r in case_rows) / 5.0, 4),
            "total_factor_cols": sum(r["factor_cols"] for r in case_rows),
            "assay_metadata_count": sum(1 for r in case_rows if r["has_assay_metadata"]),
            "total_ont_acc": sum(r["ont_total_acc"] for r in case_rows),
            "total_ont_leaks": sum(r["ont_leaks"] for r in case_rows),
            "mean_duration_sec": round(sum(r["duration_sec"] for r in case_rows) / 5.0, 2),
            "mean_prompt_tokens": round(sum(r["prompt_tokens"] for r in case_rows) / 5.0, 1),
            "mean_completion_tokens": round(sum(r["completion_tokens"] for r in case_rows) / 5.0, 1),
            "mean_uncached_cost_usd": round(sum(r["uncached_cost_usd"] for r in case_rows) / 5.0, 5),
            "mean_normalized_cost_usd": round(sum(r["normalized_cost_usd"] for r in case_rows) / 5.0, 5),
            "commit": case_rows[0]["commit"],
        })

    stress70_rows = []
    for model_mode, model_label, mode_label in STRESS70_MODEL_SPECS:
        stress70_rows.append(score_single_run(model_mode, model_label, mode_label, STRESS70_CASE, run_meta, pricing))

    return primary_rows, stress70_rows, summary_rows


def write_csv(path: Path, rows: list, fieldnames: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in fieldnames})


def main():
    primary_rows, stress70_rows, summary_rows = compute_all_tables()

    primary_fields = [
        "model_mode", "model", "mode", "case_id", "case_label",
        "cell_p", "cell_r", "cell_f1", "tp", "pred_cells", "gold_cells",
        "col_f1", "rec_p", "rec_r", "rec_f1", "tables", "rows", "factor_cols",
        "has_assay_metadata", "ont_total_acc", "ont_leaks", "duration_sec",
        "turns", "validation_ok", "prompt_tokens", "completion_tokens", "uncached_cost_usd", "commit",
    ]
    stress70_fields = [
        "model_mode", "model", "mode", "case_id", "case_label",
        "cell_p", "cell_r", "cell_f1", "tp", "pred_cells", "gold_cells",
        "col_f1", "rec_p", "rec_r", "rec_f1", "tables", "rows", "factor_cols",
        "has_assay_metadata", "ont_total_acc", "ont_leaks", "duration_sec",
        "turns", "tool_calls", "validation_ok", "prompt_tokens", "completion_tokens",
        "uncached_cost_usd", "cli_cached_cost_usd", "commit",
    ]
    summary_fields = [
        "model_mode", "model", "mode", "scope", "n_ok", "n_total",
        "phage_f1", "biolector034_f1", "sdy1_f1", "pux782_f1", "ux511_f1", "glucose_f1",
        "mean_cell_p", "mean_cell_r", "mean_cell_f1", "mean_col_f1", "mean_rec_f1",
        "total_factor_cols", "assay_metadata_count", "total_ont_acc", "total_ont_leaks",
        "mean_duration_sec", "mean_prompt_tokens", "mean_completion_tokens",
        "mean_uncached_cost_usd", "mean_normalized_cost_usd", "commit",
    ]

    write_csv(EVAL_DIR / "results/runs_5primary_v8.csv", primary_rows, primary_fields)
    write_csv(EVAL_DIR / "results/runs_stress70.csv", stress70_rows, stress70_fields)
    write_csv(EVAL_DIR / "results/summary_table1b.csv", summary_rows, summary_fields)

    print("=== 5-Primary Summary (Table 1B / S11 v8) ===")
    for s in summary_rows:
        print(
            f"  {s['model']:<20} {s['mode']:<24} | "
            f"P={s['mean_cell_p']:.3f} R={s['mean_cell_r']:.3f} F1={s['mean_cell_f1']:.3f} | "
            f"Col={s['mean_col_f1']:.3f} Rec={s['mean_rec_f1']:.3f} | "
            f"Leaks={s['total_ont_leaks']}/{s['total_ont_acc']} | {s['mean_duration_sec']:.1f}s | "
            f"${s['mean_normalized_cost_usd']:.4f} (raw ${s['mean_uncached_cost_usd']:.4f})"
        )
    print("\n=== #70 Stress Test (186 Gold Strict Cells) ===")
    for r in stress70_rows:
        print(
            f"  {r['model']:<20} {r['mode']:<26} | "
            f"P={r['cell_p']:.3f} R={r['cell_r']:.3f} F1={r['cell_f1']:.3f} ({r['tp']}/{r['pred_cells']}) | "
            f"Col={r['col_f1']:.3f} Rec={r['rec_f1']:.3f} | Leaks={r['ont_leaks']}/{r['ont_total_acc']} | "
            f"{r['duration_sec']:.1f}s | ${r['uncached_cost_usd']:.4f}"
        )


if __name__ == "__main__":
    main()
