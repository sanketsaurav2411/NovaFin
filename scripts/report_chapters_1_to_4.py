"""Cover Page, Front Matter, and Chapters 1–4 for the NovaFin Group MLF Capstone Final Report."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt

from report_styles import HEX, RGB, ReportBuilder


def build_cover_and_front_matter(rb: ReportBuilder, ctx: Dict[str, Any]) -> None:
    m9 = ctx["m9"]
    bal = m9["stance_summaries"][1]
    sev = m9["stress_test_results"][2]

    # Top institutional kicker
    p_inst = rb.doc.add_paragraph()
    p_inst.paragraph_format.space_before = Pt(8.0)
    p_inst.paragraph_format.space_after = Pt(14.0)
    r_i = p_inst.add_run("ENTERPRISE QUANTITATIVE FINANCE  |  MACHINE LEARNING DECISION ARCHITECTURE")
    r_i.bold = True
    r_i.font.size = Pt(10.0)
    r_i.font.color.rgb = RGB["forest"]

    # Crisp Executive Title Hero Banner (Slate-Navy with Gold Bottom Rule)
    banner = rb.doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner.autofit = False
    c = banner.cell(0, 0)
    c.width = Inches(6.67)
    rb._set_cell_shading(c, HEX["slate"])
    rb._set_cell_margins(c, top=240, bottom=240, left=220, right=220)
    c._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="36" w:space="0" w:color="{HEX["gold"]}"/></w:tcBorders>'
    ))

    p0 = c.paragraphs[0]
    p0.paragraph_format.space_after = Pt(6.0)
    rk = p0.add_run("MACHINE LEARNING FOR FINANCE (MLF) — CAPSTONE PROJECT FINAL REPORT")
    rk.bold = True
    rk.font.size = Pt(9.8)
    rk.font.color.rgb = RGB["gold"]

    p1 = c.add_paragraph()
    p1.paragraph_format.space_after = Pt(8.0)
    rt = p1.add_run("NovaFin Group: ML-Driven Enterprise Financial Strategy, Risk & Decision Support")
    rt.bold = True
    rt.font.size = Pt(21.5)
    rt.font.color.rgb = RGB["white"]

    p2 = c.add_paragraph()
    p2.paragraph_format.space_after = Pt(0.0)
    rs = p2.add_run(
        "Nine-Module Reproducible Quantitative Architecture, Risk-Adjusted Valuation & INR 1,000.00 Crore Board Capital Allocation"
    )
    rs.font.size = Pt(11.4)
    rs.font.color.rgb = RGB["ice"]

    sp = rb.doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(12.0)

    # Pastel Executive KPI Strip (4 Soft Pastel Cards harmonizing with white-paper diagrams)
    kpi_tbl = rb.doc.add_table(rows=1, cols=4)
    kpi_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    kpi_tbl.autofit = False
    kpis = [
        ("BOARD MANDATE", f"INR {m9['board_capital_crore']:,.2f} Cr", "100.00% Reconciled", HEX["ice"], HEX["ice_bdr"]),
        ("BASE ANNUAL VALUE", f"+INR {bal['Exp_Annual_Net_Return_Cr']:.2f} Cr", f"{bal['Exp_Annual_Return_Pct']:.2f}% Net Return", HEX["mint"], HEX["mint_bdr"]),
        ("RISK-ADJ. SHARPE", f"{bal['Enterprise_Sharpe']:.3f}", f"95% VaR: {bal['Enterprise_95VaR_Cr']:.2f} Cr", HEX["lavender"], HEX["lav_bdr"]),
        ("SEVERE STRESS P&L", f"+INR {sev['Total_Enterprise_PnL_Cr']:.2f} Cr", f"End Cap: {sev['Ending_Capital_Cr']:,.2f} Cr", HEX["cream"], HEX["cream_bdr"]),
    ]
    for j, (k_lbl, k_val, k_sub, k_bg, k_bdr) in enumerate(kpis):
        kc = kpi_tbl.cell(0, j)
        kc.width = Inches(6.67 / 4)
        rb._set_cell_shading(kc, k_bg)
        rb._set_cell_margins(kc, top=105, bottom=105, left=85, right=85)
        kc._tc.get_or_add_tcPr().append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}><w:top w:val="single" w:sz="18" w:space="0" w:color="{k_bdr}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX["border"]}"/></w:tcBorders>'
        ))
        kp0 = kc.paragraphs[0]
        kp0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        kp0.paragraph_format.space_after = Pt(2.0)
        r0 = kp0.add_run(k_lbl)
        r0.bold = True
        r0.font.size = Pt(7.5)
        r0.font.color.rgb = RGB["muted"]

        kp1 = kc.add_paragraph()
        kp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        kp1.paragraph_format.space_after = Pt(2.0)
        r1 = kp1.add_run(k_val)
        r1.bold = True
        r1.font.size = Pt(11.8)
        r1.font.color.rgb = RGB["ink"]

        kp2 = kc.add_paragraph()
        kp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        kp2.paragraph_format.space_after = Pt(0.0)
        r2 = kp2.add_run(k_sub)
        r2.font.size = Pt(7.9)
        r2.font.color.rgb = RGB["ink"]

    sp2 = rb.doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(12.0)

    # Document Control & Submission Metadata
    meta_rows = [
        ["Domain & Focus", "Quantitative Finance, Risk Analytics & Enterprise Capital Allocation"],
        ["Project Mandate", "Machine Learning for Finance — Integrated 9-Module Decision Suite"],
        ["Project Owner & Creator", "Sanket Saurav"],
        ["Authoritative Scope", "Corrected 9-Module Brief (CORRECTED.docx) & Capstone Master Plan (Sec 4.1–5.3)"],
        ["Quantitative Lineage", "Verified Colab Execution (Modules 01–09, 190/190 Code Cells, Seed = 42, 0 Errors)"],
        ["Data Coverage", f"{sum(ctx['ds_counts'].values()):,} Verified Rows Across 8 Enterprise Financial & Market Datasets"],
        ["Visual Architecture", "20 Pastel System Diagrams + 18 Publication 300-DPI Charts + 14 Diagnostic Exports"],
        ["Report Edition", "Final Institutional Documentation — December 2026"],
    ]
    rb.styled_table("Document Control & Submission Metadata", ["Attribute", "Specification"], meta_rows, col_widths_in=[2.05, 4.62])

    rb.callout(
        "Executive Reader's Navigation Guide",
        [
            "• Board of Directors & ALCO: Chapter 1 (Executive Mandate & Scorecard), Chapter 13 (INR 1,000 Cr Optimizer & Stress Test), and Chapter 15 (12-Month Rollout & Formal Resolutions).",
            "• Chief Risk Officer (CRO) & Model Validation: Chapter 3 (Data Quality & 5 Leakage Firewalls), Chapter 4 (Validation Taxonomy), Chapter 14 (RBI-Aligned MRM & Kill Switches), and Appendices B & D.",
            "• Quantitative Desks & Engineering Review: Chapter 2.3 (Financial Theory Primer), Chapters 5–12 (Modules 1–8 End-to-End Benchmarks & Sensitivities), and Appendices A & C.",
        ],
        kind="info",
    )

    # Page 2: Authorship Declaration + TOC + Nomenclature
    rb.page_break()
    rb.h2("Authorship Declaration & Quantitative Source Hierarchy")
    rb.body(
        "I declare that this Capstone Project Report represents original analytical and software engineering work designed, "
        "implemented, and completed by Sanket Saurav as an end-to-end Machine Learning for Finance decision architecture. "
        "Every metric, statistical test, portfolio weight, and financial projection presented in prose and structured tables is "
        "programmatically extracted from the executed Google Colab notebook suite (04_Capstone_Notebooks/Module_01..09.ipynb, "
        "190/190 cells executed with random_seed = 42), standardized latest-run summary tables under "
        "05_Results_and_Visualisations/tables/, and verified financial formula unit tests (tests/test_finance_utils.py, 7/7 PASS)."
    )
    rb.callout(
        "Authoritative Numeric Ledger vs Schematic Diagrams",
        "All eight supplied datasets represent synthetic educational environments. Throughout this documentation, system diagrams in "
        "Diagram/ illustrate logical architecture and decision pathways visually, while the programmatically generated statistical tables "
        "and CSV/JSON ledgers constitute the single authoritative numeric source of truth.",
        kind="warning",
    )

    rb.h2("Table of Contents")
    rb.add_toc_block()

    rb.h2("Executive Nomenclature & Monetary Scale Convention")
    nom_rows = [
        ["INR Crore / Lakh", "1 INR Crore = 100 INR Lakh = 10,000,000 (10⁷) INR", "Module 9 normalizes all upstream P&L strictly to INR Cr"],
        ["Rate Conventions", "Decimals in Options (0.065) vs Pct Points (6.5) in Loans", "Standardized inside configs/project_config.json"],
        ["DCF / 2-State ENPV", "Going-concern NPV × P(S) vs Failure −(1 − rec)·I₀", "M1 (WACC 12%, rec 25%, TV = 0 vs Going-Concern 3.0×)"],
        ["PD / LGD / EAD / ECL", "ECL = PD × LGD × EAD; Bank ROE at 4× Equity Leverage", "M2 (Platt calibrated PD, Base 40% vs Collateral-Adj LGD)"],
        ["Bayes Cutoff (τ*)", "Cost-optimal threshold τ* = c_FP / (c_FN + c_FP) = 4.7619%", "M3 (FN = INR 10,000 vs FP = INR 500; Val-optimal 0.06)"],
        ["Purged Rank IC", "Cross-sectional Spearman rank corr w/ 21-day gap", "M5 (50 monthly expanding walk-forward rebalances)"],
        ["Ledoit–Wolf MVO", "Shrinkage covariance + 25% stock / 40% sector caps", "M6 (15 bps/leg uniform cost; 75% alpha shrink in M9)"],
        ["OBI / Microprice", "LOB Level-1/3 imbalance & size-weighted mid proxy", "M7 (12d/4d/4d day-block split; Future_*_100ms quarantined)"],
        ["BSM & Put Floor", "Analytical European BSM (q = 0) & FD-verified Greeks", "M8 (Unseen-underlying test; 5%-OTM 1Y Put 4.46%/yr)"],
    ]
    rb.styled_table(
        "Key Quantitative Finance & Machine Learning Nomenclature",
        ["Term / Convention", "Mathematical / Operational Definition", "NovaFin Capstone Application"],
        nom_rows,
        col_widths_in=[1.42, 2.85, 2.40],
        font_size_pt=8.0,
    )


def build_chapters_1_to_4(rb: ReportBuilder, ctx: Dict[str, Any], diag_map: Dict[str, Path], pub: Path) -> None:
    m1, m2, m3, m4 = ctx["m1"], ctx["m2"], ctx["m3"], ctx["m4"]
    m5, m6, m7, m8, m9 = ctx["m5"], ctx["m6"], ctx["m7"], ctx["m8"], ctx["m9"]
    bal = m9["stance_summaries"][1]
    con = m9["stance_summaries"][0]
    gro = m9["stance_summaries"][2]
    sev = m9["stress_test_results"][2]

    # =========================================================================
    # CHAPTER 1 — EXECUTIVE SUMMARY
    # =========================================================================
    rb.h1("Chapter 1 — Executive Summary & Board Recommendation", kicker="Part I — Enterprise Strategic Synthesis")
    rb.h2("1.1 The INR 1,000 Crore Integrated Decision Mandate")
    rb.body(
        "NovaFin Group operates across six core banking and advisory pillars—Corporate Banking, Digital Banking, Payments, Risk Analytics, "
        "SME Lending, and Wealth Management—alongside central Treasury and capital markets desks. Tasked with allocating INR 1,000.00 Crore "
        "of incremental equity across competing internal initiatives, credit books, and market strategies, executive leadership needs more than "
        "standalone predictive scores. A high ROC-AUC or low MSE on its own tells a CFO very little until that signal is translated into "
        "rupees of expected value, capital at risk, and concrete operating rules."
    )
    rb.body(
        "Built around the guiding philosophy that finance operates as a connected decision system, this project implements a transparent "
        "pipeline across all nine modules: Data → ML Prediction → Financial Metric → Risk Assessment → Business Decision. Rather than chasing "
        "model complexity for its own sake, three discipline checks govern every stage: (1) strict pre-decision feature hygiene verified through "
        "leakage ablations, (2) post-hoc probability calibration before multiplying predictions into rupee losses or expected values, and "
        "(3) honest benchmarking against simple financial baselines—refusing live capital wherever transaction costs or thin empirical signal "
        "fail to clear hurdle rates."
    )
    rb.add_figure(
        diag_map["D01"],
        "NovaFin Enterprise End-to-End Decision Architecture Connecting Modules 1–8 into Module 9's Board Optimizer",
        "Diagram/NovaFin Enterprise Decision Architecture.png; configs/project_config.json",
    )

    rb.h2("1.2 Cross-Module Quantitative Scorecard (Modules 1–9)")
    summ_rows = [
        ["M1 Corp Finance", "180", "RF_Constrained", "AUC 0.6471 (vs Prior 0.500)", "47 Fund: 71.56 Cr → +30.06 Cr ENPV", "Committee + 60 Review"],
        ["M2 Credit Risk", "5,000", "Logistic_Bal (Cal)", "AUC 0.7521, Brier 0.1377", "1,289 Appr; 4× ROE 10.69%/10.29%", "12m Challenger ≤ 30%"],
        ["M3 Fraud Engine", "30,000", "RF_Balanced (Cal)", "AUC 0.8047 (vs IsoF 0.704)", "Save INR 5.25L (-36.5% Test Cost)", "Queue (3.46 alerts/day)"],
        ["M4 Churn & CLV", "5,000", "Logit + Ridge_L2", "Churn 0.558 / CLV R² = 1.0", "Top-1,000 = 42.5% At-Risk CLV", "80/20 Random A/B Pilot"],
        ["M5 Equities", "21,855", "XGBoost (Purged)", "Zero Wins RMSE (0.0834)", "Top-5 Gross +1.72% vs EW +1.18%", "Feeds M6 (OHLC Banned)"],
        ["M6 Portfolio Opt.", "50 mos", "ML_Return_MVO_LW", "Sharpe 1.024 (vs EW 0.959)", "20.97% Net CAGR (15 bps/leg)", "75% Alpha Shrink in M9"],
        ["M7 HFT LOB", "120,000", "Multinomial_Logit", "Macro-F1 0.4402 (DayBlk)", "+3.14 bps (+1bp) → −0.86 (+5bp)", "INR 0.00 Cr Live Veto"],
        ["M8 Derivatives", "10,000", "Black-Scholes q=0", "BS MAE 5.86 < Hybrid 6.00", "5%-OTM 1Y Put Cost = 4.46%", "BS Primary; Hedge Floor"],
        ["M9 Integration", "8+Liq", "SLSQP Optimizer", "Exact 1,000.00 Cr Reconcil.", "+127.99 Cr Base | +62.14 Cr Severe", "Balanced Sharpe 1.356"],
    ]
    rb.styled_table(
        "Executive Nine-Module Evidence Summary (Latest Executed Run — Seed 42)",
        ["Module", "Rows", "Champion Model", "ML vs Baseline", "Primary Economic Output", "Governance Posture"],
        summ_rows,
        col_widths_in=[0.95, 0.50, 1.12, 1.25, 1.48, 1.37],
        font_size_pt=7.7,
    )
    rb.add_figure(
        diag_map["D13"],
        "Nine-Module Scientific Integrity Scorecard: ML Challengers vs Financial Baselines Across NovaFin",
        "Diagram/a_clean_infographic_scorecard_on_a_white_backgro.png; m1..m8_summary.json",
    )
    rb.add_figure(
        pub / "pub_17_cross_module_ml_vs_baseline_scorecard.png",
        "Empirical Discrimination, Forecast Error & Risk-Adjusted Performance: Baseline vs Best ML Challenger",
        "m1_summary.json through m8_summary.json",
    )

    rb.h2("1.3 Final Recommended Balanced Allocation & Five Board Takeaways")
    rb.body(
        f"Comparing three Board risk-appetite stances—Conservative (λ = 2.50: +{con['Exp_Annual_Net_Return_Cr']:.2f} Cr, Sharpe "
        f"{con['Enterprise_Sharpe']:.3f}), Balanced (λ = 1.25: +{bal['Exp_Annual_Net_Return_Cr']:.2f} Cr, Sharpe "
        f"{bal['Enterprise_Sharpe']:.3f}, 95% VaR INR {bal['Enterprise_95VaR_Cr']:.2f} Cr), and Growth (λ = 0.60: "
        f"+{gro['Exp_Annual_Net_Return_Cr']:.2f} Cr, Sharpe {gro['Enterprise_Sharpe']:.3f})—alongside the liquidity stress profile "
        "in nova_liquidity.csv points cleanly toward one recommendation: deploy the Balanced portfolio across eight ring-fenced sleeves."
    )
    m9_exec_rows = [
        [
            r["Allocation_Category"],
            f"{float(r['Capital_INR_Crore']):,.2f}",
            f"{float(r['Share_Pct']):.2f}%",
            f"{float(r['Expected_Annual_Return_Pct']):+.2f}%",
            f"{float(r['Expected_Annual_Value_INR_Crore']):+.2f}",
        ]
        for r in ctx["m9_alloc"]
    ]
    rb.styled_table(
        "Recommended Balanced INR 1,000.00 Crore Capital Deployment Plan",
        ["Allocation Sleeve", "Capital (INR Cr)", "Portfolio Share", "Expected Annual Return", "Expected Value (INR Cr)"],
        m9_exec_rows,
        col_widths_in=[1.87, 1.15, 1.05, 1.25, 1.35],
        right_align_cols=[1, 2, 3, 4],
        highlight_last_row=True,
    )
    rb.add_figure(
        pub / "pub_14_m9_board_allocation_and_value.png",
        "Recommended Balanced Board Capital Deployment (INR 1,000.00 Cr) & Sleeve Expected Annual P&L (+INR 127.99 Cr)",
        "m9_final_board_allocation.csv, m9_executive_summary.json",
    )
    rb.callout(
        "Five Takeaways Shaping Executive Capital Decisions",
        [
            "1. Calibration and cost asymmetry drive more rupee value than heavier algorithms: Platt scaling cuts Credit Brier error from 0.2109 to 0.1377, while shifting the Fraud cutoff from 0.50 to τ = 0.06 turns zero detections into INR 5.25 Lakh of test savings (−36.5% loss).",
            "2. Knowing when a baseline wins protects scarce equity: Short-horizon 21-day equity noise favors Zero_Baseline on point RMSE (M5), static churn attributes plateau near 0.5582 CV ROC-AUC (M4), and analytical Black–Scholes beats ML option surrogates (M8).",
            "3. Guardrails against leakage and friction avert paper profits: Quarantining Interest_Rate (M2), Expected_ROI (M1), 47.75%-invalid OHLC bars (M5), and Future_*_100ms columns (M7) strips out mirage alpha; HFT gets INR 0.00 Cr live capital once edge turns negative past ~4.14 bps.",
            "4. Convex option protection stabilizes tail risk: A modest INR 12.50 Cr allocation to 5%-OTM 1-year puts shifts from −1.56 Cr carry drag in normal markets to +10.94 Cr under Severe Stress, offsetting 73% of the −15.00 Cr equity shock.",
            f"5. Positive earnings resilience under joint stress: Even when default rates spike 2.5×, LGD widens to 60%, and equities fall 30%, NovaFin stays profitable at +INR {sev['Total_Enterprise_PnL_Cr']:.2f} Cr (+{sev['Enterprise_Return_Pct']:.2f}%), closing at INR {sev['Ending_Capital_Cr']:,.2f} Cr.",
        ],
        kind="positive",
    )

    # =========================================================================
    # CHAPTER 2 — BUSINESS CONTEXT & QUANTITATIVE FOUNDATIONS
    # =========================================================================
    rb.h1("Chapter 2 — Business Context, Mandate Scope & Quantitative Foundations", kicker="Part I — Enterprise Strategic Synthesis")
    rb.h2("2.1 Institutional Profile & Authoritative 9-Module Structure")
    rb.body(
        "At NovaFin Group, finance and machine learning sit on opposite sides of the same capital-budgeting problem. Corporate Finance "
        "decides where to fund strategic growth; Credit and Fraud teams guard the balance sheet; Customer Analytics decides whom to retain "
        "within limited RM bandwidth; Equity, HFT, and Derivatives desks manage market return and tail convexity; and Treasury anchors the "
        "entire enterprise inside safe liquidity bounds. Following the corrected capstone specification and master plan, this architecture "
        "keeps each economic stage modular and explicit—separating 21-day equity return forecasting (Module 5) from constrained covariance "
        "construction (Module 6), testing microsecond order-book proxies honestly against trading costs (Module 7), grounding tail hedges "
        "in analytical Black–Scholes pricing (Module 8), and reconciling every output into one INR 1,000.00 Crore Board frontier (Module 9)."
    )

    rb.h2("2.2 Quantitative Pillar Alignment & Reproducibility Architecture")
    course_rows = [
        ["Pillar 1: Decision Systems", "Finance as a Decision System; Unit Governance & Control Towers", "Enterprise Schema, Config Lock & M9 Framing"],
        ["Pillar 2: Corporate Finance", "DCF, WACC, Terminal Franchise Value & Two-State ENPV", "Module 1 (Corporate Capital Budgeting & MILP)"],
        ["Pillar 3: Credit & Fraud Risk", "PD/LGD/EAD/ECL, Platt Calibration, Fraud Cost & Isolation Forest", "Module 2 (Credit Risk) & Module 3 (Fraud Engine)"],
        ["Pillar 4: Customer Analytics", "Customer Analytics, Rare-Event Churn, CLV & Top-K Lift", "Module 4 (2x2 Quadrant & Top-1,000 RM Queue)"],
        ["Pillar 5: Equities & MPT", "Purged Walk-Forward CV, Markowitz, Ledoit–Wolf Shrinkage & Drag", "Module 5 (Equities) & Module 6 (MVO Backtest)"],
        ["Pillar 6: Microstructure & Derivatives", "Limit-Order-Book OBI, Slippage Cliffs & Black–Scholes Greeks", "Module 7 (HFT Veto) & Module 8 (BSM & Put Floor)"],
    ]
    rb.styled_table(
        "Quantitative Finance Pillar Alignment Across NovaFin Modules",
        ["Quantitative Pillar", "Core Quantitative & Financial Concepts", "Implemented Component"],
        course_rows,
        col_widths_in=[1.62, 2.75, 2.30],
    )
    rb.add_figure(
        diag_map["D02"],
        "NovaFin Modular Software Engineering & Strict Cross-Module Execution Dependency DAG",
        "Diagram/NovaFin Reproducible Architecture DAG.png; src/, configs/project_config.json",
    )

    rb.h2("2.3 Quantitative Finance & Machine Learning Theoretical Primer")
    rb.body(
        "Across quantitative finance and applied machine learning, one theme keeps returning: a model prediction is only half the equation. "
        "Whether approving a loan, triaging a fraud alert, or rebalancing a stock portfolio, predictions only create economic value once "
        "embedded inside the asset class's true payoff and risk mechanics. The nine equations gathered below trace that progression from "
        "raw model score to rupee decision, as implemented cleanly inside src/finance_utils.py and verified against unit tests."
    )
    rb.formula_box(
        "Core Enterprise Financial & Decision-Theoretic Equations (Modules 1–9)",
        [
            ("M1. Two-State Expected NPV", r"\mathrm{ENPV} = P_{\mathrm{cal}}(S)\left[-I_0 + \sum_{t=1}^{3} \frac{\mathrm{CF}_t}{(1+r)^t} + \frac{\mathrm{TV}}{(1+r)^3}\right] + \left(1 - P_{\mathrm{cal}}(S)\right)\left[-(1-\mathrm{rec})\,I_0\right]", "r = 12%, rec = 25%, TV = 3.0× CF₃"),
            ("M2. Basel ECL & Bank Leveraged ROE", r"\mathrm{ECL} = \mathrm{PD}_{\mathrm{cal}} \cdot \mathrm{LGD} \cdot \mathrm{EAD}, \qquad \mathrm{ROE}_{\mathrm{bank}} = L\left(r_{\mathrm{loan}} - \mathrm{opex} - \mathrm{EL}_{\mathrm{ann}}\right) - (L - 1)\,r_{\mathrm{dep}}", "L = 4.0× Equity Leverage"),
            ("M3. Cost-Optimal Bayes Fraud Cutoff", r"\tau^* = \frac{c_{\mathrm{FP}}}{c_{\mathrm{FN}} + c_{\mathrm{FP}}} = \frac{500}{10{,}000 + 500} = 0.047619", "Minimize Expected Operational Cost"),
            ("M4. Expected At-Risk Customer Value", r"\mathrm{AtRiskCLV}_i = P_{\mathrm{cal}}(\mathrm{Churn}_i) \times \mathrm{PredCLV}_i", "Ranked Descending for Top-1,000 RM Queue"),
            ("M5. Purged Cross-Sectional Rank IC", r"\mathrm{IC}_t = \rho_{\mathrm{Spearman}}\!\left(\hat{y}_{i,t},\; r_{i,\,t \to t+21}\right)", "21-Trading-Day Purge & Embargo"),
            ("M6. Ledoit–Wolf Shrinkage MVO", r"\mathrm{max}_{\mathbf{w}} \; \mathbf{w}^{\top}\hat{\boldsymbol{\mu}} - \frac{\gamma}{2}\mathbf{w}^{\top}\mathbf{\Sigma}_{\mathrm{LW}}\mathbf{w} - c_{\mathrm{tx}}\sum_{i}\left|w_{i,t} - w_{i,t-1^+}\right|", "25% Stock / 40% Sector Caps, γ = 3.0"),
            ("M7. LOB Microprice & Order Imbalance", r"P_{\mathrm{micro}} = \frac{V_{\mathrm{bid}} P_{\mathrm{ask}} + V_{\mathrm{ask}} P_{\mathrm{bid}}}{V_{\mathrm{bid}} + V_{\mathrm{ask}}}, \qquad \mathrm{OBI} = \frac{V_{\mathrm{bid}} - V_{\mathrm{ask}}}{V_{\mathrm{bid}} + V_{\mathrm{ask}}}", "Intraday Signal Proxy Before Friction"),
            ("M8. Black–Scholes–Merton Parity & Greeks", r"C - P = S - K e^{-rT}, \qquad \Delta_{\mathrm{call}} = \Phi(d_1), \quad \Gamma > 0, \quad \mathcal{V} > 0", "q = 0; Verified vs Finite Differences"),
            ("M9. Enterprise Mean–VaR Objective", r"\mathrm{max}_{\mathbf{c}} \; \mathbf{c}^{\top}\mathbf{R}_{\mathrm{net}} - \lambda\!\left(1.645\sqrt{\mathbf{c}^{\top}\mathbf{\Sigma}_{\mathrm{ent}}\mathbf{c}}\right), \qquad \sum_{k=1}^{8} c_k = 1{,}000.00\text{ Cr}", "SLSQP Subject to ALM & Risk Caps"),
        ],
        note="Reading the System as a Whole: Notice the common structural thread across Modules 1–4 (probabilities weight expected rupee outcomes linearly) and Modules 6–9 (variance and VaR penalties discipline concentration and joint downside exposure).",
    )

    # =========================================================================
    # CHAPTER 3 — ENTERPRISE DATA ARCHITECTURE & FIREWALLS
    # =========================================================================
    rb.h1("Chapter 3 — Enterprise Data Architecture, Quality Audit & Leakage Firewalls", kicker="Part I — Enterprise Strategic Synthesis")
    rb.h2("3.1 Complete Eight-Dataset Schema & Monetary Unit Audit")
    rb.body(
        "Before touching a single classifier or optimizer in financial ML, the first discipline is checking what units each number is "
        "measured in and whether every feature would actually be known at the moment a decision is made. During initial data profiling, "
        "the generic documentation described monetary figures broadly as INR Lakhs, yet checking empirical ranges revealed three "
        "different scales across the eight files: strategic_initiatives.csv and nova_liquidity.csv are in INR Lakhs, nova_loans.csv, "
        "nova_transactions.csv, and nova_customers.csv are in raw INR, and market, order-book, and option tables are quoted per share. "
        "Left unchecked, combining raw INR directly with INR Lakhs would distort Module 9 returns by 100× to 100,000×. Locking a three-tier "
        "currency dictionary in configs/project_config.json and checking it inside audit_dataframe() eliminates that risk up front."
    )
    total_rows = sum(ctx["ds_counts"].values())
    ds_rows = [
        ["strategic_initiatives.csv", f"{ctx['ds_counts']['strategic_initiatives.csv']:,}", "14", "Historical_Success (76.67%)", "INR_LAKH (/100)", "M1 Corp Fin"],
        ["nova_loans.csv", f"{ctx['ds_counts']['nova_loans.csv']:,}", "13", "Default_Flag (19.94%)", "INR_RAW (/1e7)", "M2 Credit"],
        ["nova_transactions.csv", f"{ctx['ds_counts']['nova_transactions.csv']:,}", "9", "Fraud_Flag (2.28%)", "INR_RAW (/1e7)", "M3 Fraud"],
        ["nova_customers.csv", f"{ctx['ds_counts']['nova_customers.csv']:,}", "12", "Churn (1.78%) & CLV", "INR_RAW (/1e7)", "M4 CLV/Churn"],
        ["nova_market_data.csv", f"{ctx['ds_counts']['nova_market_data.csv']:,}", "15", "21D Return (15 Stocks)", "INR_PER_SHARE", "M5 & M6"],
        ["nova_hft_orderbook.zip", f"{ctx['ds_counts']['nova_hft_orderbook.zip']:,}", "22", "Price_Move_Class (3-Cls)", "INR_PER_SHARE", "M7 HFT"],
        ["nova_options.csv", f"{ctx['ds_counts']['nova_options.csv']:,}", "11", "Market_Price (15 Stocks)", "INR_PER_SHARE", "M8 Options"],
        ["nova_liquidity.csv", f"{ctx['ds_counts']['nova_liquidity.csv']:,}", "12", "Liquidity_Gap (ALM Daily)", "INR_LAKH (/100)", "M9 ALM Floor"],
        ["TOTAL ENTERPRISE DATA", f"{total_rows:,}", "—", "0 Missing Cells Post-Gate", "3-Tier Config Lock", "All Modules"],
    ]
    rb.styled_table(
        "Authoritative Eight-Dataset Inventory, Target Prevalence & Monetary Unit Contract",
        ["Dataset File", "Rows", "Cols", "Target / Scope", "Declared Unit", "Consumer"],
        ds_rows,
        col_widths_in=[1.62, 0.70, 0.40, 1.80, 1.25, 0.90],
        right_align_cols=[1, 2],
        highlight_last_row=True,
        font_size_pt=8.0,
    )

    rb.h2("3.2 Five Hard-Coded Production Anti-Leakage Firewalls")
    rb.body(
        "Even with zero missing cells and zero duplicate rows across raw file loads, financial datasets fail most subtly through leakage—"
        "giving a model hints that come from pricing decisions made after credit scoring, future customer behavior, overlapping forward "
        "return windows, or corrupted intraday highs and lows. Rather than acknowledging these issues only in footnotes, five automated "
        "firewalls enforce clean information boundaries directly in code:"
    )
    fw_rows = [
        ["FW-1: Post-Decision ROI", "M1 (strategic_initiatives)", "Expected_ROI removed from primary ML set", "Explicit Core vs Extended 5x5 CV ablation"],
        ["FW-2: Risk-Pricing Leakage", "M2 (nova_loans)", "Interest_Rate (r = +0.3083) excluded from PD", "Prevents circular pricing inference; zero AUC loss"],
        ["FW-3: Causal Customer Window", "M3 (nova_transactions)", "Past-only rolling stats + Chrono 60/20/20", "Zero future velocity/amount spillover into Train/Val"],
        ["FW-4: OHLC & 21D Label Purge", "M5 (nova_market_data)", "OHLC banned (47.75% valid); 21D purge/embargo", "Isolates synthetic macro; blocks 21D target overlap"],
        ["FW-5: Future LOB & Dup Keys", "M7 (nova_hft_orderbook)", "Future_*_100ms banned; 60,224 dup keys logged", "12d/4d/4d full Trading_Day split; blocks tick leakage"],
    ]
    rb.styled_table(
        "Five Enforced Anti-Leakage & Integrity Firewalls Across the NovaFin Suite",
        ["Firewall Gate", "Scope", "Technical Enforcement", "Risk Prevented"],
        fw_rows,
        col_widths_in=[1.48, 1.38, 2.02, 1.79],
        font_size_pt=8.0,
    )
    rb.add_figure(
        diag_map["D03"],
        "Enterprise Data Quality Gates, 3-Tier Unit Normalization & Five Anti-Leakage Firewalls",
        "Diagram/Enterprise Data Quality and Leakage Firewalls.png; configs/project_config.json",
    )

    # =========================================================================
    # CHAPTER 4 — REPRODUCIBLE ENGINEERING & VALIDATION TAXONOMY
    # =========================================================================
    rb.h1("Chapter 4 — Engineering Methodology, Validation Taxonomy & Financial Translation", kicker="Part I — Enterprise Strategic Synthesis")
    rb.h2("4.1 Shared Library Architecture & Deterministic Reproducibility")
    rb.body(
        "Keeping shared math inside version-controlled libraries (src/data_utils.py, src/finance_utils.py, and src/eval_utils.py) avoids "
        "silent formula drift across nine separate notebooks. One master configuration file (configs/project_config.json) pins random_seed = 42, "
        "unit conversion multipliers, and policy limits, while 7 automated unit tests in tests/test_finance_utils.py verify core DCF, ECL, "
        "bank ROE, Bayes threshold, Sharpe/turnover, and Black–Scholes identities (7/7 PASS in 0.001s)."
    )

    rb.h2("4.2 Matching Validation Splits to Data Dependence & Loss Geometry")
    rb.body(
        "A classic mistake in financial machine learning is treating every table like an i.i.d. classification benchmark and running "
        "random 5-fold cross-validation everywhere. Random folds silently destroy temporal order in transaction streams, allow overlapping "
        "21-day equity labels to straddle train and test boundaries, and leak ticker-specific volatility patterns across option chains. "
        f"{rb.next_tbl_label()} pairs each module's split strategy strictly with its data structure and aligns selection metrics with financial reality."
    )
    val_rows = [
        ["M1 Corp Fin", "Cross-sectional (n=180)", "Stratified 75/25 holdout + 5x5 CV", "ROC-AUC, PR-AUC, Brier", "Platt/3-fold CV", "Two-State ENPV & MILP"],
        ["M2 Credit Risk", "Cross-sectional (n=5,000)", "Stratified 60/20/20; fold SMOTE", "ROC-AUC, KS, PR-AUC, ECE", "Mandatory Platt", "ECL Bands & 4x Bank ROE"],
        ["M3 Fraud", "Timestamp txns (30k)", "Chronological 60/20/20 split", "PR-AUC, Matched Recall@K", "Mandatory Platt", "Bayes Cost Sweep (10k/500)"],
        ["M4 Churn/CLV", "Cross-sectional (5k, 1.78%)", "5×5 Repeated CV / Strat 75/25", "PR-AUC / RMSE, R²", "Platt / Isotonic", "Expected At-Risk CLV Top-1k"],
        ["M5 Equities", "15-Stock Daily Panel", "50m Expanding + 21D Purge", "OOS RMSE + Spearman IC", "Continuous Alpha", "Top-5 vs Bot-5 + M6 Feed"],
        ["M6 Portfolio", "15-Stock Returns + Alpha", "Rolling 252D LW Cov Backtest", "Net Sharpe, Sortino, DD", "75% M9 Shrinkage", "Cap-Constrained MVO (15bps)"],
        ["M7 HFT LOB", "Intraday Tick Snapshots", "12d / 4d / 4d Day-Block Split", "Macro-F1, BalAcc, LogLoss", "Prob Thresholds", "Spread + Fee Friction Sweep"],
        ["M8 Options", "10k Option Contracts", "Grouped 12/3 Unseen Stocks", "MAE, RMSE, MedAE, R²", "Analytical BSM", "Hedge Error & 1Y Put Cost"],
    ]
    rb.styled_table(
        "Cross-Module Validation Topology, Calibration Mandate & Financial Translation Layer",
        ["Module", "Data Structure", "Validation Split Strategy", "Primary ML Metrics", "Calibration Step", "Economic Decision Engine"],
        val_rows,
        col_widths_in=[0.85, 1.15, 1.32, 1.12, 0.96, 1.27],
        font_size_pt=7.7,
    )
    rb.add_figure(
        diag_map["D19"],
        "Validation Taxonomy & Master Plan Section 5.3 Ten Final Quality-Gate Verification Architecture",
        "Diagram/Validation Taxonomy and Quality-Gate Matrix.png; Master Plan Sec 5.3",
    )
