"""Chapters 5–10 (Modules 1–6 Deep-Dive Analysis) for the NovaFin Group MLF Capstone Final Report."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from report_styles import HEX, ReportBuilder


def build_chapters_5_to_10(
    rb: ReportBuilder,
    ctx: Dict[str, Any],
    diag_map: Dict[str, Path],
    pub: Path,
    fig_nb: Path,
) -> None:
    m1, m2, m3, m4 = ctx["m1"], ctx["m2"], ctx["m3"], ctx["m4"]
    m5, m6 = ctx["m5"], ctx["m6"]

    # =========================================================================
    # CHAPTER 5 — MODULE 1: CORPORATE FINANCE & STRATEGIC CAPITAL ALLOCATION
    # =========================================================================
    rb.h1("Chapter 5 — Module 1: Corporate Finance & Strategic Capital Allocation", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("5.1 Business Mandate, Exploratory Findings & Leakage Ablation")
    rb.body(
        f"Corporate capital budgeting asks a practical CFO question: out of {m1['dataset_rows']} competing project proposals spanning "
        "NovaFin's six business units (strategic_initiatives.csv, measured in INR_LAKH / 100), which ones genuinely deserve scarce equity? "
        "Historically, 76.67% of approved projects succeeded (138 successes, 42 failures; zero missing cells). Simple univariate checks show "
        "that individual numbers rarely tell the whole story on their own: Expected_ROI carries the highest Pearson correlation with "
        "Historical_Success (+0.1212), followed by Business_Growth (+0.0884), Initial_Investment (+0.0103), Interest_Rate (−0.0203), "
        "GDP_Growth (−0.0309), and Competition_Index (−0.0653). Inside the logistic log-odds regression, Low Risk_Rating lifts success odds "
        "strongly (+1.0285 log-odds, or 2.80× odds ratio), with Digital Banking (+0.5666), SME Lending (+0.4994), and Risk Analytics (+0.4962) "
        "performing steadily ahead of legacy Corporate Banking."
    )
    rb.body(
        "From a governance standpoint, Expected_ROI cannot enter a live screening model blindly because project sponsors often tune forecast "
        "ROI to clear hurdle committees. Testing Core pre-decision attributes against an Extended (+Expected_ROI) feature set via Repeated "
        f"Stratified 5×5 Cross-Validation ({rb.next_tbl_label()}) confirms this caution directly in out-of-sample data."
    )
    m1_abl_rows = [
        ["Core (No Expected_ROI)", "Decision_Tree_Shallow", "0.6295 ± 0.1266", "0.8327", "0.6152", "0.2559"],
        ["Core (No Expected_ROI)", "Random_Forest_Constrained", "0.5798 ± 0.1001", "0.8293", "0.5361", "0.2100"],
        ["Core (No Expected_ROI)", "Logistic_Regression_L2", "0.5770 ± 0.1002", "0.8189", "0.5773", "0.2456"],
        ["Core (No Expected_ROI)", "Gradient_Boosting", "0.5643 ± 0.1064", "0.8259", "0.5212", "0.1904"],
        ["Extended (+Expected_ROI)", "Decision_Tree_Shallow", "0.6061 ± 0.1448", "0.8169", "0.6069", "0.2632"],
        ["Extended (+Expected_ROI)", "Logistic_Regression_L2", "0.5849 ± 0.0989", "0.8304", "0.5455", "0.2438"],
        ["Extended (+Expected_ROI)", "Random_Forest_Constrained", "0.5621 ± 0.0877", "0.8234", "0.4993", "0.2091"],
        ["Extended (+Expected_ROI)", "Gradient_Boosting", "0.5379 ± 0.1117", "0.8192", "0.5099", "0.1971"],
    ]
    rb.styled_table(
        "Module 1 Pre-Decision Feature Ablation Across Repeated Stratified 5x5 Cross-Validation",
        ["Feature Regime", "Model", "CV ROC-AUC", "CV PR-AUC", "CV Bal Acc", "CV Brier"],
        m1_abl_rows,
        col_widths_in=[1.62, 1.65, 1.25, 0.72, 0.72, 0.71],
        right_align_cols=[2, 3, 4, 5],
        font_size_pt=8.0,
    )
    rb.body(
        "Leaving out Expected_ROI actually improves out-of-fold discrimination across tree ensembles (Decision Tree rises from 0.6061 to "
        "0.6295; Random Forest from 0.5621 to 0.5798; Gradient Boosting from 0.5379 to 0.5643). Removing noisy sponsor forecasts prevents "
        "overfitting, so all downstream capital scoring excludes Expected_ROI cleanly."
    )
    rb.add_figure(
        diag_map["D04"],
        "Module 1 Corporate Finance Flowchart: Leakage Ablation, Holdout Scoring & Dual-Horizon DCF Policy",
        "Diagram/Module 1 Corporate Finance Flowchart.png; m1_summary.json",
    )

    rb.h2("5.2 Holdout Discrimination vs Calibration & Two-State ENPV Decision Engine")
    m1_m_rows = [
        [r["Model"], f"{r['ROC_AUC']:.4f}", f"{r['PR_AUC']:.4f}", f"{r['KS_Stat']:.4f}", f"{r['F1']:.4f}", f"{r['Brier_Score']:.5f}"]
        for r in m1["holdout_metrics"]
    ]
    rb.styled_table(
        "Module 1 Locked Stratified 25% Holdout Performance (n = 45 Initiatives)",
        ["Model", "ROC-AUC", "PR-AUC", "KS Stat", "F1 Score", "Brier Score"],
        m1_m_rows,
        col_widths_in=[2.27, 0.85, 0.85, 0.85, 0.85, 1.00],
        right_align_cols=[1, 2, 3, 4, 5],
    )
    rb.body(
        "On the locked holdout sample (n = 45), Random_Forest_Constrained achieves the strongest ranking separation (ROC-AUC 0.6471, PR-AUC "
        "0.8686, Gini 0.2941), while Logistic_Regression_Calibrated delivers the lowest Brier probability error (0.18332 vs Prior_Baseline "
        "0.18491 and uncalibrated L2 Logistic 0.24626). With only 42 historical failures across the entire dataset, fold-to-fold CV variance "
        "naturally stays wide (SD 0.10–0.13 ROC-AUC). Rather than automating yes/no approvals on noisy probabilities, uncertain proposals "
        "route straight into a human committee Review bucket."
    )

    rb.h2("5.3 Dual-Horizon DCF, BU Economics, WACC Sensitivity & MILP Verification")
    rb.body(
        "One of the classic corporate finance insights emphasized in class is how truncating cash flows too early penalizes multi-year "
        "platform investments—and why project failure risk should be priced explicitly through Expected NPV rather than artificially padding "
        "WACC. Under a strict three-year cutoff (Terminal Value = 0, WACC = 12%, 25% salvage recovery), just "
        f"{m1['strict_3yr_notv_positive_count']}/180 initiatives ({ctx['m1_raw_npv_pos']}/180 raw NPV, {ctx['m1_enpv_notv_pos']}/180 Two-State "
        "ENPV) turn positive by Month 36. Once continuing going-concern franchise value is recognized (Terminal Value = 3.0× Year-3 Net Cash "
        f"Flow), {ctx['m1_npv_base_pos']}/180 clear zero on raw NPV and {ctx['m1_enpv_base_pos']}/180 generate positive Two-State ENPV. "
        f"Applying clear capital-rationing rules funds {m1['decision_counts']['Fund']} initiatives requiring INR "
        f"{m1['fund_capital_required_crore']:.2f} Cr to unlock +INR {m1['fund_expected_npv_crore']:.2f} Cr in Expected NPV (0.42× ENPV per "
        f"rupee invested), places {m1['decision_counts']['Review']} in committee Review, and rejects {m1['decision_counts']['Reject']}."
    )
    m1_bu_rows = [
        [r["Business_Unit"], r["total_initiatives"], r["fund_count"], r["review_count"], r["reject_count"],
         f"{float(r['fund_capital_crore']):.2f}", f"{float(r['fund_enpv_crore']):.2f}", f"{float(r['fund_enpv_per_rupee']):.2f}x"]
        for r in ctx["m1_bu"]
    ]
    rb.styled_table(
        "Module 1 Business-Unit Capital Rationing Breakdown (Going-Concern 3yr + 3.0x TV)",
        ["Business Unit", "Total", "Fund", "Review", "Reject", "Fund Cap (Cr)", "Fund ENPV (Cr)", "ENPV / INR"],
        m1_bu_rows,
        col_widths_in=[1.42, 0.55, 0.55, 0.62, 0.60, 0.96, 1.02, 0.95],
        right_align_cols=[1, 2, 3, 4, 5, 6, 7],
    )
    rb.body(
        "Sensitivity & Knapsack Check: Across a WACC x Failure-Recovery stress surface (8%–16% WACC; 0%–50% salvage recovery), "
        "aggregate positive 2-State ENPV remains robustly positive, ranging from +INR 18.01 Cr (16% WACC, 0% recovery) through "
        "+INR 31.81 Cr (Base 12% WACC, 25% recovery) up to +INR 53.55 Cr (8% WACC, 50% recovery). Solving an exact Mixed-Integer "
        "Linear Program (MILP) under a INR 100.00 Cr sub-budget selects 67 initiatives utilizing INR 99.43 Cr for +INR 31.81 Cr ENPV—with "
        "Wealth (+9.77 Cr) and Digital Banking (+6.40 Cr) leading franchise efficiency, feeding Module 9's Digital Banking and Wealth ceilings."
    )
    rb.add_figure(
        pub / "pub_01_m1_bu_economics_and_decisions.png",
        "Module 1 Business-Unit Fund Capital, Expected NPV, Decision Counts & Dual-Horizon Shift",
        "m1_business_unit_summary.csv, m1_initiative_decisions.csv",
    )
    rb.add_figure(
        pub / "pub_02_m1_model_comparison_tradeoff.png",
        "Module 1 Holdout Discrimination vs Calibration Brier Penalty Across Candidate Models",
        "m1_summary.json",
    )
    rb.add_figure(
        fig_nb / "m1_eda_overview.png",
        "Module 1 Exploratory Distributions of Initial Investment, Operating Costs & BU Success Rates",
        "Module 1 Notebook Export (m1_eda_overview.png)",
    )
    rb.add_figure(
        fig_nb / "m1_roc_pr_calibration.png",
        "Module 1 Holdout ROC, Precision-Recall & Calibration Reliability Curves",
        "Module 1 Notebook Export (m1_roc_pr_calibration.png)",
    )
    rb.add_figure(
        fig_nb / "m1_shap_summary.png",
        "Module 1 SHAP Feature Attribution Highlighting Risk Rating & Business-Unit Drivers",
        "Module 1 Notebook Export (m1_shap_summary.png)",
        width_in=5.4,
    )

    # =========================================================================
    # CHAPTER 6 — MODULE 2: CREDIT RISK — CORPORATE & RETAIL LENDING
    # =========================================================================
    rb.h1("Chapter 6 — Module 2: Credit Risk — Corporate & Retail Lending", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("6.1 Portfolio Structure, EDA & Interest_Rate Leakage Ablation")
    rb.body(
        f"Every commercial bank's lending engine balances yield against expected default loss. nova_loans.csv covers {m2['dataset_rows']:,} "
        f"borrowers ({m2['overall_default_rate']*100:.2f}% default rate; INR {m2['full_book_ead_crore']:.2f} Cr total EAD scaled via INR_RAW / 10⁷), "
        "divided into 3,694 Retail accounts (INR 466.43 Cr EAD, mean ticket INR 12.63 Lakh, 19.92% default, mean DTI 0.3873) and 1,306 "
        "Corporate accounts (INR 173.22 Cr EAD, mean ticket INR 13.26 Lakh, 19.98% default, mean DTI 0.3829). Correlation screening turns "
        "up an immediate warning sign: Interest_Rate exhibits the strongest raw correlation with Default_Flag (+0.3083)—higher than "
        "Credit_Score (−0.1868), Debt_to_Income (+0.1738), Past_Default (+0.1578), Loan_to_Income (+0.1428), and Loan_Amount (+0.1405). "
        "In banking practice, interest rates are set after assessing borrower risk, so leaving Interest_Rate in an underwriting model leaks "
        "past pricing decisions back into the PD score."
    )
    m2_abl_rows = [
        ["Strict Pre-Pricing (No Interest_Rate)", "Logistic_Balanced", "0.7297 ± 0.0152", "0.4124", "0.2079"],
        ["Strict Pre-Pricing (No Interest_Rate)", "Logistic_SMOTE (Fold-Only)", "0.7256 ± 0.0139", "0.4068", "0.2079"],
        ["Strict Pre-Pricing (No Interest_Rate)", "RandomForest_Balanced", "0.7074 ± 0.0185", "0.3692", "0.1863"],
        ["Strict Pre-Pricing (No Interest_Rate)", "XGBoost_Weighted", "0.6786 ± 0.0176", "0.3428", "0.1874"],
        ["With Interest_Rate (Ablation)", "Logistic_Balanced", "0.7294 ± 0.0173", "0.4089", "0.2086"],
        ["With Interest_Rate (Ablation)", "Logistic_SMOTE (Fold-Only)", "0.7255 ± 0.0177", "0.4049", "0.2092"],
        ["With Interest_Rate (Ablation)", "RandomForest_Balanced", "0.7105 ± 0.0123", "0.3866", "0.1845"],
        ["With Interest_Rate (Ablation)", "XGBoost_Weighted", "0.6788 ± 0.0200", "0.3509", "0.1859"],
    ]
    rb.styled_table(
        "Module 2 Five-Fold Cross-Validation Interest_Rate Leakage Ablation",
        ["Regime", "Model", "CV ROC-AUC", "CV PR-AUC", "CV Brier (Uncal)"],
        m2_abl_rows,
        col_widths_in=[2.12, 1.75, 1.15, 0.80, 0.85],
        right_align_cols=[2, 3, 4],
        font_size_pt=8.0,
    )
    rb.body(
        "Notice what the five-fold ablation proves: removing Interest_Rate costs literally zero predictive power for Logistic_Balanced "
        "(CV ROC-AUC 0.7297 without vs 0.7294 with; PR-AUC 0.4124 vs 0.4089). Borrower fundamentals already carry the genuine underwriting "
        "signal while cleanly shutting the door on circular pricing leakage."
    )
    rb.add_figure(
        diag_map["D05"],
        "Module 2 Credit Risk Workflow: Pre-Pricing Firewall, Platt Calibration, Collateral LGD & 4x Bank ROE",
        "Diagram/Module 2 Calibrated Credit Scoring and Bank ROE Flowchart.png; m2_summary.json",
    )

    rb.h2("6.2 Calibrated Scorecard Performance & Standardized Driver Interpretability")
    m2_top = [r for r in m2["test_metrics"] if "(Calibrated)" in r["Model"] or "Majority" in r["Model"]]
    m2_rows = [
        [r["Model"], f"{r['ROC_AUC']:.4f}", f"{r['Gini']:.4f}", f"{r['KS_Stat']:.4f}", f"{r['PR_AUC']:.4f}", f"{r['Brier_Score']:.5f}"]
        for r in m2_top
    ]
    rb.styled_table(
        "Module 2 Locked 20% Test Set Benchmark (n = 1,000, Post-Hoc Platt Calibrated)",
        ["Model", "ROC-AUC", "Gini", "KS Stat", "PR-AUC", "Brier Score"],
        m2_rows,
        col_widths_in=[2.37, 0.85, 0.85, 0.85, 0.85, 0.90],
        right_align_cols=[1, 2, 3, 4, 5],
    )
    rb.body(
        "Two distinct statistical jobs happen inside a bank credit scorecard—ranking borrowers by risk (discrimination) and assigning honest "
        "default percentages (calibration)—and class reweighting helps one while distorting the other. On locked holdout testing (n = 1,000), "
        "Logistic_Balanced (Calibrated) leads every benchmark, including tree ensembles and SMOTE pipelines: ROC-AUC 0.7521 (Retail 0.7506, "
        "Corporate 0.7551), Gini 0.5041, KS 0.4110 (Retail 0.4024, Corporate 0.4571), and PR-AUC 0.4425. While class_weight='balanced' helps "
        "the logistic hyperplane separate defaulters cleanly, it shifts predicted probabilities upward near 0.50, inflating raw Brier error "
        "to 0.21090 (worse than predicting a flat 0.199 prior at 0.15940). Applying post-hoc Platt sigmoid calibration restores true default "
        "odds (Brier 0.13774, down 34.7%), making expected credit loss totals reliable for reserve accounting."
    )
    rb.body(
        "Equally helpful for credit governance, standardized logistic coefficients line up naturally with SHAP rankings and lending common sense: "
        "risk rises with Debt_to_Income (+0.5043), Loan_Amount (+0.4194), Past_Default (+0.3882), Total_Debt_to_Income_Proxy (+0.2290), and "
        "Sector_Risk (+0.1196), and falls with Credit_Score (−0.4749), LTV_Ratio (−0.2727), Annual_Income (−0.2194), and Collateral_Coverage "
        "(−0.2111). Every declined application therefore carries transparent, auditable adverse-action reason codes."
    )

    rb.h2("6.3 PD Risk Banding, ECL Concentration & Dual-Perspective ROE Economics")
    bands_order = ["Low", "Medium", "High", "Very High"]
    b_rows = []
    tot_ecl_b = sum(ctx["m2_band_ecl_base"].values())
    for b in bands_order:
        cnt = ctx["m2_band_cnt"][b]
        ead = ctx["m2_band_ead"][b]
        eb = ctx["m2_band_ecl_base"][b]
        ea = ctx["m2_band_ecl_adj"][b]
        b_rows.append([b, f"{cnt:,}", f"{ead:.2f}", f"{eb:.2f}", f"{eb/tot_ecl_b*100:.1f}%", f"{ea:.2f}"])
    b_rows.append(["TOTAL FULL BOOK", f"{m2['dataset_rows']:,}", f"{m2['full_book_ead_crore']:.2f}", f"{tot_ecl_b:.2f}", "100.0%", f"{sum(ctx['m2_band_ecl_adj'].values()):.2f}"])
    rb.styled_table(
        "Module 2 Full-Book Expected Credit Loss Concentration & Collateral Recovery Relief",
        ["PD Risk Band", "Loans", "EAD (INR Cr)", "Base 40% ECL (Cr)", "Share of ECL", "Collat-Adj ECL (Cr)"],
        b_rows,
        col_widths_in=[1.35, 0.75, 1.05, 1.25, 1.02, 1.25],
        right_align_cols=[1, 2, 3, 4, 5],
        highlight_last_row=True,
    )
    rb.body(
        f"Expected losses cluster tightly in the tail: just 983 Very High-PD borrowers (19.7% of loans) account for 53.3% "
        f"(INR {ctx['m2_band_ecl_base']['Very High']:.2f} Cr) of Base 40%-LGD losses (INR {tot_ecl_b:.2f} Cr). Selective origination approves "
        f"{m2['decision_counts']['Approve']:,} loans (25.8%: 342 Corporate = INR 31.60 Cr EAD at 7.89% observed default; 947 Retail = "
        f"INR 83.80 Cr EAD at 8.03% default), holds {m2['decision_counts']['Review']:,} for manual documentation review, and declines "
        f"{m2['decision_counts']['Reject']:,} where realized default reaches 37.9%–39.9%. Bridging unit economics from loan assets to "
        "shareholder equity clarifies how banking actually clears capital hurdles: on an unlevered 1× loan book (after 4.8% deposit cost and "
        "1.0% servicing opex), approved Corporate and Retail loans earn +1.47% and +1.37% net ROA spread; financed at NovaFin's standard 4× "
        "bank equity leverage (25% Tier-1 equity slice against assets), those spreads amplify to 10.69% Corporate ROE and 10.29% Retail ROE "
        "for Module 9—with unlevered 1× ROA tracked explicitly under stress governance."
    )
    rb.add_figure(
        pub / "pub_03_m2_credit_model_calibration_impact.png",
        "Module 2 Platt Sigmoid Calibration Brier Improvement Dumbbell & Holdout Discrimination",
        "m2_summary.json",
    )
    rb.add_figure(
        pub / "pub_04_m2_ecl_concentration_and_decisions.png",
        "Module 2 Full-Book ECL Concentration (Base 40% vs Collateral-Adjusted LGD) & Segment Policy Mix",
        "m2_loan_decisions.csv, m2_summary.json",
    )
    rb.add_figure(
        fig_nb / "m2_roc_pr_calibration.png",
        "Module 2 Test ROC, Precision-Recall & Calibration Reliability Diagrams",
        "Module 2 Notebook Export (m2_roc_pr_calibration.png)",
    )
    rb.add_figure(
        fig_nb / "m2_shap_summary.png",
        "Module 2 SHAP Attribution Confirming DTI, Credit Score, Past Default & Loan Size Hierarchy",
        "Module 2 Notebook Export (m2_shap_summary.png)",
        width_in=5.4,
    )

    # =========================================================================
    # CHAPTER 7 — MODULE 3: FRAUD DETECTION & COST-OPTIMAL ALERT QUEUE
    # =========================================================================
    rb.h1("Chapter 7 — Module 3: Fraud Detection & Cost-Optimal Alert Queue", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("7.1 Chronological Validation, Causal Features & Supervised vs Anomaly Duel")
    rb.body(
        f"Fraud detection brings two practical ML lessons front and center: rare-event prevalence breaks accuracy, and time flows strictly "
        f"forward. nova_transactions.csv spans {m3['dataset_rows']:,} chronologically ordered transactions from 2025-01-01 to 2026-08-31 "
        f"across 2,500 customer accounts (median gap 29.14 minutes), with only 684 frauds ({m3['overall_fraud_rate']*100:.2f}% prevalence). "
        "A model that flags nothing scores 97.72% accuracy while missing every rupee of fraud loss. Splitting randomly would leak future "
        "spending spikes backward into training, so the timeline is partitioned strictly forward into 60% Train (18,000 rows, 2.283% fraud), "
        "20% Validation (6,000 rows, 2.150% fraud), and 20% Locked Test (6,000 rows over "
        f"{m3['test_span_days']:.2f} days containing {ctx['m3_test_frauds']} frauds, 2.400%), with rolling velocity and spend-ratio features "
        "calculated solely from prior transactions."
    )
    rb.add_figure(
        diag_map["D06"],
        "Module 3 Fraud Pipeline: Chronological Split, Past-Only Velocity Features, Isolation Forest Duel & Cost Sweep",
        "Diagram/Module 3 Fraud Detection workflow.png; m3_summary.json",
    )
    m3_rows = [
        [r["Model"], f"{r['Test_ROC_AUC']:.4f}", f"{r['Test_PR_AUC']:.4f}",
         f"{r['Recall@5.0%']*100:.2f}%", f"{r['Recall@10.0%']*100:.2f}%", f"INR {r['Cost@10.0%_INR']/1e5:.2f}L"]
        for r in m3["fair_comparison_table"]
    ]
    rb.styled_table(
        "Module 3 Matched Alert-Capacity Comparison: Calibrated Supervised vs Unsupervised Isolation Forest (Test n = 6,000)",
        ["Model", "Test ROC-AUC", "Test PR-AUC", "Recall @ 5%", "Recall @ 10%", "Cost @ 10%"],
        m3_rows,
        col_widths_in=[2.22, 0.88, 0.88, 0.85, 0.88, 0.96],
        right_align_cols=[1, 2, 3, 4, 5],
    )
    rb.body(
        "Comparing supervised learners against unsupervised anomaly detection at identical analyst queue budgets (2.5%, 5.0%, and 10.0% "
        "capacity) answers a frequent practical question: when labeled history exists, calibrated supervised trees hold a wide lead. "
        "RandomForest_Balanced (Cal) attains 0.8047 Test ROC-AUC and 0.1181 PR-AUC (catching 54.17% of test frauds at 10% alert capacity for "
        "INR 9.21 Lakh total cost), whereas Normal-Only Isolation Forest reaches 0.7043 ROC-AUC, 0.0873 PR-AUC, and 39.58% recall "
        "(INR 11.42 Lakh). Isolation Forest stays on the roster solely as a parallel outlier monitor for novel attack patterns."
    )

    rb.h2("7.2 Asymmetric Cost Thresholding & Operational Capacity Controls")
    rb.body(
        f"Here is why Bayes decision theory matters operationally: once calibrated probabilities reflect the true ~2.3% base rate, a default "
        f"0.50 decision cutoff flags zero transactions and absorbs the full INR {m3['test_no_detect_cost_inr']/1e5:.2f} Lakh loss across 144 "
        "missed frauds. Balancing a INR 10,000 missed-fraud loss (FN) against a INR 500 false-alert investigation cost (FP) places the "
        f"theoretical Bayes breakeven at τ* = 500 / 10,500 = {m3['bayes_threshold']*100:.2f}%, while validation cost sweeping fine-tunes the "
        f"operating cutoff to τ = {m3['val_optimal_threshold']:.2f} (Val Cost INR 8.65 Lakh). Run once on the locked test period, that "
        f"threshold dispatches {ctx['m3_test_alerts']} alerts ({m3['test_alerts_per_day']:.2f}/day, 7.0% queue rate), intercepts 70/144 frauds "
        f"({m3['test_recall_at_opt']*100:.2f}% recall, {m3['test_precision_at_opt']*100:.2f}% precision), and drops total cost to "
        f"INR {m3['test_val_opt_cost_inr']/1e5:.2f} Lakh—saving INR {m3['test_savings_inr']/1e5:.2f} Lakh (−36.46%, or "
        f"INR {m3['annualized_savings_crore_sample_scale']*100:.2f} Lakh/yr annualized at sample volume). One important scope limit applies: "
        "nova_transactions.csv carries neither post-chargeback recovery amounts nor multi-account device/IP linkage tables needed to build "
        "an AML entity network graph."
    )
    rb.add_figure(
        pub / "pub_05_m3_fraud_cost_and_model_lift.png",
        "Module 3 Matched-Capacity Recall Lift & Test Cost Reduction Waterfall vs Do-Nothing & Isolation Forest",
        "m3_summary.json",
    )
    rb.add_figure(
        pub / "pub_06_m3_fraud_temporal_and_segment_profile.png",
        "Module 3 Chronological Test-Set Fraud & Alert Profile Across Channels, Categories, Cities & Ticket Sizes",
        "m3_fraud_alert_queue.csv",
    )
    rb.add_figure(
        fig_nb / "m3_cost_threshold_and_cm.png",
        "Module 3 Validation Cost-Threshold Curve (tau = 0.06) & Locked Chronological Confusion Matrix",
        "Module 3 Notebook Export (m3_cost_threshold_and_cm.png)",
    )
    rb.add_figure(
        fig_nb / "m3_shap_summary.png",
        "Module 3 Past-Only Behavioural Velocity & Transaction-Ratio SHAP Drivers",
        "Module 3 Notebook Export (m3_shap_summary.png)",
        width_in=5.4,
    )

    # =========================================================================
    # CHAPTER 8 — MODULE 4: CUSTOMER ANALYTICS — CHURN & CLV
    # =========================================================================
    rb.h1("Chapter 8 — Module 4: Customer Analytics — Churn & CLV Prioritization", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("8.1 Cross-Task Firewall, Rare-Event Churn Realism & Synthetic CLV Audit")
    rb.body(
        f"nova_customers.csv profiles {m4['dataset_rows']:,} retail and wealth relationships totaling INR {m4['total_portfolio_clv_crore']:.2f} Cr "
        f"in Estimated_CLV (median INR 54,205) but containing only {m4['churn_positives']} historical churners ({m4['churn_prevalence']*100:.2f}%). "
        "To eliminate cross-task target leakage, Estimated_CLV is barred from Churn predictors and Churn_Flag is barred from CLV regressors. "
        "Repeated Stratified 5x5 CV handles high variance in rare-event churn scoring, while CLV models evaluate on a locked 25% stratified holdout."
    )
    rb.add_figure(
        diag_map["D07"],
        "Module 4 Customer Analytics Pipeline: Cross-Task Firewall, Dual Models & Top-1,000 RM Queue",
        "Diagram/Module 4 Customer Analytics Pipeline.png; m4_summary.json",
    )
    m4_c_rows = [
        [r["Model"], f"{r['CV_ROC_AUC_Mean']:.4f} ± {r['CV_ROC_AUC_Std']:.4f}",
         f"{r['CV_PR_AUC_Mean']:.4f} ± {r['CV_PR_AUC_Std']:.4f}", f"{r['CV_BalAcc_Mean']:.4f}"]
        for r in m4["churn_cv_summary"]
    ]
    rb.styled_table(
        "Module 4 Task 1 Churn Classification (Repeated Stratified 5x5 CV — 89 Positive Events)",
        ["Model", "CV ROC-AUC (Mean ± SD)", "CV PR-AUC (Mean ± SD)", "CV Balanced Acc"],
        m4_c_rows,
        col_widths_in=[2.12, 1.65, 1.65, 1.25],
        right_align_cols=[1, 2, 3],
    )
    m4_r_rows = [
        [r["Model"], f"INR {r['MAE']:,.2f}", f"INR {r['RMSE']:,.2f}", f"INR {r['MedAE']:,.2f}", f"{r['R2']:.4f}"]
        for r in m4["clv_test_metrics"]
    ]
    rb.styled_table(
        "Module 4 Task 2 Customer Lifetime Value Regression (Locked 25% Holdout Test Set)",
        ["Regressor", "Test MAE", "Test RMSE", "Test MedAE", "Test R²"],
        m4_r_rows,
        col_widths_in=[1.87, 1.20, 1.20, 1.20, 1.20],
        right_align_cols=[1, 2, 3, 4],
    )
    rb.callout(
        "Interpreting Realistic Static Churn Signal Alongside Synthetic CLV Structure",
        "Why doesn't Churn hit the high AUCs sometimes seen in classroom toy datasets? On static demographic and balance snapshots without "
        "recent login drop-offs or service-interaction logs, Churn_Flag correlates almost at noise levels (|r| ≤ 0.0225), leaving Logistic_Balanced "
        "at a realistic 0.5582 (± 0.0779) CV ROC-AUC and 0.4466 on locked test. By contrast, Ridge_L2 fits Estimated_CLV to R² = 1.0000 "
        "(MAE INR 121.63 vs Mean_Baseline INR 33,550.59) because the synthetic dataset defines CLV as a nearly exact linear combination of "
        "Account_Balance (r = 0.70), Investment_Balance (r = 0.68), Annual_Income (r = 0.65), Loan_Balance (r = 0.61), and Complaints "
        "(r = −0.13). In live banking deployment, static cross-sectional snapshots should be replaced with event-history BG/NBD and Gamma-Gamma lifetime models.",
        kind="warning",
    )

    rb.h2("8.2 Strategic 2x2 Retention Matrix & Top-1,000 RM Outreach Lift")
    q_rows = [
        [q["Segment"], f"{q['Customers']:,}", f"{q['Actual_Churners']}", f"{q['Observed_Churn_Rate']*100:.2f}%",
         f"{q['Total_Pred_CLV_Crore']:.2f}", f"{q['Total_At_Risk_Value_Crore']:.4f}"]
        for q in m4["quadrant_summary"]
    ]
    rb.styled_table(
        "Module 4 Strategic 2x2 Matrix (Median Predicted CLV × Top-20% Calibrated Churn Risk)",
        ["Segment", "Customers", "Actual Churners", "Obs. Churn Rate", "Pred CLV (Cr)", "At-Risk Value (Cr)"],
        q_rows,
        col_widths_in=[1.57, 0.85, 1.05, 1.05, 1.05, 1.10],
        right_align_cols=[1, 2, 3, 4, 5],
    )
    rb.body(
        "Retention teams never call every customer equally; spending RM hours on low-balance accounts wastes budget even when churn risk is high. "
        f"Sorting all 5,000 accounts by Expected At-Risk CLV = P(Churn) × Predicted CLV (INR {m4['total_expected_at_risk_clv_crore']:.4f} Cr "
        f"total) concentrates outreach onto the Top-1,000 Priority Retention queue (20% of accounts), capturing {m4['top1000_share_of_total_at_risk']*100:.2f}% "
        f"(INR {m4['top1000_expected_at_risk_clv_crore']:.4f} Cr, a 2.13× lift) of total at-risk CLV alongside an INR "
        f"{m4['top1000_clv_pool_crore']:.2f} Cr protected relationship pool (and 14/89 = 15.7% observed churners). Note that Expected At-Risk CLV "
        "is a prioritization index rather than a causal treatment-uplift forecast (since no historical offer-response outcomes exist in the data); "
        "accordingly, Module 9 gates Wealth scaling behind a randomized 80/20 A/B pilot."
    )
    rb.add_figure(
        pub / "pub_07_m4_churn_vs_clv_diagnostics.png",
        "Module 4 Rare-Event Churn CV Uncertainty vs Ridge CLV Regression Parity",
        "m4_summary.json, m4_customer_prioritization.csv",
    )
    rb.add_figure(
        pub / "pub_08_m4_quadrant_and_top1000_lift.png",
        "Module 4 Strategic 2x2 Segmentation Matrix & Top-1,000 Expected At-Risk CLV Cumulative Lift",
        "m4_customer_prioritization.csv, m4_summary.json",
    )
    rb.add_figure(
        fig_nb / "m4_clv_shap_summary.png",
        "Module 4 SHAP Drivers Confirming Balance & Income Dominance in Customer Value",
        "Module 4 Notebook Export (m4_clv_shap_summary.png)",
        width_in=5.4,
    )

    # =========================================================================
    # CHAPTER 9 — MODULE 5: EQUITY MARKETS — PURGED WALK-FORWARD ALPHA
    # =========================================================================
    rb.h1("Chapter 9 — Module 5: Equity Markets & Purged Walk-Forward Strategy", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("9.1 Balanced Panel Audit, OHLC Quarantine & Synthetic-Macro Isolation")
    rb.body(
        f"Module 5 tests whether daily price, volume, and cross-sectional momentum features across NovaFin's {m5['tickers']}-stock "
        f"large-cap NSE universe (nova_market_data.csv, {ctx['ds_counts']['nova_market_data.csv']:,} rows = 1,457 trading days from "
        "2021-01-29 to 2026-08-31; Close return identity exact to 5.43e-16) forecast 21-day forward returns for Module 6 portfolio construction. "
        f"Two critical audits shape the feature matrix: (1) Open sits inside [Low, High] on only {m5['ohlc_integrity_pass_rate']*100:.2f}% "
        "(10,436 / 21,855) of rows, forcing strict exclusion of intraday OHLC range features; and (2) Market_Return, GDP_Growth, "
        "Interest_Rate, and VIX vary cross-sectionally across stocks on the same calendar date, proving they are noisy per-row synthetic "
        "draws rather than common market series. They are quarantined inside an explicit Ridge_PlusSynthMacro ablation."
    )
    rb.add_figure(
        diag_map["D08"],
        "Module 5 Equity Pipeline: 47.75% OHLC Exclusion, 21-Day Purged Walk-Forward & Module 6 Handoff",
        "Diagram/Module 5 Equity Forecasting Integrity Flowchart.png; m5_summary.json",
    )

    rb.h2("9.2 Expanding Walk-Forward Purge Protocol & Two-Layer Evaluation")
    rb.body(
        f"After a 252-day initial warm-up and rolling lag creation (19,740 x 37 usable rows), models retrain across {m5['rebalance_months']} "
        f"monthly expanding walk-forward rebalances (2022-08-03 to 2026-07-14; 750 out-of-sample stock-month forecasts). A mandatory "
        f"{m5['purge_embargo_days']}-trading-day purge and embargo separates every training cutoff from forecast evaluation so overlapping "
        "21-day forward return windows never leak future price moves into feature scalers or tree splits."
    )
    m5_rows = [
        [
            r["Model"],
            f"{r['OOS_MAE']:.5f}",
            f"{r['OOS_RMSE']:.5f}",
            "N/A" if str(r["Dir_HitRate"]) == "nan" else f"{r['Dir_HitRate']*100:.2f}%",
            f"{r['Mean_Rank_IC']:+.4f}",
            f"{r['Pct_Pos_IC_Months']:.1f}%",
            f"{r['Top5_Mean_21D_Ret']*100:+.2f}%",
            f"{r['Top5_Minus_Bot5_Spread']*100:+.2f}%",
        ]
        for r in m5["model_evaluation"]
    ]
    rb.styled_table(
        "Module 5 Two-Layer Out-of-Sample Evaluation Across 50 Purged Walk-Forward Rebalances",
        ["Model", "OOS MAE", "OOS RMSE", "Hit Rate", "Mean Rank IC", "% Pos IC", "Top-5 21D", "Top5-Bot5"],
        m5_rows,
        col_widths_in=[1.42, 0.72, 0.74, 0.68, 0.80, 0.68, 0.78, 0.85],
        right_align_cols=[1, 2, 3, 4, 5, 6, 7],
    )
    rb.body(
        "Look closely at the two layers of empirical asset pricing side by side. At the point-prediction level (Layer 1), daily-to-monthly "
        "equity returns behave very much like a weak-form efficient market: Zero_Baseline posts the lowest OOS RMSE (0.08342), edging out "
        "HistMean (0.08382), XGBoost (0.08405), and Ridge_PlusSynthMacro (0.08427—proving that the noisy per-ticker macro columns contribute "
        "nothing real). Yet at the cross-sectional portfolio sort level (Layer 2), XGBoost's Top-5 monthly picks average +1.72% gross 21-day "
        "return compared with +1.18% for Equal-Weight 15 (+46 bps Top-5 minus Bottom-5 gross spread), despite an overall Spearman Rank IC of "
        "−0.0144 (positive in 42.0% of months). Because a fixed 15-stock large-cap list carries survivorship bias (delisted names never enter "
        "the sample), all 750 OOS predictions flow into Module 6 to test whether that Top-5 spread still holds up after covariance constraints "
        "and real trading friction."
    )
    rb.add_figure(
        pub / "pub_09_m5_walkforward_ic_and_deciles.png",
        "Module 5 Walk-Forward Point Error, Monthly Purged Rank IC & Top-5 vs Bottom-5 Gross Spread",
        "m5_summary.json, m5_oos_return_forecasts.csv",
    )
    rb.add_figure(
        fig_nb / "m5_shap_summary.png",
        "Module 5 SHAP Contributions Across Momentum, Volatility & Volume Signals on Final Walk-Forward XGBoost",
        "Module 5 Notebook Export (m5_shap_summary.png)",
        width_in=5.4,
    )

    # =========================================================================
    # CHAPTER 10 — MODULE 6: PORTFOLIO OPTIMIZATION & BACKTESTING
    # =========================================================================
    rb.h1("Chapter 10 — Module 6: Portfolio Optimization & Net-of-Cost Backtesting", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("10.1 Policy-Constrained Ledoit–Wolf MVO vs Estimation-Error Collapse")
    rb.body(
        "Module 6 puts Harry Markowitz's classic portfolio lesson to the test using Module 5's 50 monthly out-of-sample forecasts across "
        "2022-08-03 to 2026-08-31. Every rebalance uses a trailing 252-day covariance window, Risk-Free Rate Rf = 6.50%, risk aversion "
        "γ = 3.0, and uniform 15 bps one-way transaction costs (swept across 0–50 bps and γ = 1..10 × cap = 15%..40% grids). Putting "
        "unconstrained sample Markowitz side by side against Ledoit–Wolf covariance shrinkage with 25% stock and 40% sector caps shows in "
        "live numbers why textbook mean-variance optimization earns its reputation as an estimation-error maximizer."
    )
    rb.add_figure(
        diag_map["D09"],
        "Module 6 Portfolio Engine: Ledoit–Wolf Covariance Shrinkage, Policy Caps & Transaction-Cost Backtest",
        "Diagram/Module 6 Portfolio Optimization Flowchart.png; m6_summary.json",
    )
    m6_rows = [
        [
            r["Strategy"],
            f"{float(r['Gross_CAGR'])*100:.2f}%",
            f"{float(r['Net_CAGR'])*100:.2f}%",
            f"{float(r['Ann_Volatility'])*100:.2f}%",
            f"{float(r['Net_Sharpe']):.3f}",
            f"{float(r['Max_Drawdown'])*100:.2f}%",
            f"{float(r['Avg_Monthly_Turnover'])*100:.1f}%",
            f"{float(r['Avg_Effective_N']):.1f}",
        ]
        for r in ctx["m6_metrics"]
    ]
    rb.styled_table(
        "Module 6 Out-of-Sample Walk-Forward Backtest Metrics Across 50 Monthly Rebalances (15 bps/leg Cost)",
        ["Strategy", "Gross CAGR", "Net CAGR", "Ann Vol", "Net Sharpe", "Max DD", "Turnover/Mo", "Eff. N"],
        m6_rows,
        col_widths_in=[1.67, 0.72, 0.72, 0.68, 0.72, 0.72, 0.80, 0.64],
        right_align_cols=[1, 2, 3, 4, 5, 6, 7],
    )

    rb.h2("10.2 Friction & Parameter Sensitivity, Turnover Drag & M9 Alpha Shrinkage")
    rb.body(
        "Unconstrained sample Markowitz collapses into an Effective N of just 2.02 stocks—repeatedly plunging 100.0% into a single volatile "
        "ticker, hitting 22.04% annualized volatility and a −25.69% drawdown, and limping to a 0.288 Net Sharpe (10.99% Net CAGR). Adding "
        "Ledoit–Wolf shrinkage and concentration caps stabilizes ML_Return_MVO_LW dramatically: 20.97% Net CAGR (23.52% Gross), 13.09% "
        "volatility, 1.024 Net Sharpe, 1.527 Sortino, −11.65% max drawdown, and 7.01% monthly 95% CVaR—ahead of Equal_Weight (14.48% Net "
        "CAGR, 0.959 Sharpe, −4.34% max DD) and Traditional_Markowitz_LW (15.32% Net CAGR, 0.625 Sharpe)."
    )
    rb.body(
        "Transaction costs quickly remind us why gross backtests flatter active strategies: at 58.39% monthly turnover (8.76% cumulative fee "
        "drag over 50 rebalances), ML_Return_MVO_LW's Sharpe drops from 1.186 at zero cost to 1.024 at 15 bps, crosses below Equal_Weight "
        "around ~21 bps (0.915 vs 0.949 at 25 bps), and falls to 0.644 at 50 bps (vs Equal_Weight 0.925). On the γ × cap grid, γ = 3.0 with "
        "a 25% stock cap hits the sweet spot (1.024 Sharpe vs 0.674 at a tight 15% cap and 0.844 at 40%). Because small-universe backtest "
        "alpha is vulnerable to live slippage and survivorship, Module 9 applies a conservative 75% alpha shrink (equity_alpha_shrinkage = "
        "0.25), lowering expected equity return from 20.97% to 17.36% and bounding live Equity deployment at INR 50.00 Cr alongside put protection."
    )
    rb.add_figure(
        pub / "pub_10_m6_risk_return_frontier_and_metrics.png",
        "Module 6 Efficient Frontier (Volatility vs Net CAGR) & Gross-to-Net Cost Drag Comparison",
        "m6_portfolio_backtest_metrics.csv",
    )
    rb.add_figure(
        pub / "pub_11_m6_portfolio_weights_and_concentration.png",
        "Module 6 Dynamic Weight Allocation Under 25% Policy Cap vs Unconstrained Corner Collapse & Effective N",
        "m6_portfolio_weights_history.csv, m6_portfolio_backtest_metrics.csv",
    )
    rb.add_figure(
        fig_nb / "m6_portfolio_backtest_overview.png",
        "Module 6 Cumulative Wealth Paths, Drawdowns & Transaction-Cost Sensitivity Grid (0–50 bps)",
        "Module 6 Notebook Export (m6_portfolio_backtest_overview.png)",
    )
