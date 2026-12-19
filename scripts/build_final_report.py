"""Programmatic builder for 06_Final_Report/NovaFin_MLF_Capstone_Final_Report.docx.

Strictly loads verified latest-run outputs from configs/project_config.json,
05_Results_and_Visualisations/tables/, and 03_Datasets/nova_liquidity.csv plus
all 20 user-generated pastel diagrams from Diagram/, 18 publication 300-DPI
Matplotlib charts from figures_publication/, and 14 Colab diagnostic PNGs from figures/.
"""

from __future__ import annotations

import collections
import csv
import json
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from report_chapters_1_to_4 import build_chapters_1_to_4, build_cover_and_front_matter
from report_chapters_5_to_10 import build_chapters_5_to_10
from report_chapters_11_to_15_and_app import build_chapters_11_to_15_and_appendices
from report_styles import ReportBuilder

PROJECT_ROOT = SCRIPTS_DIR.parent
TABLES_DIR = PROJECT_ROOT / "05_Results_and_Visualisations" / "tables"
PUB_DIR = PROJECT_ROOT / "05_Results_and_Visualisations" / "figures_publication"
NB_FIG_DIR = PROJECT_ROOT / "05_Results_and_Visualisations" / "figures"
DIAG_DIR = PROJECT_ROOT / "Diagram"
DATA_DIR = PROJECT_ROOT / "03_Datasets"
CFG_PATH = PROJECT_ROOT / "configs" / "project_config.json"
OUT_DOCX = PROJECT_ROOT / "06_Final_Report" / "NovaFin_MLF_Capstone_Final_Report.docx"

DIAGRAMS: Dict[str, Path] = {
    "D01": DIAG_DIR / "NovaFin Enterprise Decision Architecture.png",
    "D02": DIAG_DIR / "NovaFin Reproducible Architecture DAG.png",
    "D03": DIAG_DIR / "Enterprise Data Quality and Leakage Firewalls.png",
    "D04": DIAG_DIR / "Module 1 Corporate Finance Flowchart.png",
    "D05": DIAG_DIR / "Module 2 Calibrated Credit Scoring and Bank ROE Flowchart.png",
    "D06": DIAG_DIR / "Module 3 Fraud Detection workflow.png",
    "D07": DIAG_DIR / "Module 4 Customer Analytics Pipeline.png",
    "D08": DIAG_DIR / "Module 5 Equity Forecasting Integrity Flowchart.png",
    "D09": DIAG_DIR / "Module 6 Portfolio Optimization Flowchart.png",
    "D10": DIAG_DIR / "Module 7 HFT Pipeline Flowchart.png",
    "D11": DIAG_DIR / "Module 8 Black-Scholes and Hedging Flowchart.png",
    "D12": DIAG_DIR / "Module 9 Board Optimizer Flowchart.png",
    "D13": DIAG_DIR / "a_clean_infographic_scorecard_on_a_white_backgro.png",
    "D14": DIAG_DIR / "NovaFin Capital Flow Dashboard.png",
    "D15": DIAG_DIR / "Enterprise Stress Resilience Infographic.png",
    "D16": DIAG_DIR / "NovaFin Model Governance Matrix.png",
    "D17": DIAG_DIR / "NovaFin Enterprise Roadmap Infographic.png",
    "D18": DIAG_DIR / "NovaFin Capstone Sprint Timeline.png",
    "D19": DIAG_DIR / "Validation Taxonomy and Quality-Gate Matrix.png",
    "D20": DIAG_DIR / "NovaFin Board Presentation Traceability Storyboard.png",
}


def verify_visual_assets() -> None:
    missing: List[str] = []
    for k, p in DIAGRAMS.items():
        if not p.exists():
            missing.append(f"{k}: {p}")
    for i in range(1, 19):
        hits = list(PUB_DIR.glob(f"pub_{i:02d}_*.png"))
        if not hits:
            missing.append(f"pub_{i:02d}_*.png in {PUB_DIR}")
    required_nb = [
        "m1_eda_overview.png",
        "m1_roc_pr_calibration.png",
        "m1_shap_summary.png",
        "m2_roc_pr_calibration.png",
        "m2_shap_summary.png",
        "m3_cost_threshold_and_cm.png",
        "m3_shap_summary.png",
        "m4_clv_shap_summary.png",
        "m5_shap_summary.png",
        "m6_portfolio_backtest_overview.png",
        "m7_confusion_matrix.png",
        "m7_feature_importance.png",
        "m8_greeks_and_hedging.png",
        "m9_board_executive_dashboard.png",
    ]
    for fn in required_nb:
        if not (NB_FIG_DIR / fn).exists():
            missing.append(str(NB_FIG_DIR / fn))
    if missing:
        raise FileNotFoundError("Missing required visual assets:\n  " + "\n  ".join(missing))


def load_json(name: str) -> Dict[str, Any]:
    with open(TABLES_DIR / name, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_csv(name: str) -> List[Dict[str, str]]:
    with open(TABLES_DIR / name, "r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def count_dataset_rows() -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for fn in sorted(p.name for p in DATA_DIR.iterdir()):
        fp = DATA_DIR / fn
        if fn.endswith(".csv"):
            with open(fp, "r", encoding="utf-8") as fh:
                counts[fn] = sum(1 for _ in fh) - 1
        elif fn.endswith(".zip"):
            with zipfile.ZipFile(fp, "r") as zf:
                csv_m = [m for m in zf.namelist() if m.lower().endswith(".csv")][0]
                with zf.open(csv_m) as fh:
                    counts[fn] = sum(1 for _ in fh) - 1
    return counts


def compute_alm_stats() -> Dict[str, Any]:
    with open(DATA_DIR / "nova_liquidity.csv", "r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    buf = np.array([float(r["Liquidity_Buffer"]) for r in rows])
    gap = np.array([float(r["Liquidity_Gap"]) for r in rows])
    inf = np.array([float(r["Expected_Inflows"]) for r in rows])
    out = np.array([float(r["Expected_Outflows"]) for r in rows])
    cash = np.array([float(r["Cash"]) for r in rows])
    sec = np.array([float(r["Securities_Holdings"]) for r in rows])
    stress = np.array([float(r["Market_Stress"]) for r in rows])
    roll30 = np.convolve(gap, np.ones(30), mode="valid")
    return {
        "rows": len(rows),
        "median_buffer_cr": float(np.median(buf)) / 100.0,
        "p95_gap_cr": float(np.percentile(gap, 95)) / 100.0,
        "p99_gap_cr": float(np.percentile(gap, 99)) / 100.0,
        "p99_30d_cr": float(np.percentile(roll30, 99)) / 100.0,
        "high_stress_days": int(np.sum(stress >= 2)),
        "gap_res": float(np.max(np.abs(gap - (out - inf)))),
        "buf_res": float(np.max(np.abs(buf - (cash + 0.8 * sec)))),
    }


def gather_context() -> Dict[str, Any]:
    with open(CFG_PATH, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)

    m1_init = load_csv("m1_initiative_decisions.csv")
    m2_loans = load_csv("m2_loan_decisions.csv")
    m3_queue = load_csv("m3_fraud_alert_queue.csv")

    ecl_base_by_band = collections.defaultdict(float)
    ecl_adj_by_band = collections.defaultdict(float)
    cnt_by_band = collections.Counter()
    ead_by_band = collections.defaultdict(float)
    for r in m2_loans:
        b = r["Risk_Category"]
        cnt_by_band[b] += 1
        ead_by_band[b] += float(r["EAD_INR"]) / 1e7
        ecl_base_by_band[b] += float(r["ECL_Base40_INR"]) / 1e7
        ecl_adj_by_band[b] += float(r["ECL_Collat_Adj_INR"]) / 1e7

    return {
        "cfg": cfg,
        "ds_counts": count_dataset_rows(),
        "alm": compute_alm_stats(),
        "m1": load_json("m1_summary.json"),
        "m2": load_json("m2_summary.json"),
        "m3": load_json("m3_summary.json"),
        "m4": load_json("m4_summary.json"),
        "m5": load_json("m5_summary.json"),
        "m6": load_json("m6_summary.json"),
        "m7": load_json("m7_summary.json"),
        "m8": load_json("m8_summary.json"),
        "m9": load_json("m9_executive_summary.json"),
        "m1_bu": load_csv("m1_business_unit_summary.csv"),
        "m1_raw_npv_pos": sum(1 for r in m1_init if float(r["NPV_3Yr_NoTV_Lakh"]) > 0),
        "m1_enpv_notv_pos": sum(1 for r in m1_init if float(r["ENPV_3Yr_NoTV_2State_Lakh"]) > 0),
        "m1_npv_base_pos": sum(1 for r in m1_init if float(r["NPV_Base_Lakh"]) > 0),
        "m1_enpv_base_pos": sum(1 for r in m1_init if float(r["Expected_NPV_TwoState_Base_Lakh"]) > 0),
        "m2_band_cnt": dict(cnt_by_band),
        "m2_band_ead": dict(ead_by_band),
        "m2_band_ecl_base": dict(ecl_base_by_band),
        "m2_band_ecl_adj": dict(ecl_adj_by_band),
        "m3_test_frauds": sum(int(r["Fraud_Flag"]) for r in m3_queue),
        "m3_test_alerts": sum(int(r["Alert_Flag"]) for r in m3_queue),
        "m6_metrics": load_csv("m6_portfolio_backtest_metrics.csv"),
        "m7_sig": load_csv("m7_hft_signal_summary.csv"),
        "m8_table": load_csv("m8_options_pricing_summary.csv"),
        "m9_alloc": load_csv("m9_final_board_allocation.csv"),
        "m9_stance": load_csv("m9_stance_comparison.csv"),
        "m9_stress": load_csv("m9_stress_test_results.csv"),
    }


def main() -> None:
    verify_visual_assets()
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    ctx = gather_context()
    rb = ReportBuilder()
    build_cover_and_front_matter(rb, ctx)
    build_chapters_1_to_4(rb, ctx, DIAGRAMS, PUB_DIR)
    build_chapters_5_to_10(rb, ctx, DIAGRAMS, PUB_DIR, NB_FIG_DIR)
    build_chapters_11_to_15_and_appendices(rb, ctx, DIAGRAMS, PUB_DIR, NB_FIG_DIR)
    rb.doc.save(str(OUT_DOCX))
    print(f"[OK] Built {OUT_DOCX} | Figures: {rb.fig_counter} | Tables: {rb.tbl_counter}")


if __name__ == "__main__":
    main()
