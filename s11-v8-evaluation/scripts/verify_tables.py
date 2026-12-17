#!/usr/bin/env python3
"""Verify CSV result tables offline against sanitized outputs and curator workbooks.

Requires Python 3.12+ (for the imported s11-manual-annotation/scripts/28_score_extraction.py).

Usage:
  python3.13 scripts/verify_tables.py
"""
import csv
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
if sys.version_info < (3, 12):
    raise SystemExit(
        f"Error: Python 3.12+ is required (found {sys.version_info.major}.{sys.version_info.minor}); "
        "the imported s11-manual-annotation/scripts/28_score_extraction.py uses PEP 701 f-strings."
    )

SCRIPT_DIR = Path(__file__).resolve().parent
EVAL_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
import score_v8_benchmark as sc

FLOAT_FIELDS = {
    "cell_p", "cell_r", "cell_f1", "col_f1", "rec_p", "rec_r", "rec_f1",
    "duration_sec", "uncached_cost_usd", "cli_cached_cost_usd",
    "phage_f1", "biolector034_f1", "sdy1_f1", "pux782_f1", "ux511_f1", "glucose_f1",
    "mean_cell_p", "mean_cell_r", "mean_cell_f1", "mean_col_f1", "mean_rec_f1",
    "mean_duration_sec", "mean_prompt_tokens", "mean_completion_tokens",
    "mean_uncached_cost_usd", "mean_normalized_cost_usd",
}


def require(cond: bool, msg: str):
    if not cond:
        raise SystemExit(f"FAIL: {msg}")


def load_csv(path: Path):
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def compare_rows(name: str, computed: list, csv_rows: list, key_fields: tuple):
    require(len(computed) == len(csv_rows), f"{name}: row count mismatch {len(computed)} != {len(csv_rows)}")
    by_key_calc = {tuple(str(r[k]) for k in key_fields): r for r in computed}
    by_key_disk = {tuple(str(r[k]) for k in key_fields): r for r in csv_rows}
    require(by_key_calc.keys() == by_key_disk.keys(), f"{name}: key set mismatch")

    for key, r_calc in by_key_calc.items():
        r_disk = by_key_disk[key]
        for col, disk_val in r_disk.items():
            calc_val = r_calc.get(col)
            if col in FLOAT_FIELDS:
                if (disk_val == "" or disk_val is None) and (calc_val == "" or calc_val is None):
                    continue
                dv = float(disk_val)
                cv = float(calc_val)
                require(math.isclose(dv, cv, rel_tol=0.0, abs_tol=1e-4), f"{name} {key}.{col}: disk={dv} != computed={cv}")
            else:
                cs = "" if calc_val is None else str(calc_val)
                ds = "" if disk_val is None else str(disk_val)
                require(cs == ds, f"{name} {key}.{col}: disk={ds!r} != computed={cs!r}")


def main():
    calc_primary, calc_stress70, calc_summary = sc.compute_all_tables()
    compare_rows("runs_5primary_v8.csv", calc_primary, load_csv(EVAL_DIR / "results/runs_5primary_v8.csv"), ("model_mode", "case_id"))
    compare_rows("runs_stress70.csv", calc_stress70, load_csv(EVAL_DIR / "results/runs_stress70.csv"), ("model_mode", "case_id"))
    compare_rows("summary_table1b.csv", calc_summary, load_csv(EVAL_DIR / "results/summary_table1b.csv"), ("model_mode",))

    # Explicit checks against published Table 1B headline values
    by_mm = {r["model_mode"]: r for r in calc_summary}
    require(abs(by_mm["claude-opus-5-5__fast_v8"]["mean_cell_f1"] - 0.9403) < 1e-4, "Claude Opus mean F1 mismatch")
    require(abs(by_mm["gemini-4-neon__fast_v8"]["mean_cell_f1"] - 0.9274) < 1e-4, "Gemini mean F1 mismatch")
    require(abs(by_mm["minimax-m4__fast_v8"]["mean_cell_f1"] - 0.8921) < 1e-4, "MiniMax-M4 mean F1 mismatch")
    require(abs(by_mm["minimax-m3.1-flash__automatic_v8"]["mean_cell_f1"] - 0.8800) < 1e-4, "MiniMax-M3.1 Automatic mean F1 mismatch")
    require(abs(by_mm["minimax-m3.1-flash__fast_v8"]["mean_cell_f1"] - 0.7685) < 1e-4, "MiniMax-M3.1 Fast mean F1 mismatch")
    require(abs(by_mm["inkling-2-mini-4bit__omlx_automatic"]["mean_cell_f1"] - 0.8056) < 1e-4, "Inkling mean F1 mismatch")
    require(all(r["total_ont_leaks"] == 0 for r in by_mm.values()), "Unexpected non-zero ontology leaks")

    print(
        f"PASS: verified {len(calc_primary)} primary rows, {len(calc_stress70)} stress70 rows, "
        f"and {len(calc_summary)} summary rows offline against results/outputs/."
    )


if __name__ == "__main__":
    main()
