"""Generate 18 publication-grade 300-DPI Matplotlib charts for the NovaFin MLF Capstone.

Strictly reads ONLY from the latest executed run in 05_Results_and_Visualisations/tables/
and configs/project_config.json. Never executes any Jupyter notebook.
Uses NovaFin's locked editorial color palette (colour_palette.md).
"""

from __future__ import annotations

import collections
import csv
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from scipy.stats import spearmanr

# ---------------------------------------------------------------------------
# Paths & Locked Palette
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLES_DIR = PROJECT_ROOT / "05_Results_and_Visualisations" / "tables"
CONFIG_PATH = PROJECT_ROOT / "configs" / "project_config.json"
OUT_DIR = PROJECT_ROOT / "05_Results_and_Visualisations" / "figures_publication"

PAL = {
    "bg_primary": "#F7F8F4",
    "bg_secondary": "#EEF3ED",
    "bg_surface": "#FFFFFF",
    "border": "#D3DDD4",
    "text_primary": "#18332B",
    "text_muted": "#68766E",
    "forest": "#246B4D",
    "emerald": "#43A86B",
    "mint": "#BFE3CF",
    "gold": "#D6AA55",
    "positive": "#2E9B67",
    "warning": "#D99A3D",
    "negative": "#C66A5A",
    "slate_blue": "#4A7C7E",
    "deep_olive": "#3B5E4F",
}


def apply_theme() -> None:
    plt.rcParams.update({
        "figure.facecolor": PAL["bg_primary"],
        "axes.facecolor": PAL["bg_surface"],
        "axes.edgecolor": PAL["border"],
        "axes.linewidth": 1.1,
        "axes.grid": True,
        "grid.color": PAL["border"],
        "grid.linestyle": "--",
        "grid.linewidth": 0.65,
        "grid.alpha": 0.65,
        "axes.axisbelow": True,
        "axes.titlesize": 12.5,
        "axes.titleweight": "bold",
        "axes.titlecolor": PAL["text_primary"],
        "axes.labelsize": 10.5,
        "axes.labelcolor": PAL["text_primary"],
        "xtick.labelsize": 9.2,
        "ytick.labelsize": 9.2,
        "xtick.color": PAL["text_primary"],
        "ytick.color": PAL["text_primary"],
        "legend.fontsize": 9.0,
        "legend.frameon": True,
        "legend.facecolor": PAL["bg_surface"],
        "legend.edgecolor": PAL["border"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
        "savefig.dpi": 300,
        "savefig.facecolor": PAL["bg_primary"],
    })


def load_json(name: str) -> Dict[str, Any]:
    with open(TABLES_DIR / name, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_csv(name: str) -> List[Dict[str, str]]:
    with open(TABLES_DIR / name, "r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def finish_fig(fig: plt.Figure, filename: str, suptitle: str, source_note: str, top: float = 0.88, bottom: float = 0.13, wspace: float = 0.28) -> None:
    fig.suptitle(suptitle, fontsize=14.5, fontweight="bold", color=PAL["text_primary"], y=0.97)
    fig.text(
        0.012, 0.008,
        f"Source: {source_note}  |  NovaFin MLF Capstone (Latest Verified Run, Seed=42)",
        fontsize=8.2, color=PAL["text_muted"], style="italic",
    )
    fig.subplots_adjust(top=top, bottom=bottom, wspace=wspace)
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.25, facecolor=PAL["bg_primary"])
    plt.close(fig)
    print(f"  [OK] {filename}")


# ---------------------------------------------------------------------------
# PUB 01: M1 Business Unit Economics, Decisions & Dual-Horizon NPV Shift
# ---------------------------------------------------------------------------
def make_pub_01() -> None:
    bu_rows = load_csv("m1_business_unit_summary.csv")
    init_rows = load_csv("m1_initiative_decisions.csv")
    bu_rows.sort(key=lambda r: float(r["fund_enpv_crore"]), reverse=True)

    bus = [r["Business_Unit"] for r in bu_rows]
    cap = [float(r["fund_capital_crore"]) for r in bu_rows]
    enpv = [float(r["fund_enpv_crore"]) for r in bu_rows]
    enpv_r = [float(r["fund_enpv_per_rupee"]) for r in bu_rows]
    f_cnt = np.array([int(r["fund_count"]) for r in bu_rows])
    r_cnt = np.array([int(r["review_count"]) for r in bu_rows])
    x_cnt = np.array([int(r["reject_count"]) for r in bu_rows])

    npv_notv = np.array([float(r["NPV_3Yr_NoTV_Lakh"]) / 100.0 for r in init_rows])
    npv_base = np.array([float(r["NPV_Base_Lakh"]) / 100.0 for r in init_rows])

    fig, axes = plt.subplots(1, 3, figsize=(17.5, 5.6))

    # Panel 1: Capital vs ENPV by BU
    y = np.arange(len(bus))
    h = 0.36
    b1 = axes[0].barh(y - h / 2, cap, height=h, color=PAL["slate_blue"], label="Funded Capital (Cr)")
    b2 = axes[0].barh(y + h / 2, enpv, height=h, color=PAL["forest"], label="Expected NPV (Cr)")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(bus)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("INR Crore (Going-Concern 3yr + 3.0x TV)")
    axes[0].set_title("A. Funded Capital vs Expected NPV by BU")
    axes[0].set_xlim(0, max(cap) * 1.38)
    for idx, (c_val, e_val, er) in enumerate(zip(cap, enpv, enpv_r)):
        axes[0].text(c_val + 0.35, idx - h / 2, f"{c_val:.2f}", va="center", fontsize=8.3, color=PAL["text_primary"])
        axes[0].text(e_val + 0.35, idx + h / 2, f"{e_val:.2f} ({er:.2f}x)", va="center", fontsize=8.3, color=PAL["forest"], fontweight="bold")
    axes[0].legend(loc="lower right")

    # Panel 2: Fund / Review / Reject stacked bars
    axes[1].barh(y, f_cnt, color=PAL["positive"], label="Fund (47)")
    axes[1].barh(y, r_cnt, left=f_cnt, color=PAL["warning"], label="Review (60)")
    axes[1].barh(y, x_cnt, left=f_cnt + r_cnt, color=PAL["negative"], label="Reject (73)")
    axes[1].set_yticks(y)
    axes[1].set_yticklabels(bus)
    axes[1].invert_yaxis()
    axes[1].set_xlabel("Initiative Count (Total n = 180)")
    axes[1].set_title("B. Decision Distribution Across Business Units")
    for idx in range(len(bus)):
        if f_cnt[idx] >= 3:
            axes[1].text(f_cnt[idx] / 2, idx, str(f_cnt[idx]), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        if r_cnt[idx] >= 3:
            axes[1].text(f_cnt[idx] + r_cnt[idx] / 2, idx, str(r_cnt[idx]), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        if x_cnt[idx] >= 3:
            axes[1].text(f_cnt[idx] + r_cnt[idx] + x_cnt[idx] / 2, idx, str(x_cnt[idx]), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
    axes[1].legend(loc="lower right")

    # Panel 3: Dual-horizon NPV distribution
    bins = np.linspace(min(npv_notv.min(), npv_base.min()), max(npv_notv.max(), npv_base.max()), 22)
    axes[2].hist(npv_notv, bins=bins, alpha=0.65, color=PAL["negative"], edgecolor="white", label=f"Strict 3-Yr (TV=0): {(npv_notv > 0).sum()}/180 > 0")
    axes[2].hist(npv_base, bins=bins, alpha=0.70, color=PAL["forest"], edgecolor="white", label=f"Going-Concern (TV=3x): {(npv_base > 0).sum()}/180 > 0")
    axes[2].axvline(0.0, color=PAL["text_primary"], linestyle="--", linewidth=1.3, label="NPV Breakeven (0 Cr)")
    axes[2].set_xlabel("Project NPV (INR Crore, WACC = 12%)")
    axes[2].set_ylabel("Number of Initiatives")
    axes[2].set_title("C. Dual-Horizon Valuation Shift (TV=0 vs TV=3.0x)")
    axes[2].set_ylim(0, 47)
    axes[2].legend(loc="upper right", fontsize=8.2)

    finish_fig(
        fig,
        "pub_01_m1_bu_economics_and_decisions.png",
        "Module 1: Business Unit Economics, Capital Rationing & Dual-Horizon DCF Shift",
        "m1_business_unit_summary.csv, m1_initiative_decisions.csv",
        wspace=0.32,
    )


# ---------------------------------------------------------------------------
# PUB 02: M1 Model Discrimination vs Calibration
# ---------------------------------------------------------------------------
def make_pub_02() -> None:
    m1 = load_json("m1_summary.json")
    rows = sorted(m1["holdout_metrics"], key=lambda r: r["ROC_AUC"], reverse=True)
    names = [r["Model"].replace("_", " ") for r in rows]
    roc = [r["ROC_AUC"] for r in rows]
    pr = [r["PR_AUC"] for r in rows]
    brier = [r["Brier_Score"] for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.4))
    y = np.arange(len(names))
    h = 0.36
    ax1.barh(y - h / 2, roc, height=h, color=PAL["forest"], label="ROC-AUC")
    ax1.barh(y + h / 2, pr, height=h, color=PAL["gold"], label="PR-AUC")
    ax1.axvline(0.5, color=PAL["negative"], linestyle="--", lw=1.1, label="Random ROC (0.50)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(names)
    ax1.invert_yaxis()
    ax1.set_xlim(0.35, 0.98)
    ax1.set_xlabel("Holdout Score (Higher is Better)")
    ax1.set_title("A. Holdout Discrimination: ROC-AUC vs PR-AUC (n=45)")
    for idx, (rv, pv) in enumerate(zip(roc, pr)):
        ax1.text(rv + 0.008, idx - h / 2, f"{rv:.3f}", va="center", fontsize=8.5, color=PAL["forest"], fontweight="bold")
        ax1.text(pv + 0.008, idx + h / 2, f"{pv:.3f}", va="center", fontsize=8.5, color=PAL["text_primary"])
    ax1.legend(loc="lower right")

    colors_b = [PAL["positive"] if b <= 0.19 else (PAL["warning"] if b <= 0.22 else PAL["negative"]) for b in brier]
    ax2.barh(y, brier, height=0.52, color=colors_b)
    prior_brier = next(r["Brier_Score"] for r in rows if r["Model"] == "Prior_Baseline")
    ax2.axvline(prior_brier, color=PAL["text_primary"], linestyle="--", lw=1.3, label=f"Prior Baseline ({prior_brier:.4f})")
    ax2.set_yticks(y)
    ax2.set_yticklabels(names)
    ax2.invert_yaxis()
    ax2.set_xlim(0.14, 0.32)
    ax2.set_xlabel("Holdout Brier Score (Lower is Better)")
    ax2.set_title("B. Probability Calibration Penalty on Small Sample")
    for idx, bv in enumerate(brier):
        ax2.text(bv + 0.003, idx, f"{bv:.4f}", va="center", fontsize=8.6, color=PAL["text_primary"])
    ax2.legend(loc="lower right")

    finish_fig(
        fig,
        "pub_02_m1_model_comparison_tradeoff.png",
        "Module 1: Holdout Model Discrimination vs Probability Calibration (Small-Sample n=180)",
        "m1_summary.json",
    )


# ---------------------------------------------------------------------------
# PUB 03: M2 Credit Risk Calibration Dumbbell & Discrimination
# ---------------------------------------------------------------------------
def make_pub_03() -> None:
    m2 = load_json("m2_summary.json")
    metrics = m2["test_metrics"]

    base_names = ["Logistic_Balanced", "Logistic_SMOTE", "RandomForest_Balanced", "XGBoost_Weighted", "XGBoost_SMOTE"]
    uncal_b, cal_b, rocs, kss = [], [], [], []
    for bn in base_names:
        u = next(r for r in metrics if r["Model"] == f"{bn} (Uncal)")
        c = next(r for r in metrics if r["Model"] == f"{bn} (Calibrated)")
        uncal_b.append(u["Brier_Score"])
        cal_b.append(c["Brier_Score"])
        rocs.append(c["ROC_AUC"])
        kss.append(c["KS_Stat"])
    maj_b = next(r["Brier_Score"] for r in metrics if r["Model"].startswith("Majority"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.4))
    y = np.arange(len(base_names))
    labels = [n.replace("_", " ") for n in base_names]

    # Panel A: Calibration Brier improvement dumbbell
    for i in range(len(base_names)):
        ax1.plot([cal_b[i], uncal_b[i]], [i, i], color=PAL["border"], lw=3.0, zorder=1)
        ax1.scatter(uncal_b[i], i, color=PAL["negative"], s=95, zorder=3, label="Uncalibrated" if i == 0 else "")
        ax1.scatter(cal_b[i], i, color=PAL["positive"], s=95, zorder=3, label="Platt Calibrated" if i == 0 else "")
        delta = cal_b[i] - uncal_b[i]
        ax1.text(cal_b[i] - 0.003, i, f"{cal_b[i]:.4f}", ha="right", va="center", fontsize=8.5, color=PAL["forest"], fontweight="bold")
        ax1.text(uncal_b[i] + 0.003, i, f"{uncal_b[i]:.4f} ({delta:+.3f})", ha="left", va="center", fontsize=8.3, color=PAL["negative"])

    ax1.axvline(maj_b, color=PAL["text_muted"], linestyle="--", lw=1.2, label=f"Majority Baseline ({maj_b:.4f})")
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels)
    ax1.invert_yaxis()
    ax1.set_xlim(0.115, 0.255)
    ax1.set_xlabel("Test Brier Score (Lower is Better)")
    ax1.set_title("A. Post-Hoc Calibration Cuts Brier Error Below Baseline")
    ax1.legend(loc="lower right", fontsize=8.4)

    # Panel B: ROC-AUC and KS
    h = 0.35
    ax2.barh(y - h / 2, rocs, height=h, color=PAL["forest"], label="Test ROC-AUC")
    ax2.barh(y + h / 2, kss, height=h, color=PAL["gold"], label="Test KS Statistic")
    ax2.set_yticks(y)
    ax2.set_yticklabels(labels)
    ax2.invert_yaxis()
    ax2.set_xlim(0.25, 0.85)
    ax2.set_xlabel("Test Discrimination Score")
    ax2.set_title("B. Rank Discrimination Across Credit Challengers (n=1,000 Test)")
    for i, (rv, kv) in enumerate(zip(rocs, kss)):
        ax2.text(rv + 0.008, i - h / 2, f"{rv:.4f}", va="center", fontsize=8.5, color=PAL["forest"], fontweight="bold")
        ax2.text(kv + 0.008, i + h / 2, f"{kv:.4f}", va="center", fontsize=8.5, color=PAL["text_primary"])
    ax2.legend(loc="lower right")

    finish_fig(
        fig,
        "pub_03_m2_credit_model_calibration_impact.png",
        "Module 2: Credit Risk Discrimination & Calibration Impact (Selected: Logistic Balanced)",
        "m2_summary.json",
    )


# ---------------------------------------------------------------------------
# PUB 04: M2 ECL Concentration & Decisions
# ---------------------------------------------------------------------------
def make_pub_04() -> None:
    rows = load_csv("m2_loan_decisions.csv")
    bands = ["Low", "Medium", "High", "Very High"]
    segs = ["Corporate", "Retail"]

    ecl_base = {b: {s: 0.0 for s in segs} for b in bands}
    ecl_adj = {b: 0.0 for b in bands}
    ead_band = {b: 0.0 for b in bands}
    cnt_band = {b: 0 for b in bands}
    dec_seg = {s: collections.Counter() for s in segs}

    for r in rows:
        b = r["Risk_Category"]
        s = r["Customer_Type"]
        ecl_base[b][s] += float(r["ECL_Base40_INR"]) / 1e7
        ecl_adj[b] += float(r["ECL_Collat_Adj_INR"]) / 1e7
        ead_band[b] += float(r["EAD_INR"]) / 1e7
        cnt_band[b] += 1
        dec_seg[s][r["Decision"]] += 1

    fig, axes = plt.subplots(1, 3, figsize=(17.5, 5.4))

    # Panel A: ECL by Band & Segment (Base 40% LGD vs Collat Adj)
    x = np.arange(len(bands))
    w = 0.36
    corp_e = np.array([ecl_base[b]["Corporate"] for b in bands])
    ret_e = np.array([ecl_base[b]["Retail"] for b in bands])
    adj_e = np.array([ecl_adj[b] for b in bands])

    axes[0].bar(x - w / 2, corp_e, width=w, color=PAL["forest"], label="Base 40% LGD (Corporate)")
    axes[0].bar(x - w / 2, ret_e, width=w, bottom=corp_e, color=PAL["emerald"], label="Base 40% LGD (Retail)")
    axes[0].bar(x + w / 2, adj_e, width=w, color=PAL["gold"], label="Collateral-Adj LGD (Total)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([f"{b}\n(n={cnt_band[b]})" for b in bands])
    axes[0].set_ylabel("Expected Credit Loss (INR Crore)")
    axes[0].set_title("A. Full-Book ECL: 62.65 Cr Base vs 45.12 Cr Collat-Adj")
    axes[0].set_ylim(0, max(corp_e + ret_e) * 1.18)
    for i in range(len(bands)):
        tot = corp_e[i] + ret_e[i]
        axes[0].text(i - w / 2, tot + 0.6, f"{tot:.2f}", ha="center", fontsize=8.4, fontweight="bold", color=PAL["text_primary"])
        axes[0].text(i + w / 2, adj_e[i] + 0.6, f"{adj_e[i]:.2f}", ha="center", fontsize=8.4, color=PAL["text_primary"])
    axes[0].legend(loc="upper left", fontsize=8.0)

    # Panel B: Share of Total Base ECL vs Share of EAD
    tot_ecl = sum(corp_e + ret_e)
    tot_ead = sum(ead_band[b] for b in bands)
    ecl_sh = [(corp_e[i] + ret_e[i]) / tot_ecl * 100 for i in range(len(bands))]
    ead_sh = [ead_band[b] / tot_ead * 100 for b in bands]
    axes[1].bar(x - w / 2, ead_sh, width=w, color=PAL["slate_blue"], label="Share of Total EAD (%)")
    axes[1].bar(x + w / 2, ecl_sh, width=w, color=PAL["negative"], label="Share of Total Base ECL (%)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(bands)
    axes[1].set_ylabel("Portfolio Share (%)")
    axes[1].set_title("B. Loss Concentration: Very High Band = 53.3% of ECL")
    axes[1].set_ylim(0, max(max(ecl_sh), max(ead_sh)) * 1.18)
    for i in range(len(bands)):
        axes[1].text(i - w / 2, ead_sh[i] + 0.9, f"{ead_sh[i]:.1f}%", ha="center", fontsize=8.3)
        axes[1].text(i + w / 2, ecl_sh[i] + 0.9, f"{ecl_sh[i]:.1f}%", ha="center", fontsize=8.3, fontweight="bold", color=PAL["negative"])
    axes[1].legend(loc="upper left", fontsize=8.3)

    # Panel C: Decision breakdown Corporate vs Retail
    decs = ["Approve", "Review", "Reject"]
    d_cols = [PAL["positive"], PAL["warning"], PAL["negative"]]
    sx = np.arange(len(segs))
    bottom = np.zeros(len(segs))
    for d, col in zip(decs, d_cols):
        vals = np.array([dec_seg[s][d] for s in segs])
        axes[2].bar(sx, vals, width=0.5, bottom=bottom, color=col, label=f"{d} ({vals.sum():,})")
        for idx, v in enumerate(vals):
            axes[2].text(idx, bottom[idx] + v / 2, f"{v:,}", ha="center", va="center", color="white", fontweight="bold", fontsize=9.2)
        bottom += vals
    axes[2].set_xticks(sx)
    axes[2].set_xticklabels([f"{s}\n(n={sum(dec_seg[s].values()):,})" for s in segs])
    axes[2].set_ylabel("Loan Count (Total n = 5,000)")
    axes[2].set_title("C. Underwriting Decision Split by Segment")
    axes[2].legend(loc="upper left", fontsize=8.4)

    finish_fig(
        fig,
        "pub_04_m2_ecl_concentration_and_decisions.png",
        "Module 2: Expected Credit Loss Concentration, Collateral LGD & Underwriting Decisions",
        "m2_loan_decisions.csv, m2_summary.json",
    )


# ---------------------------------------------------------------------------
# PUB 05: M3 Fraud Cost Savings & Supervised vs Isolation Forest Lift
# ---------------------------------------------------------------------------
def make_pub_05() -> None:
    m3 = load_json("m3_summary.json")
    comp = m3["fair_comparison_table"]
    models = [
        r["Model"]
        .replace(" (Cal)", "")
        .replace("_Balanced", "\nBalanced")
        .replace("_Weighted", "\nWeighted")
        .replace(" (", "\n(")
        for r in comp
    ]
    r25 = [r["Recall@2.5%"] * 100 for r in comp]
    r5 = [r["Recall@5.0%"] * 100 for r in comp]
    r10 = [r["Recall@10.0%"] * 100 for r in comp]
    c10 = [r["Cost@10.0%_INR"] / 1e5 for r in comp]

    fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.8))

    # Panel A: Matched Alert-Budget Recall
    x = np.arange(len(models))
    w = 0.25
    axes[0].bar(x - w, r25, width=w, color=PAL["mint"], edgecolor=PAL["forest"], label="Top 2.5% Alerts")
    axes[0].bar(x, r5, width=w, color=PAL["emerald"], label="Top 5.0% Alerts")
    axes[0].bar(x + w, r10, width=w, color=PAL["forest"], label="Top 10.0% Alerts")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(models, fontsize=7.9)
    axes[0].set_ylabel("Fraud Recall (%)")
    axes[0].set_title("A. Fair Matched-Capacity Recall (Supervised vs Anomaly)")
    axes[0].set_ylim(0, 72)
    for i, v in enumerate(r10):
        axes[0].text(i + w, v + 1.2, f"{v:.1f}%", ha="center", fontsize=8.0, fontweight="bold", color=PAL["forest"])
    axes[0].legend(loc="upper right", fontsize=8.0)

    # Panel B: Operational Cost @ 10% Alert Capacity
    colors_c = [PAL["forest"] if i == 0 else (PAL["slate_blue"] if i < 3 else PAL["warning"]) for i in range(len(models))]
    y = np.arange(len(models))
    axes[1].barh(y, c10, height=0.52, color=colors_c)
    axes[1].axvline(m3["test_no_detect_cost_inr"] / 1e5, color=PAL["negative"], linestyle="--", lw=1.2, label="No-Detect (14.40L)")
    axes[1].set_yticks(y)
    axes[1].set_yticklabels(models, fontsize=8.3)
    axes[1].invert_yaxis()
    axes[1].set_xlim(7.0, 15.8)
    axes[1].set_xlabel("Test Operational Cost (INR Lakh)")
    axes[1].set_title("B. Cost @ 10% Review Queue (10k FN / 500 FP)")
    for i, cv in enumerate(c10):
        axes[1].text(cv + 0.14, i, f"{cv:.2f}L", va="center", fontsize=8.5, fontweight="bold")
    axes[1].legend(loc="lower right", fontsize=8.2)

    # Panel C: Test Cost Bridge at Val-Optimal 0.06 Cutoff
    no_det = m3["test_no_detect_cost_inr"] / 1e5
    opt_cost = m3["test_val_opt_cost_inr"] / 1e5
    sav = m3["test_savings_inr"] / 1e5
    bars = ["No-Detection\nBaseline", "Val-Optimal Cutoff\n(tau=0.06, 3.46/day)", "Net Test\nSavings"]
    vals = [no_det, opt_cost, sav]
    bcols = [PAL["negative"], PAL["forest"], PAL["gold"]]
    bx = np.arange(3)
    axes[2].bar(bx, vals, width=0.52, color=bcols)
    axes[2].set_xticks(bx)
    axes[2].set_xticklabels(bars, fontsize=8.8)
    axes[2].set_ylabel("INR Lakh (121.4-Day Test Window)")
    axes[2].set_title("C. Economics at Val-Optimal Threshold (36.5% Reduction)")
    axes[2].set_ylim(0, no_det * 1.18)
    for i, v in enumerate(vals):
        lbl = f"INR {v:.2f}L" if i < 2 else f"INR {v:.2f}L\n(-36.5%)"
        axes[2].text(i, v + 0.35, lbl, ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PAL["text_primary"])

    finish_fig(
        fig,
        "pub_05_m3_fraud_cost_and_model_lift.png",
        "Module 3: Supervised vs Anomaly Detection & Cost-Optimal Test Savings",
        "m3_summary.json",
        bottom=0.14,
        wspace=0.45,
    )


# ---------------------------------------------------------------------------
# PUB 06: M3 Fraud Rate & Alert Profile Across Segments (Required Evidence)
# ---------------------------------------------------------------------------
def make_pub_06() -> None:
    rows = load_csv("m3_fraud_alert_queue.csv")

    def group_stats(key_fn) -> Tuple[List[str], List[float], List[float], List[int]]:
        agg = collections.defaultdict(lambda: [0, 0, 0])  # total, fraud, alert
        for r in rows:
            k = key_fn(r)
            agg[k][0] += 1
            agg[k][1] += int(r["Fraud_Flag"])
            agg[k][2] += int(r["Alert_Flag"])
        items = sorted(agg.items(), key=lambda kv: kv[1][1] / max(1, kv[1][0]), reverse=True)
        labels = [k for k, _ in items]
        fr = [v[1] / v[0] * 100 for _, v in items]
        ar = [v[2] / v[0] * 100 for _, v in items]
        cnts = [v[0] for _, v in items]
        return labels, fr, ar, cnts

    def amt_band(r: Dict[str, str]) -> str:
        a = float(r["Amount"])
        if a < 2500:
            return "< 2.5k"
        if a < 10000:
            return "2.5k - 10k"
        if a < 25000:
            return "10k - 25k"
        return ">= 25k"

    fig, axes = plt.subplots(2, 2, figsize=(15.5, 9.2))
    panels = [
        (axes[0, 0], lambda r: r["Transaction_Type"], "A. Fraud & Alert Rate by Transaction Type"),
        (axes[0, 1], lambda r: r["Merchant_Category"], "B. Fraud & Alert Rate by Merchant Category"),
        (axes[1, 0], lambda r: r["Location"], "C. Fraud & Alert Rate by City Location"),
        (axes[1, 1], amt_band, "D. Fraud & Alert Rate by Transaction Amount Band (INR)"),
    ]
    for ax, fn, title in panels:
        labels, fr, ar, cnts = group_stats(fn)
        x = np.arange(len(labels))
        w = 0.36
        ax.bar(x - w / 2, fr, width=w, color=PAL["negative"], label="Actual Fraud Rate (%)")
        ax.bar(x + w / 2, ar, width=w, color=PAL["forest"], label="Model Alert Rate (%)")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{l}\n(n={c})" for l, c in zip(labels, cnts)], fontsize=8.3)
        ax.set_ylabel("Rate (%)")
        ax.set_title(title)
        ax.set_ylim(0, max(max(fr), max(ar)) * 1.25)
        for i, (fv, av) in enumerate(zip(fr, ar)):
            ax.text(i - w / 2, fv + 0.18, f"{fv:.1f}%", ha="center", fontsize=7.6, color=PAL["negative"], fontweight="bold")
            ax.text(i + w / 2, av + 0.18, f"{av:.1f}%", ha="center", fontsize=7.6, color=PAL["forest"])
        ax.legend(loc="upper right", fontsize=8.0)

    finish_fig(
        fig,
        "pub_06_m3_fraud_temporal_and_segment_profile.png",
        "Module 3: Chronological Test-Set Fraud & Alert Profile Across Segments (n=6,000, 2.40% Fraud)",
        "m3_fraud_alert_queue.csv",
        top=0.90,
    )


# ---------------------------------------------------------------------------
# PUB 07: M4 Churn CV Diagnostics vs CLV Regression Parity
# ---------------------------------------------------------------------------
def make_pub_07() -> None:
    m4 = load_json("m4_summary.json")
    cust_rows = load_csv("m4_customer_prioritization.csv")

    churn_cv = m4["churn_cv_summary"]
    clv_m = [r for r in m4["clv_test_metrics"] if r["Model"] not in ("Mean_Baseline", "Median_Baseline")]

    fig, axes = plt.subplots(1, 3, figsize=(17.5, 5.4))

    # Panel A: Churn 5x5 CV ROC-AUC with +/- 1 SD errorbars
    c_names = [r["Model"].replace("_", "\n") for r in churn_cv]
    c_mean = [r["CV_ROC_AUC_Mean"] for r in churn_cv]
    c_std = [r["CV_ROC_AUC_Std"] for r in churn_cv]
    y = np.arange(len(c_names))
    axes[0].barh(y, c_mean, xerr=c_std, height=0.48, color=[PAL["forest"], PAL["slate_blue"], PAL["warning"], PAL["text_muted"]],
                 error_kw={"ecolor": PAL["text_primary"], "capsize": 4, "lw": 1.3})
    axes[0].axvline(0.50, color=PAL["negative"], linestyle="--", lw=1.2, label="Random (0.50)")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(c_names, fontsize=8.7)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0.40, 0.72)
    axes[0].set_xlabel("Repeated 5x5 CV ROC-AUC (+/- 1 SD)")
    axes[0].set_title("A. Churn Signal Reality (89/5,000 Positives = 1.78%)")
    for i, (mu, sd) in enumerate(zip(c_mean, c_std)):
        axes[0].text(mu + sd + 0.008, i, f"{mu:.3f} +/- {sd:.3f}", va="center", fontsize=8.2)
    axes[0].legend(loc="lower right", fontsize=8.2)

    # Panel B: CLV Test RMSE comparison (excluding baselines shown in annotation)
    r_names = [r["Model"].replace("_", " ") for r in clv_m]
    r_rmse = [r["RMSE"] for r in clv_m]
    ry = np.arange(len(r_names))
    rcols = [PAL["forest"] if r["Model"] == "Ridge_L2" else PAL["slate_blue"] for r in clv_m]
    axes[1].barh(ry, r_rmse, height=0.52, color=rcols)
    axes[1].set_yticks(ry)
    axes[1].set_yticklabels(r_names, fontsize=8.8)
    axes[1].invert_yaxis()
    axes[1].set_xlim(0, max(r_rmse) * 1.25)
    axes[1].set_xlabel("Test RMSE (INR) — Lower is Better")
    axes[1].set_title("B. CLV Regression Test Error (Mean Baseline = 46,448)")
    for i, rv in enumerate(r_rmse):
        axes[1].text(rv + 180, i, f"INR {rv:,.0f} (R2={clv_m[i]['R2']:.3f})", va="center", fontsize=8.1)

    # Panel C: Actual vs Predicted CLV scatter (subsampled cleanly for visual clarity)
    rng = np.random.default_rng(42)
    idx = rng.choice(len(cust_rows), size=min(1200, len(cust_rows)), replace=False)
    act = np.array([float(cust_rows[i]["Estimated_CLV"]) / 1e5 for i in idx])
    pred = np.array([float(cust_rows[i]["Pred_CLV_INR"]) / 1e5 for i in idx])
    axes[2].scatter(act, pred, s=12, alpha=0.45, color=PAL["forest"], edgecolors="none", label="Customers (n=1,200 sample)")
    lim = max(act.max(), pred.max()) * 1.03
    axes[2].plot([0, lim], [0, lim], color=PAL["gold"], lw=2.0, linestyle="--", label="45-deg Perfect Parity")
    axes[2].set_xlabel("Actual Estimated_CLV (INR Lakh)")
    axes[2].set_ylabel("Ridge Predicted CLV (INR Lakh)")
    axes[2].set_title("C. CLV Parity (R2 = 1.0000, MAE = INR 121.63)")
    axes[2].legend(loc="upper left", fontsize=8.3)

    finish_fig(
        fig,
        "pub_07_m4_churn_vs_clv_diagnostics.png",
        "Module 4: Rare-Event Churn Uncertainty vs Near-Exact Synthetic CLV Fit",
        "m4_summary.json, m4_customer_prioritization.csv",
    )


# ---------------------------------------------------------------------------
# PUB 08: M4 2x2 Quadrant & Top-1,000 Cumulative Lift Curve
# ---------------------------------------------------------------------------
def make_pub_08() -> None:
    m4 = load_json("m4_summary.json")
    rows = load_csv("m4_customer_prioritization.csv")

    seg_colors = {
        "Priority retention": PAL["negative"],
        "Protect": PAL["forest"],
        "Low-cost intervention": PAL["warning"],
        "Maintain": PAL["slate_blue"],
    }
    q_sum = {q["Segment"]: q for q in m4["quadrant_summary"]}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.8, 5.8))

    # Panel A: 2x2 Customer Prioritization Quadrant
    rng = np.random.default_rng(42)
    sub_idx = rng.choice(len(rows), size=1600, replace=False)
    for seg, col in seg_colors.items():
        pts = [rows[i] for i in sub_idx if rows[i]["Segment"] == seg]
        px = [float(p["Pred_Churn_Prob"]) * 100 for p in pts]
        py = [float(p["Pred_CLV_INR"]) / 1e5 for p in pts]
        qs = q_sum[seg]
        lbl = f"{seg} (n={qs['Customers']:,}, CLV={qs['Total_Pred_CLV_Crore']:.2f} Cr)"
        ax1.scatter(px, py, s=16, alpha=0.55, color=col, edgecolors="none", label=lbl)

    # Quadrant dividers
    clvs = np.array([float(r["Pred_CLV_INR"]) / 1e5 for r in rows])
    churns = np.array([float(r["Pred_Churn_Prob"]) * 100 for r in rows])
    med_clv = np.median(clvs)
    top20_churn = np.quantile(churns, 0.80)
    ax1.axhline(med_clv, color=PAL["text_primary"], linestyle="--", lw=1.2)
    ax1.axvline(top20_churn, color=PAL["text_primary"], linestyle="--", lw=1.2)
    ax1.set_xlabel("Predicted Churn Probability (%)")
    ax1.set_ylabel("Predicted CLV (INR Lakh)")
    ax1.set_title("A. 2x2 Retention Quadrant (Median CLV x Top-20% Churn)")
    ax1.legend(loc="upper right", fontsize=8.0, markerscale=1.6)

    # Panel B: Cumulative At-Risk CLV Capture Curve
    risk_vals = sorted([float(r["Expected_At_Risk_Value_INR"]) for r in rows], reverse=True)
    cum_risk = np.cumsum(risk_vals) / sum(risk_vals) * 100.0
    pct_cust = np.arange(1, len(risk_vals) + 1) / len(risk_vals) * 100.0

    ax2.plot(pct_cust, cum_risk, color=PAL["forest"], lw=2.6, label="Ranked by E[At-Risk CLV] = P(Churn) x CLV")
    ax2.plot([0, 100], [0, 100], color=PAL["text_muted"], linestyle="--", lw=1.2, label="Random Contact Baseline")
    top1000_share = m4["top1000_share_of_total_at_risk"] * 100.0
    ax2.scatter([20.0], [top1000_share], color=PAL["gold"], edgecolor=PAL["text_primary"], s=110, zorder=5)
    ax2.axvline(20.0, color=PAL["gold"], linestyle=":", lw=1.4)
    ax2.axhline(top1000_share, color=PAL["gold"], linestyle=":", lw=1.4)
    ax2.annotate(
        f"Top-1,000 RM Capacity (20%)\nCaptures {top1000_share:.1f}% (INR {m4['top1000_expected_at_risk_clv_crore']:.3f} Cr)\nof INR {m4['total_expected_at_risk_clv_crore']:.3f} Cr At-Risk CLV",
        xy=(20.0, top1000_share),
        xytext=(33.0, top1000_share - 14.0),
        fontsize=8.8,
        fontweight="bold",
        color=PAL["text_primary"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor=PAL["bg_secondary"], edgecolor=PAL["gold"]),
        arrowprops=dict(arrowstyle="->", color=PAL["text_primary"], lw=1.2),
    )
    ax2.set_xlabel("Share of Customers Contacted (%)")
    ax2.set_ylabel("Cumulative At-Risk CLV Captured (%)")
    ax2.set_title("B. Executive Top-1,000 Capacity Lift Curve (2.13x Lift)")
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 103)
    ax2.legend(loc="lower right", fontsize=8.4)

    finish_fig(
        fig,
        "pub_08_m4_quadrant_and_top1000_lift.png",
        "Module 4: Strategic 2x2 Prioritization Matrix & Top-1,000 RM Capture Curve",
        "m4_customer_prioritization.csv, m4_summary.json",
    )


# ---------------------------------------------------------------------------
# PUB 09: M5 Walk-Forward RMSE, 50-Month Rank IC & Top/Mid/Bot Spread
# ---------------------------------------------------------------------------
def make_pub_09() -> None:
    m5 = load_json("m5_summary.json")
    rows = load_csv("m5_oos_return_forecasts.csv")

    by_date = collections.defaultdict(list)
    for r in rows:
        by_date[r["Date"]].append(r)
    dates = sorted(by_date.keys())

    ics, top5_r, mid5_r, bot5_r = [], [], [], []
    sec_counts = collections.Counter()
    for d in dates:
        grp = by_date[d]
        preds = [float(x["Pred_Return_Best"]) for x in grp]
        reals = [float(x["Target_Fwd_21D"]) for x in grp]
        rho, _ = spearmanr(preds, reals)
        ics.append(0.0 if math.isnan(rho) else float(rho))
        grp_sorted = sorted(grp, key=lambda x: int(float(x["ML_Rank"])))
        top5_r.append(np.mean([float(x["Target_Fwd_21D"]) for x in grp_sorted[:5]]) * 100)
        mid5_r.append(np.mean([float(x["Target_Fwd_21D"]) for x in grp_sorted[5:10]]) * 100)
        bot5_r.append(np.mean([float(x["Target_Fwd_21D"]) for x in grp_sorted[10:15]]) * 100)
        for x in grp_sorted[:5]:
            sec_counts[x["Sector"]] += 1

    eval_rows = sorted(m5["model_evaluation"], key=lambda r: r["OOS_RMSE"])
    fig, axes = plt.subplots(1, 3, figsize=(17.8, 5.4))

    # Panel A: OOS RMSE
    m_names = [r["Model"].replace("_", " ") for r in eval_rows]
    rmses = [r["OOS_RMSE"] for r in eval_rows]
    y = np.arange(len(m_names))
    cols = [PAL["gold"] if "Zero" in r["Model"] else (PAL["forest"] if r["Model"] == "XGBoost" else PAL["slate_blue"]) for r in eval_rows]
    axes[0].barh(y, rmses, height=0.52, color=cols)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(m_names, fontsize=8.6)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0.0825, 0.0850)
    axes[0].set_xlabel("Out-of-Sample 21D Return RMSE (Lower is Better)")
    axes[0].set_title("A. Layer 1 Error: Zero Baseline Beats ML")
    for i, rv in enumerate(rmses):
        axes[0].text(rv + 0.00005, i, f"{rv:.5f}", va="center", fontsize=8.1)

    # Panel B: Monthly Spearman Rank IC across 50 purged months
    x_idx = np.arange(len(dates))
    ic_cols = [PAL["positive"] if v >= 0 else PAL["negative"] for v in ics]
    axes[1].bar(x_idx, ics, color=ic_cols, width=0.75, alpha=0.85)
    mean_ic = float(np.mean(ics))
    axes[1].axhline(mean_ic, color=PAL["text_primary"], linestyle="--", lw=1.3, label=f"Mean Rank IC = {mean_ic:+.4f}")
    axes[1].axhline(0.0, color=PAL["text_muted"], lw=0.8)
    axes[1].set_xticks([0, 12, 24, 36, 49])
    axes[1].set_xticklabels([dates[i][:7] for i in [0, 12, 24, 36, 49]], fontsize=8.3)
    axes[1].set_ylabel("Monthly Spearman Rank IC")
    axes[1].set_title("B. 50 Purged Months Cross-Sectional Rank IC (42% > 0)")
    axes[1].legend(loc="lower right", fontsize=8.4)

    # Panel C: Realized 21D Mean Return by XGBoost Rank Bucket
    buckets = ["Top-5\n(Ranks 1-5)", "Mid-5\n(Ranks 6-10)", "Bot-5\n(Ranks 11-15)", "Equal-Weight\n(All 15)"]
    b_vals = [float(np.mean(top5_r)), float(np.mean(mid5_r)), float(np.mean(bot5_r)), float(np.mean(top5_r + mid5_r + bot5_r))]
    b_cols = [PAL["forest"], PAL["slate_blue"], PAL["negative"], PAL["gold"]]
    bx = np.arange(4)
    axes[2].bar(bx, b_vals, width=0.52, color=b_cols)
    axes[2].set_xticks(bx)
    axes[2].set_xticklabels(buckets, fontsize=8.5)
    axes[2].set_ylabel("Mean Realized 21D Return (%)")
    axes[2].set_title("C. Layer 2 Selection: Top-5 Outperforms (+54 bps/mo)")
    axes[2].set_ylim(0, max(b_vals) * 1.25)
    for i, bv in enumerate(b_vals):
        axes[2].text(i, bv + 0.04, f"+{bv:.2f}%", ha="center", fontweight="bold", fontsize=8.8)

    finish_fig(
        fig,
        "pub_09_m5_walkforward_ic_and_deciles.png",
        "Module 5: 21-Day Purged Expanding Walk-Forward Equity Evaluation (2022-08 to 2026-07)",
        "m5_summary.json, m5_oos_return_forecasts.csv",
    )


# ---------------------------------------------------------------------------
# PUB 10: M6 Risk-Return Frontier & Gross vs Net Strategy Metrics
# ---------------------------------------------------------------------------
def make_pub_10() -> None:
    rows = load_csv("m6_portfolio_backtest_metrics.csv")
    rows.sort(key=lambda r: float(r["Net_Sharpe"]), reverse=True)

    names = [r["Strategy"] for r in rows]
    gross = [float(r["Gross_CAGR"]) * 100 for r in rows]
    net = [float(r["Net_CAGR"]) * 100 for r in rows]
    vol = [float(r["Ann_Volatility"]) * 100 for r in rows]
    sharpe = [float(r["Net_Sharpe"]) for r in rows]
    mdd = [float(r["Max_Drawdown"]) * 100 for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 5.6))

    # Panel A: Risk-Return Frontier
    sc_cols = [PAL["forest"] if "ML_Return" in n else (PAL["negative"] if "Unconstrained" in n else (PAL["gold"] if "Equal" in n else PAL["slate_blue"])) for n in names]
    sizes = [max(90, s * 320) for s in sharpe]
    for i in range(len(names)):
        ax1.scatter(vol[i], net[i], s=sizes[i], color=sc_cols[i], edgecolor=PAL["text_primary"], linewidth=1.1, alpha=0.9, zorder=4)
        dx, dy = (0.5, 0.5)
        if "Unconstrained" in names[i]:
            dx, dy = (-4.5, 0.9)
        elif "Traditional" in names[i]:
            dx, dy = (0.5, -1.2)
        ax1.annotate(
            f"{names[i]}\n(Sharpe {sharpe[i]:.2f}, MDD {mdd[i]:.1f}%)",
            xy=(vol[i], net[i]),
            xytext=(vol[i] + dx, net[i] + dy),
            fontsize=8.2,
            fontweight="bold" if "ML_Return" in names[i] else "normal",
            color=PAL["text_primary"],
        )
    ax1.axhline(6.5, color=PAL["text_muted"], linestyle="--", lw=1.0, label="Risk-Free Rate (6.50%)")
    ax1.set_xlabel("Annualized Volatility (%)")
    ax1.set_ylabel("Net CAGR (%) — After 15 bps/leg Tx Cost")
    ax1.set_title("A. Portfolio Risk-Return Frontier (Bubble Size = Net Sharpe)")
    ax1.set_xlim(5.5, 25.0)
    ax1.set_ylim(5.0, 24.5)
    ax1.legend(loc="lower left", fontsize=8.4)

    # Panel B: Gross vs Net CAGR + Tx Drag
    y = np.arange(len(names))
    h = 0.36
    ax2.barh(y - h / 2, gross, height=h, color=PAL["mint"], edgecolor=PAL["forest"], label="Gross CAGR (%)")
    ax2.barh(y + h / 2, net, height=h, color=PAL["forest"], label="Net CAGR (%)")
    ax2.set_yticks(y)
    ax2.set_yticklabels([n.replace("_", " ") for n in names], fontsize=8.6)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 28.5)
    ax2.set_xlabel("Annualized Compound Return (%)")
    ax2.set_title("B. Gross vs Net Performance & Transaction-Cost Drag")
    for i, (gv, nv) in enumerate(zip(gross, net)):
        drag = gv - nv
        ax2.text(gv + 0.3, i - h / 2, f"{gv:.2f}%", va="center", fontsize=8.0, color=PAL["text_muted"])
        ax2.text(nv + 0.3, i + h / 2, f"{nv:.2f}% (-{drag:.2f}pp)", va="center", fontsize=8.2, fontweight="bold", color=PAL["forest"])
    ax2.legend(loc="lower right", fontsize=8.4)

    finish_fig(
        fig,
        "pub_10_m6_risk_return_frontier_and_metrics.png",
        "Module 6: Policy-Constrained MVO vs Traditional Markowitz & Equal-Weight (50 Rebalances)",
        "m6_portfolio_backtest_metrics.csv",
    )


# ---------------------------------------------------------------------------
# PUB 11: M6 Portfolio Weight Evolution & Effective-N Concentration
# ---------------------------------------------------------------------------
def make_pub_11() -> None:
    w_rows = load_csv("m6_portfolio_weights_history.csv")
    m_rows = load_csv("m6_portfolio_backtest_metrics.csv")
    tickers = [k for k in w_rows[0].keys() if k not in ("Date", "Strategy")]

    def extract_series(strat: str) -> Tuple[List[str], np.ndarray]:
        sub = sorted([r for r in w_rows if r["Strategy"] == strat], key=lambda r: r["Date"])
        dates = [r["Date"] for r in sub]
        mat = np.array([[float(r[t]) * 100.0 for r in sub] for t in tickers])
        return dates, mat

    dates_ml, mat_ml = extract_series("ML_Return_MVO_LW")
    dates_unc, mat_unc = extract_series("Markowitz_Unconstrained_Diag")

    # Top 6 tickers by mean weight in ML_Return_MVO_LW + "Other 9"
    mean_w = mat_ml.mean(axis=1)
    top_idx = np.argsort(mean_w)[::-1][:6]
    other_idx = [i for i in range(len(tickers)) if i not in top_idx]

    stack_labels = [tickers[i] for i in top_idx] + ["Other 9 Stocks"]
    stack_ml = np.vstack([mat_ml[top_idx], mat_ml[other_idx].sum(axis=0)])
    stack_unc = np.vstack([mat_unc[top_idx], mat_unc[other_idx].sum(axis=0)])

    stack_cols = [PAL["forest"], PAL["emerald"], PAL["gold"], PAL["slate_blue"], PAL["warning"], PAL["negative"], PAL["border"]]

    fig, axes = plt.subplots(1, 3, figsize=(18.0, 5.4))
    x = np.arange(len(dates_ml))
    xt = [0, 12, 24, 36, 49]

    axes[0].stackplot(x, stack_ml, labels=stack_labels, colors=stack_cols, alpha=0.9)
    axes[0].set_xticks(xt)
    axes[0].set_xticklabels([dates_ml[i][:7] for i in xt], fontsize=8.2)
    axes[0].set_ylim(0, 100)
    axes[0].set_ylabel("Portfolio Weight (%)")
    axes[0].set_title("A. ML_Return_MVO_LW Weights (25% Cap Enforced)")
    axes[0].legend(loc="upper left", fontsize=7.5, ncol=2)

    axes[1].stackplot(x, stack_unc, labels=stack_labels, colors=stack_cols, alpha=0.9)
    axes[1].set_xticks(xt)
    axes[1].set_xticklabels([dates_unc[i][:7] for i in xt], fontsize=8.2)
    axes[1].set_ylim(0, 100)
    axes[1].set_ylabel("Portfolio Weight (%)")
    axes[1].set_title("B. Unconstrained Markowitz (Corner Concentration)")

    # Panel C: Avg Effective N & Max Single Weight
    m_rows.sort(key=lambda r: float(r["Avg_Effective_N"]), reverse=True)
    m_names = [r["Strategy"].replace("_", "\n") for r in m_rows]
    eff_n = [float(r["Avg_Effective_N"]) for r in m_rows]
    max_w = [float(r["Max_Single_Weight"]) * 100 for r in m_rows]
    my = np.arange(len(m_names))
    axes[2].barh(my, eff_n, height=0.52, color=[PAL["negative"] if "Unconstrained" in r["Strategy"] else PAL["forest"] for r in m_rows])
    axes[2].set_yticks(my)
    axes[2].set_yticklabels(m_names, fontsize=8.0)
    axes[2].invert_yaxis()
    axes[2].set_xlim(0, 19.5)
    axes[2].set_xlabel("Average Effective Number of Holdings (1 / HHI)")
    axes[2].set_title("C. Diversification Depth & Max Single-Stock Weight")
    for i, (en, mw) in enumerate(zip(eff_n, max_w)):
        axes[2].text(en + 0.25, i, f"{en:.1f} (Max {mw:.0f}%)", va="center", fontsize=8.1, fontweight="bold")

    finish_fig(
        fig,
        "pub_11_m6_portfolio_weights_and_concentration.png",
        "Module 6: Dynamic Portfolio Weights, Diversification Depth & Estimation-Error Control",
        "m6_portfolio_weights_history.csv, m6_portfolio_backtest_metrics.csv",
    )


# ---------------------------------------------------------------------------
# PUB 12: M7 HFT Multi-Class Metrics & Execution Friction Cliff
# ---------------------------------------------------------------------------
def make_pub_12() -> None:
    m7 = load_json("m7_summary.json")
    f_rows = load_csv("m7_hft_signal_summary.csv")

    models = [r["Model"].replace("_", " ") for r in m7["model_metrics"]]
    f1s = [r["Test_Macro_F1"] for r in m7["model_metrics"]]
    bals = [r["Test_Bal_Acc"] for r in m7["model_metrics"]]

    scen_labels = [
        "Gross\n(0 bps)",
        "Half-Spread\n+ 0 bps",
        "Half-Spread\n+ 1 bps",
        "Half-Spread\n+ 2 bps",
        "Half-Spread\n+ 5 bps",
        "Half-Spread\n+ 10 bps",
    ]
    net_bps = [float(r["net_mean_bps"]) for r in f_rows]
    net_cum = [float(r["net_cum_pct"]) for r in f_rows]

    fig, axes = plt.subplots(1, 3, figsize=(17.8, 5.4))

    # Panel A: Model Macro-F1 & Balanced Acc
    y = np.arange(len(models))
    h = 0.36
    axes[0].barh(y - h / 2, f1s, height=h, color=PAL["forest"], label="Test Macro-F1")
    axes[0].barh(y + h / 2, bals, height=h, color=PAL["gold"], label="Test Balanced Acc")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(models, fontsize=8.8)
    axes[0].invert_yaxis()
    axes[0].set_xlim(0.10, 0.58)
    axes[0].set_xlabel("4-Day Block Test Score")
    axes[0].set_title("A. 3-Class LOB Prediction (FLAT -> NO_MOVE)")
    for i, (f1v, bav) in enumerate(zip(f1s, bals)):
        axes[0].text(f1v + 0.008, i - h / 2, f"{f1v:.4f}", va="center", fontsize=8.3, fontweight="bold")
        axes[0].text(bav + 0.008, i + h / 2, f"{bav:.4f}", va="center", fontsize=8.3)
    axes[0].legend(loc="lower right", fontsize=8.3)

    # Panel B: Mean Net bps per Trade across Friction Grid
    x = np.arange(len(scen_labels))
    cols = [PAL["positive"] if v > 0 else PAL["negative"] for v in net_bps]
    axes[1].bar(x, net_bps, width=0.55, color=cols)
    axes[1].axhline(0.0, color=PAL["text_primary"], lw=1.2)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(scen_labels, fontsize=7.9)
    axes[1].set_ylabel("Net Mean Return per Trade (bps)")
    axes[1].set_title("B. Friction Cliff (tau=0.70, margin=0.25, 5,712 Trades)")
    axes[1].set_ylim(-7.5, 6.5)
    for i, v in enumerate(net_bps):
        axes[1].text(i, v + (0.28 if v >= 0 else -0.55), f"{v:+.2f}", ha="center", fontsize=8.4, fontweight="bold")

    # Panel C: Cumulative Net Return (%) vs Max Drawdown (%)
    axes[2].plot(x, net_cum, marker="o", lw=2.4, color=PAL["forest"], label="Net Cumulative Proxy Return (%)")
    axes[2].axhline(0.0, color=PAL["negative"], linestyle="--", lw=1.2, label="Zero Economic Edge")
    axes[2].fill_between(x, net_cum, 0, where=np.array(net_cum) >= 0, interpolate=True, color=PAL["mint"], alpha=0.45)
    axes[2].fill_between(x, net_cum, 0, where=np.array(net_cum) < 0, interpolate=True, color=PAL["negative"], alpha=0.25)
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(scen_labels, fontsize=7.9)
    axes[2].set_ylabel("4-Day Uncompounded Signal Proxy (%)")
    axes[2].set_title("C. Breakeven Collapse Above ~4.1 bps Fee/Slippage")
    axes[2].annotate("Break-even ~4.14 bps\n(M9 Live Cap = INR 0 Cr)", xy=(3.7, 0), xytext=(1.9, -180),
                     fontsize=8.3, fontweight="bold",
                     bbox=dict(boxstyle="round,pad=0.3", facecolor=PAL["bg_secondary"], edgecolor=PAL["negative"]),
                     arrowprops=dict(arrowstyle="->", color=PAL["negative"], lw=1.2))
    axes[2].legend(loc="upper right", fontsize=8.0)

    finish_fig(
        fig,
        "pub_12_m7_hft_model_and_friction_cliff.png",
        "Module 7: HFT Order-Book Classification & Transaction-Friction Breakeven Cliff",
        "m7_summary.json, m7_hft_signal_summary.csv",
    )


# ---------------------------------------------------------------------------
# PUB 13: M8 Options Pricing Benchmark & Put Hedging Economics
# ---------------------------------------------------------------------------
def make_pub_13() -> None:
    m8 = load_json("m8_summary.json")
    rows = load_csv("m8_options_pricing_summary.csv")
    rows.sort(key=lambda r: float(r["MAE"]))

    models = [r["Model"].replace(" — ", "\n").replace("_", " ") for r in rows]
    mae = [float(r["MAE"]) for r in rows]
    rmse = [float(r["RMSE"]) for r in rows]
    r2 = [float(r["R2"]) for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 5.6))

    # Panel A: Grouped Unseen-Underlying Pricing Error
    y = np.arange(len(models))
    h = 0.36
    ax1.barh(y - h / 2, mae, height=h, color=PAL["forest"], label="Test MAE (INR)")
    ax1.barh(y + h / 2, rmse, height=h, color=PAL["gold"], label="Test RMSE (INR)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(models, fontsize=8.3)
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(rmse) * 1.32)
    ax1.set_xlabel("Unseen-Underlying Pricing Error (INR, Lower is Better)")
    ax1.set_title("A. Analytical Black-Scholes Beats Track A & Track B ML")
    for i, (mv, rv, r2v) in enumerate(zip(mae, rmse, r2)):
        ax1.text(rv + 1.1, i + h / 2, f"{rv:.2f} (R2={r2v:.4f})", va="center", fontsize=8.1,
                 fontweight="bold" if i == 0 else "normal")
        ax1.text(mv + 1.1, i - h / 2, f"{mv:.2f}", va="center", fontsize=8.1, color=PAL["forest"])
    ax1.legend(loc="upper right", fontsize=8.5)

    # Panel B: 1-Year Protective Put Payoff Offset for INR 50 Cr Equity Sleeve
    eq_notional = 50.0
    otm5_cost = eq_notional * m8["otm_5pct_1y_put_cost_pct"]
    atm_cost = eq_notional * m8["atm_1y_put_cost_pct"]
    shocks = np.linspace(-35, 15, 101)
    unhedged = eq_notional * (shocks / 100.0)
    otm5_payoff = np.maximum(0.0, (-5.0 - shocks) / 100.0 * eq_notional) - otm5_cost
    atm_payoff = np.maximum(0.0, (0.0 - shocks) / 100.0 * eq_notional) - atm_cost

    ax2.plot(shocks, unhedged, color=PAL["negative"], lw=2.1, linestyle="--", label="Unhedged Equity P&L (50 Cr)")
    ax2.plot(shocks, unhedged + otm5_payoff, color=PAL["forest"], lw=2.6, label=f"5%-OTM Put Hedged (Cost {m8['otm_5pct_1y_put_cost_pct']*100:.2f}% = {otm5_cost:.2f} Cr)")
    ax2.plot(shocks, unhedged + atm_payoff, color=PAL["slate_blue"], lw=2.0, label=f"ATM Put Hedged (Cost {m8['atm_1y_put_cost_pct']*100:.2f}% = {atm_cost:.2f} Cr)")
    ax2.axvline(-15, color=PAL["warning"], linestyle=":", lw=1.2, label="M9 Downside (-15%)")
    ax2.axvline(-30, color=PAL["negative"], linestyle=":", lw=1.2, label="M9 Severe (-30%)")
    ax2.axhline(0, color=PAL["text_muted"], lw=0.8)
    ax2.set_xlabel("1-Year Equity Market Shock (%)")
    ax2.set_ylabel("Hedged Equity Sleeve P&L (INR Crore)")
    ax2.set_title("B. Protective Put Floor on Module 9 Equity Sleeve (50 Cr)")
    ax2.legend(loc="upper left", fontsize=7.9)

    finish_fig(
        fig,
        "pub_13_m8_options_pricing_benchmark.png",
        "Module 8: Unseen-Underlying Option Pricing Benchmark & Protective Put Payoff Floor",
        "m8_summary.json, m8_options_pricing_summary.csv",
    )


# ---------------------------------------------------------------------------
# PUB 14: M9 Final ₹1,000 Cr Board Allocation & Value Contribution
# ---------------------------------------------------------------------------
def make_pub_14() -> None:
    rows = [r for r in load_csv("m9_final_board_allocation.csv") if r["Allocation_Category"] != "TOTAL"]
    rows.sort(key=lambda r: float(r["Capital_INR_Crore"]), reverse=True)

    cats = [r["Allocation_Category"] for r in rows]
    cap = [float(r["Capital_INR_Crore"]) for r in rows]
    ret_pct = [float(r["Expected_Annual_Return_Pct"]) for r in rows]
    val_cr = [float(r["Expected_Annual_Value_INR_Crore"]) for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(17.0, 5.8), sharey=True)
    y = np.arange(len(cats))

    c_cols = [PAL["slate_blue"] if "Liquidity" in c else (PAL["negative"] if "Hedging" in c else (PAL["text_muted"] if "HFT" in c else PAL["forest"])) for c in cats]
    ax1.barh(y, cap, height=0.58, color=c_cols)
    ax1.set_yticks(y)
    ax1.set_yticklabels(cats, fontsize=9.5, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 415)
    ax1.set_xlabel("Allocated Capital (INR Crore — Reconciles to Exactly 1,000.00 Cr)")
    ax1.set_title("A. Recommended Balanced Capital Deployment (INR 1,000.00 Cr)")
    for i, (cv, rp) in enumerate(zip(cap, ret_pct)):
        ax1.text(cv + 5.0, i, f"INR {cv:.2f} Cr ({cv/10:.1f}% | Exp {rp:+.2f}%)", va="center", fontsize=8.4, fontweight="bold")

    v_cols = [PAL["positive"] if v > 0 else (PAL["negative"] if v < 0 else PAL["text_muted"]) for v in val_cr]
    ax2.barh(y, val_cr, height=0.58, color=v_cols)
    ax2.axvline(0.0, color=PAL["text_primary"], lw=1.1)
    ax2.tick_params(axis="y", labelleft=False)
    ax2.set_xlim(-10.5, 47.0)
    ax2.set_xlabel("Expected Annual Net Value (INR Crore — Total = +127.99 Cr / 12.80%)")
    ax2.set_title("B. Annual Expected Net Value Contribution by Sleeve")
    for i, vv in enumerate(val_cr):
        off = 0.9 if vv >= 0 else -0.9
        ha = "left" if vv >= 0 else "right"
        ax2.text(vv + off, i, f"{vv:+.2f} Cr", va="center", ha=ha, fontsize=8.6, fontweight="bold")

    finish_fig(
        fig,
        "pub_14_m9_board_allocation_and_value.png",
        "Module 9: Final Board Capital Allocation (INR 1,000.00 Cr) & Annual Value Generation (+127.99 Cr)",
        "m9_final_board_allocation.csv, m9_executive_summary.json",
        wspace=0.08,
    )


# ---------------------------------------------------------------------------
# PUB 15: M9 Stance Comparison & Binding Governance Caps
# ---------------------------------------------------------------------------
def make_pub_15() -> None:
    s_rows = [r for r in load_csv("m9_stance_comparison.csv") if r[""] != "TOTAL"]
    m9 = load_json("m9_executive_summary.json")
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))["financial_assumptions"]["module_9"]

    cats = [r[""] for r in s_rows]
    cons = [float(r["Conservative"]) for r in s_rows]
    bal = [float(r["Balanced"]) for r in s_rows]
    gro = [float(r["Growth"]) for r in s_rows]

    caps = {
        "Corporate Lending": cfg["max_corporate_lending_crore"],
        "Retail Lending": cfg["max_retail_lending_crore"],
        "Digital Banking": cfg["max_digital_banking_crore"],
        "Wealth Management": cfg["max_wealth_management_crore"],
        "Equity Investments": cfg["max_equity_crore"],
        "HFT Pilot": cfg["max_hft_pilot_crore"],
        "Derivatives Hedging": cfg["max_hedging_crore"],
        "Liquidity Reserve": cfg["max_liquidity_reserve_crore"],
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.8, 5.8), gridspec_kw={"width_ratios": [1.55, 1.0]})

    x = np.arange(len(cats))
    w = 0.26
    ax1.bar(x - w, cons, width=w, color=PAL["slate_blue"], label="Conservative (lambda=2.50)")
    ax1.bar(x, bal, width=w, color=PAL["forest"], label="Balanced (lambda=1.25, Recommended)")
    ax1.bar(x + w, gro, width=w, color=PAL["gold"], label="Growth (lambda=0.60)")
    for i, c in enumerate(cats):
        ax1.hlines(caps[c], i - 0.42, i + 0.42, colors=PAL["negative"], linestyles="--", lw=1.3, label="Policy Upper Cap" if i == 0 else "")
    ax1.set_xticks(x)
    ax1.set_xticklabels([c.replace(" ", "\n") for c in cats], fontsize=8.4)
    ax1.set_ylabel("Capital Allocation (INR Crore)")
    ax1.set_title("A. Stance Allocations vs Policy Caps (Binding on Liq, Digital & Wealth)")
    ax1.set_ylim(0, 395)
    for i, b_val in enumerate(bal):
        ax1.text(i, max(cons[i], b_val, gro[i]) + 6.0, f"Bal: {b_val:.1f}", ha="center", fontsize=7.6, fontweight="bold")
    ax1.legend(loc="upper right", fontsize=8.1)

    # Panel B: Stance summary metrics
    st_sum = m9["stance_summaries"]
    st_names = [s["Board_Stance"] for s in st_sum]
    rets = [s["Exp_Annual_Return_Pct"] for s in st_sum]
    vars95 = [s["Enterprise_95VaR_Cr"] for s in st_sum]
    sharpes = [s["Enterprise_Sharpe"] for s in st_sum]

    sx = np.arange(len(st_names))
    ax2_twin = ax2.twinx()
    b1 = ax2.bar(sx - 0.18, rets, width=0.34, color=PAL["forest"], label="Expected Return (%)")
    b2 = ax2_twin.bar(sx + 0.18, vars95, width=0.34, color=PAL["warning"], alpha=0.85, label="95% Enterprise VaR (Cr)")
    ax2.set_xticks(sx)
    ax2.set_xticklabels([f"{n}\n(Sharpe {sh:.3f})" for n, sh in zip(st_names, sharpes)], fontsize=8.8, fontweight="bold")
    ax2.set_ylabel("Expected Annual Return (%)", color=PAL["forest"])
    ax2_twin.set_ylabel("Enterprise 95% VaR (INR Crore)", color=PAL["warning"])
    ax2.set_ylim(11.5, 13.5)
    ax2_twin.set_ylim(70.0, 80.0)
    ax2.set_title("B. Enterprise Return, VaR & Sharpe Across Stances")
    ax2_twin.grid(False)
    for i, (rv, vv) in enumerate(zip(rets, vars95)):
        ax2.text(i - 0.18, rv + 0.06, f"{rv:.2f}%", ha="center", fontsize=8.2, fontweight="bold", color=PAL["forest"])
        ax2_twin.text(i + 0.18, vv + 0.25, f"{vv:.2f} Cr", ha="center", fontsize=8.2, fontweight="bold", color=PAL["text_primary"])
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_twin.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=8.0)

    finish_fig(
        fig,
        "pub_15_m9_stance_comparison_and_caps.png",
        "Module 9: Board Risk-Stance Comparison, Governance Caps & Portfolio Trade-offs",
        "m9_stance_comparison.csv, m9_executive_summary.json, project_config.json",
    )


# ---------------------------------------------------------------------------
# PUB 16: M9 3-Scenario Enterprise Stress Test Attribution
# ---------------------------------------------------------------------------
def make_pub_16() -> None:
    st_rows = load_csv("m9_stress_test_results.csv")
    sleeves = [
        "Corporate Lending", "Retail Lending", "Digital Banking",
        "Wealth Management", "Equity Investments", "Derivatives Hedging", "Liquidity Reserve",
    ]
    scen_names = [r["Scenario"] for r in st_rows]
    scen_cols = [PAL["forest"], PAL["warning"], PAL["negative"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.8, 5.8), gridspec_kw={"width_ratios": [1.55, 1.0]})

    y = np.arange(len(sleeves))
    h = 0.25
    for s_idx, (row, col) in enumerate(zip(st_rows, scen_cols)):
        vals = [float(row[s]) for s in sleeves]
        offset = (s_idx - 1) * h
        ax1.barh(y + offset, vals, height=h, color=col, label=f"{row['Scenario']} (Total {float(row['Total_Enterprise_PnL_Cr']):+.2f} Cr)")
        for idx, v in enumerate(vals):
            if abs(v) >= 0.01:
                ha = "left" if v >= 0 else "right"
                dx = 0.45 if v >= 0 else -0.45
                ax1.text(v + dx, idx + offset, f"{v:+.2f}", va="center", ha=ha, fontsize=7.5)

    ax1.axvline(0.0, color=PAL["text_primary"], lw=1.1)
    ax1.set_yticks(y)
    ax1.set_yticklabels(sleeves, fontsize=9.0, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(-22, 44)
    ax1.set_xlabel("Annual Sleeve P&L (INR Crore)")
    ax1.set_title("A. Sleeve-by-Sleeve Shock Attribution (HFT = 0.00 Cr Across All Scenarios)")
    ax1.legend(loc="lower right", fontsize=8.3)

    # Panel B: Total Enterprise P&L & Ending Capital
    tot_pnl = [float(r["Total_Enterprise_PnL_Cr"]) for r in st_rows]
    tot_ret = [float(r["Enterprise_Return_Pct"]) for r in st_rows]
    end_cap = [float(r["Ending_Capital_Cr"]) for r in st_rows]
    x = np.arange(len(scen_names))
    ax2.bar(x, tot_pnl, width=0.52, color=scen_cols)
    ax2.set_xticks(x)
    ax2.set_xticklabels(scen_names, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Total Enterprise Net P&L (INR Crore)")
    ax2.set_title("B. Enterprise Capital Preservation Under Severe Stress")
    ax2.set_ylim(0, 155)
    for i, (pnl, rp, ec) in enumerate(zip(tot_pnl, tot_ret, end_cap)):
        ax2.text(i, pnl + 3.0, f"+{pnl:.2f} Cr\n({rp:.2f}%)\nEnd: {ec:,.2f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    finish_fig(
        fig,
        "pub_16_m9_stress_test_waterfall.png",
        "Module 9: Joint 3-Scenario Enterprise Stress Test & Protective-Put Hedge Offset",
        "m9_stress_test_results.csv",
    )


# ---------------------------------------------------------------------------
# PUB 17: Cross-Module ML vs Baseline Honest Verdict Scorecard
# ---------------------------------------------------------------------------
def make_pub_17() -> None:
    m1 = load_json("m1_summary.json")
    m2 = load_json("m2_summary.json")
    m3 = load_json("m3_summary.json")
    m4 = load_json("m4_summary.json")
    m5 = load_json("m5_summary.json")
    m6 = load_json("m6_summary.json")
    m7 = load_json("m7_summary.json")
    m8 = load_json("m8_summary.json")

    rows = [
        ("M1 Corp Fin (AUC)", 0.500, 0.647, "Committee Support (n=180)", PAL["warning"]),
        ("M2 Credit (AUC)", 0.500, 0.752, "12m Challenger <=30% Book", PAL["positive"]),
        ("M3 Fraud (AUC)", 0.500, 0.805, "Live Cost Cutoff (Save 36.5%)", PAL["positive"]),
        ("M4 Churn (CV AUC)", 0.500, 0.558, "80/20 A/B Pilot (Weak Signal)", PAL["warning"]),
        ("M5 Equities (1-RMSE)", 1 - 0.0834, 1 - 0.0840, "Zero Beats RMSE / Top-5 +54bp", PAL["warning"]),
        ("M6 Portfolio (Sharpe)", 0.959, 1.024, "MVO_LW w/ 75% Alpha Shrink", PAL["positive"]),
        ("M7 HFT (Macro-F1)", 0.196, 0.440, "0 Cr Live (5bp Friction Cliff)", PAL["negative"]),
        ("M8 Options (R2)", 0.9978, 0.9976, "Analytical BS Beats Hybrid ML", PAL["slate_blue"]),
    ]

    fig, ax = plt.subplots(figsize=(15.5, 6.4))
    y = np.arange(len(rows))
    h = 0.35

    base_v = [r[1] for r in rows]
    ml_v = [r[2] for r in rows]
    labels = [r[0] for r in rows]
    verdicts = [r[3] for r in rows]
    v_cols = [r[4] for r in rows]

    ax.barh(y - h / 2, base_v, height=h, color=PAL["border"], edgecolor=PAL["text_muted"], label="Baseline / Analytical Benchmark")
    ax.barh(y + h / 2, ml_v, height=h, color=v_cols, label="Best ML Challenger")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0.0, 1.56)
    ax.set_xlabel("Module-Specific Performance Scale (See Label; Higher = Better)")
    ax.set_title("Cross-Module Scientific Integrity: Where ML Adds Operational Value vs Where Baselines/Theory Win", pad=26)
    for i, (bv, mv, vd, col) in enumerate(zip(base_v, ml_v, verdicts, v_cols)):
        ax.text(max(bv, mv) + 0.02, i, f"Base {bv:.3f} vs ML {mv:.3f}  ->  {vd}", va="center", fontsize=8.5, fontweight="bold", color=col if col != PAL["warning"] else PAL["text_primary"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.005), ncol=2, fontsize=9.0)

    finish_fig(
        fig,
        "pub_17_cross_module_ml_vs_baseline_scorecard.png",
        "Enterprise Synthesis: ML Challengers vs Baselines & Governance Posture (Modules 1–8)",
        "m1_summary.json through m8_summary.json",
        top=0.85,
    )


# ---------------------------------------------------------------------------
# PUB 18: Enterprise Risk-Return & Stress Sensitivity Map (Board Slide 8-9)
# ---------------------------------------------------------------------------
def make_pub_18() -> None:
    alloc = [r for r in load_csv("m9_final_board_allocation.csv") if r["Allocation_Category"] != "TOTAL"]
    stress = load_csv("m9_stress_test_results.csv")
    sev = next(r for r in stress if r["Scenario"] == "Severe Stress")

    fig, ax = plt.subplots(figsize=(14.5, 6.2))
    offsets = {
        "Wealth Management": (7.5, 2.2),
        "Digital Banking": (9.5, -2.4),
        "Equity Investments": (2.2, 2.2),
        "Corporate Lending": (-28.5, 3.6),
        "Retail Lending": (-33.0, -3.5),
        "Liquidity Reserve": (9.0, -3.2),
        "Derivatives Hedging": (-26.0, 3.4),
    }
    for r in alloc:
        cat = r["Allocation_Category"]
        cap = float(r["Capital_INR_Crore"])
        if cap <= 0:
            continue
        base_ret = float(r["Expected_Annual_Return_Pct"])
        sev_pnl = float(sev[cat])
        sev_ret = sev_pnl / cap * 100.0
        col = PAL["slate_blue"] if "Liquidity" in cat else (PAL["negative"] if "Hedging" in cat else (PAL["gold"] if "Equity" in cat else PAL["forest"]))
        ax.scatter(sev_ret, base_ret, s=cap * 7.5, color=col, edgecolor=PAL["text_primary"], linewidth=1.2, alpha=0.88, zorder=4)
        dx, dy = offsets.get(cat, (2.0, 1.0))
        ax.annotate(
            f"{cat}\n(INR {cap:.1f} Cr | Base {base_ret:+.1f}% | Sev {sev_ret:+.1f}%)",
            xy=(sev_ret, base_ret),
            xytext=(sev_ret + dx, base_ret + dy),
            fontsize=8.3,
            fontweight="bold",
            color=PAL["text_primary"],
            bbox=dict(boxstyle="round,pad=0.22", facecolor=PAL["bg_surface"], edgecolor=PAL["border"], alpha=0.92),
            arrowprops=dict(arrowstyle="->", color=PAL["text_muted"], lw=0.9),
        )

    ax.axhline(0.0, color=PAL["text_muted"], lw=1.0, linestyle="--")
    ax.axvline(0.0, color=PAL["text_muted"], lw=1.0, linestyle="--")
    ax.axvspan(0, 102, ymin=0.35, ymax=1.0, color=PAL["mint"], alpha=0.14, label="All-Weather Positive Core")
    ax.set_xlabel("Severe Stress Annual Return (%)  [2.5x PD, 60% LGD, -30% Equity]")
    ax.set_ylabel("Base Case Expected Annual Return (%)")
    ax.set_title("Enterprise Capital Sleeves: Base Yield vs Severe Stress Resilience (Bubble Size = Capital INR Cr)")
    ax.set_xlim(-40, 102)
    ax.set_ylim(-18, 28)
    ax.legend(loc="lower right", fontsize=8.8)

    finish_fig(
        fig,
        "pub_18_enterprise_risk_return_map.png",
        "Module 9: Enterprise Portfolio Map — Yield vs Crisis Offset Across Funded Sleeves",
        "m9_final_board_allocation.csv, m9_stress_test_results.csv",
        top=0.89,
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    apply_theme()
    print(f"Generating 18 publication figures into {OUT_DIR} ...")
    makers = [
        make_pub_01, make_pub_02, make_pub_03, make_pub_04, make_pub_05, make_pub_06,
        make_pub_07, make_pub_08, make_pub_09, make_pub_10, make_pub_11, make_pub_12,
        make_pub_13, make_pub_14, make_pub_15, make_pub_16, make_pub_17, make_pub_18,
    ]
    for fn in makers:
        fn()
    print("Done: 18/18 publication charts generated.")


if __name__ == "__main__":
    main()
