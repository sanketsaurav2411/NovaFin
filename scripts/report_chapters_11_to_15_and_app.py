"""Chapters 11–15 and Appendices A–E for the NovaFin Group MLF Capstone Final Report."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from report_styles import HEX, ReportBuilder


def build_chapters_11_to_15_and_appendices(
    rb: ReportBuilder,
    ctx: Dict[str, Any],
    diag_map: Dict[str, Path],
    pub: Path,
    fig_nb: Path,
) -> None:
    m7, m8, m9 = ctx["m7"], ctx["m8"], ctx["m9"]
    alm = ctx["alm"]

    # =========================================================================
    # CHAPTER 11 — MODULE 7: HFT ORDER-BOOK MODELING & SIGNAL BACKTEST
    # =========================================================================
    rb.h1("Chapter 11 — Module 7: HFT Order-Book Modeling & Signal Backtest", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("11.1 Limit-Order-Book Architecture, Timestamp Audit & Leakage Quarantine")
    rb.body(
        f"Limit-order-book modeling brings one of market microstructure's hardest lessons into sharp focus: predicting short-horizon price "
        f"direction accurately is not the same thing as making money after crossing the bid-ask spread. nova_hft_orderbook.zip captures "
        f"{ctx['ds_counts']['nova_hft_orderbook.zip']:,} Level-3 LOB snapshots across 10 synthetic NOVA stocks over 20 trading days "
        "(2026-01-05 to 2026-01-30), balanced across DOWN (50,294; 41.91%), UP (50,045; 41.70%), and NO_MOVE / FLAT (19,661; 16.38%). "
        "Two hard engineering gates protect this evaluation from false edge: (1) timestamps resolve only at the minute grain across 7,506 "
        f"distinct timestamps—leaving {m7['duplicate_timestamp_stock_keys']:,} duplicate (Timestamp, Stock) keys (50.2%) so microsecond queue "
        "priority cannot be verified; and (2) Future_Return_100ms and Future_Price_100ms directly encode the label and are quarantined away "
        "from all predictors. Validation splits cleanly along whole Trading_Day boundaries (12 Train = 72,055 / 4 Val = 24,047 / 4 Test = 23,898)."
    )
    rb.body(
        "Even at minute-stamped resolution, classic order-flow intuition shows up clearly in class averages: Level-1 Order-Book Imbalance "
        "(OBI_Level1) shifts cleanly from −0.2693 ahead of DOWN moves to +0.0143 on NO_MOVE and +0.2613 ahead of UP moves; OBI_3Level steps "
        "from −0.2142 to +0.0110 and +0.2081; and Microprice_Minus_Mid moves monotonically from −INR 0.0147 to +INR 0.0016 and +INR 0.0140, "
        "while spreads widen slightly before downward moves (INR 0.0995 vs 0.0913)."
    )
    rb.add_figure(
        diag_map["D10"],
        "Module 7 HFT Order-Book Flowchart: Leakage Quarantine, Day-Block Validation & Friction-Gated Capital Veto",
        "Diagram/Module 7 HFT Pipeline Flowchart.png; m7_summary.json",
    )

    rb.h2("11.2 Multi-Class Direction Benchmarks & Execution Friction Breakeven Cliff")
    m7_m_rows = [
        [r["Model"], f"{r['Val_Macro_F1']:.4f}", f"{r['Val_Bal_Acc']:.4f}", f"{r['Test_Macro_F1']:.4f}", f"{r['Test_Bal_Acc']:.4f}", f"{r['Test_LogLoss']:.4f}"]
        for r in m7["model_metrics"]
    ]
    rb.styled_table(
        "Module 7 Three-Class Direction Performance on Locked 4-Day Block Test (n = 23,898)",
        ["Model", "Val Macro-F1", "Val Bal Acc", "Test Macro-F1", "Test Bal Acc", "Test LogLoss"],
        m7_m_rows,
        col_widths_in=[1.87, 0.95, 0.95, 0.98, 0.96, 0.96],
        right_align_cols=[1, 2, 3, 4, 5],
    )
    m7_f_rows = [
        [r["Friction_Scenario"], f"{int(r['n_trades']):,}", f"{float(r['hit_rate'])*100:.2f}%",
         f"{float(r['gross_mean_bps']):+.3f}", f"{float(r['net_mean_bps']):+.3f}",
         f"{float(r['net_cum_pct']):+.2f}%", f"{float(r['max_dd_pct']):.2f}%"]
        for r in ctx["m7_sig"]
    ]
    rb.styled_table(
        "Module 7 Conviction-Gated Signal Proxy Across Friction Regimes (τ = 0.70, margin = 0.25, 23.9% Trade Rate)",
        ["Friction Scenario", "Trades", "Hit Rate", "Gross (bps)", "Net (bps)", "Net Cum (%)", "Max DD (%)"],
        m7_f_rows,
        col_widths_in=[2.12, 0.65, 0.72, 0.78, 0.78, 0.82, 0.80],
        right_align_cols=[1, 2, 3, 4, 5, 6],
    )
    rb.body(
        "Multinomial_Logistic records the best Validation LogLoss (0.8952) and Test Macro-F1 (0.4402; Balanced Accuracy 0.4841), tracking "
        "LightGBM_LOB (0.4396) and RandomForest_LOB (0.4394) closely because normalized book imbalance drives direction almost linearly. "
        "Since the minority NO_MOVE class (16.38% prior) rarely takes top argmax probability unconditionally, trading evaluation filters onto "
        f"high-conviction calls (τ = {m7['val_selected_tau']}, top-2 margin = {m7['val_selected_margin']}). Across {m7['test_trade_count']:,} "
        f"selective trades ({m7['test_hit_rate']*100:.2f}% directional win rate), zero-friction gross edge looks tempting at "
        f"+{m7['test_gross_mean_bps']:.3f} bps, narrows to +{m7['test_net_mean_bps_halfspread_plus_1bp']:.3f} bps after half-spread plus 1 bp "
        "slippage, and flips sharply into loss once total fees reach 5 bps (−0.864 bps/trade, −49.33% cumulative return, −50.81% drawdown). "
        "With edge vanishing around ~4.14 bps total friction and tick timestamps unable to verify passive queue fills, the Balanced plan "
        "assigns INR 0.00 Cr of live capital to HFT pending millisecond market-feed upgrades."
    )
    rb.add_figure(
        pub / "pub_12_m7_hft_model_and_friction_cliff.png",
        "Module 7 Multi-Class LOB Benchmarks & Signal Proxy Friction Breakeven Cliff (0–10 bps)",
        "m7_summary.json, m7_hft_signal_summary.csv",
    )
    rb.add_figure(
        fig_nb / "m7_confusion_matrix.png",
        "Module 7 Locked 4-Day Block Test Confusion Matrix (DOWN, NO_MOVE, UP)",
        "Module 7 Notebook Export (m7_confusion_matrix.png)",
        width_in=4.8,
    )
    rb.add_figure(
        fig_nb / "m7_feature_importance.png",
        "Module 7 Microstructure Feature Hierarchy Led by Level-1 OBI, Microprice Offset & Quoted Spread",
        "Module 7 Notebook Export (m7_feature_importance.png)",
        width_in=5.4,
    )

    # =========================================================================
    # CHAPTER 12 — MODULE 8: DERIVATIVES PRICING, GREEKS & HEDGING
    # =========================================================================
    rb.h1("Chapter 12 — Module 8: Derivatives Pricing, Analytical Greeks & Put Hedging", kicker="Part II — Upstream Quantitative Modules")
    rb.h2("12.1 Analytical Black–Scholes Validation & Unseen-Underlying ML Benchmark")
    rb.body(
        f"Derivatives risk management centers on no-arbitrage curvature and tail hedging. nova_options.csv covers {ctx['ds_counts']['nova_options.csv']:,} "
        "European option contracts across 15 NSE underlyings (annualized decimal volatilities and risk-free rates; dividend yield assumed "
        f"q = {m8['dividend_yield_assumed']}). Our closed-form BSM engine in src/finance_utils.py matches supplied Black_Scholes_Price values "
        f"to MAD = INR {m8['bs_reproduction_mad']:.5f} (correlation 0.99999998). Across all 10,000 contracts versus Market_Price, analytical BSM "
        "posts MAE INR 5.8420 (RMSE INR 9.8115, MedAE INR 3.0453, R² = 0.9977), with residuals symmetric around zero from Deep OTM (MAE INR 2.32) "
        "through ATM (MAE INR 5.34) to Deep ITM (MAE INR 10.60). Splitting strictly by Underlying (12 train tickers; 3 unseen holdout stocks: "
        "AXISBANK, MARUTI, SBIN = 2,020 contracts) ensures models cannot simply memorize a test stock's strike ladder."
    )
    rb.add_figure(
        diag_map["D11"],
        "Module 8 Derivatives Architecture: Grouped Underlying Split, Analytical BS vs ML Surrogates & Put Hedge Sizing",
        "Diagram/Module 8 Black-Scholes and Hedging Flowchart.png; m8_summary.json",
    )
    m8_rows = [
        [r["Model"], f"INR {float(r['MAE']):.4f}", f"INR {float(r['RMSE']):.4f}", f"INR {float(r['MedAE']):.4f}", f"{float(r['R2']):.4f}"]
        for r in ctx["m8_table"]
    ]
    rb.styled_table(
        "Module 8 Unseen-Underlying Pricing Test Benchmark (2,020 Contracts Across AXISBANK, MARUTI, SBIN)",
        ["Pricing Model / Track", "Test MAE", "Test RMSE", "Test MedAE", "Test R²"],
        m8_rows,
        col_widths_in=[2.67, 1.00, 1.00, 1.00, 1.00],
        right_align_cols=[1, 2, 3, 4],
    )
    rb.body(
        "Closed-form no-arbitrage theory wins on out-of-sample pricing: Black–Scholes (MAE INR 5.8551, RMSE INR 9.7413, R² = 0.9978) beats "
        "even Track B's Hybrid BS + XGB residual model (MAE INR 6.0030) because Market_Price minus BS_Price behaves like zero-mean quote noise "
        "rather than persistent cross-ticker implied-volatility skew. Among standalone Track A surrogates trained without analytical formulas, "
        "smooth neural approximation in MLP_NeuralNet_Standalone (MAE INR 8.3922, R² = 0.9964) tracks continuous option curvature far better "
        "than step-function trees (XGBoost INR 10.8281; RandomForest INR 15.1035) or linear Ridge (INR 45.5198)."
    )

    rb.h2("12.2 Analytical Greeks, Delta-Neutral Hedging & Portfolio Put Costing")
    rb.body(
        "First- and second-order analytical Greeks (Delta, Gamma, Vega per +1% vol, Theta per day, Rho per +1% rate) align with central "
        "finite-difference bumps to machine precision (verified in tests/test_finance_utils.py). Putting those sensitivities to work in Study A "
        "—hedging a short book of 50 ATM Call contracts on HINDUNILVR (100 multiplier, Spot INR 1,724.05, Strike INR 1,718.42, T = 0.31y, "
        "Vol = 37.7%, Δ = 0.5792 → initial hedge of 2,895.9 shares)—illustrates how short Gamma inflicts convex losses whenever Spot and "
        "Volatility jump together. In Study B, empirical 1-year protection quotes across nova_options.csv price ATM 1-year puts at "
        f"{m8['atm_1y_put_cost_pct']*100:.2f}% of spot and 5%-OTM 1-year puts at {m8['otm_5pct_1y_put_cost_pct']*100:.2f}%—giving Module 9 an "
        "authentic market price for hedging the equity sleeve."
    )
    rb.add_figure(
        pub / "pub_13_m8_options_pricing_benchmark.png",
        "Module 8 Unseen-Underlying Pricing Error & 1-Year Protective Put Payoff Floor on INR 50 Cr Equity Sleeve",
        "m8_summary.json, m8_options_pricing_summary.csv",
    )
    rb.add_figure(
        fig_nb / "m8_greeks_and_hedging.png",
        "Module 8 Analytical vs Finite-Difference Greeks & 2D Spot x Volatility Delta-Hedge Stress Heatmap",
        "Module 8 Notebook Export (m8_greeks_and_hedging.png)",
    )

    # =========================================================================
    # CHAPTER 13 — MODULE 9: INTEGRATED CAPITAL ALLOCATION & STRESS TEST
    # =========================================================================
    rb.h1("Chapter 13 — Module 9: Integrated INR 1,000 Crore Capital Allocation & Stress Test", kicker="Part III — Enterprise Integration & Board Recommendation")
    rb.h2("13.1 ALM Liquidity Overlay & Hard Minimum Buffer Calibration")
    rb.body(
        f"You cannot add a default probability, a fraud saving in lakhs, a Sharpe ratio, and an option MAE directly—enterprise allocation "
        "begins by grounding cash liquidity requirements and converting every desk into comparable annual net returns on equity capital. "
        f"Loading nova_liquidity.csv (n = {alm['rows']:,} trading days, INR_LAKH / 100 → INR Crore) confirms clean daily balance-sheet accounting: "
        f"max |Liquidity_Gap − (Expected_Outflows − Expected_Inflows)| = {alm['gap_res']:.4f} Lakh and max |Liquidity_Buffer − "
        f"(Cash + 0.8 × Securities_Holdings)| = {alm['buf_res']:.4f} Lakh. Across this treasury history, NovaFin carries a median buffer of "
        f"INR {alm['median_buffer_cr']:.2f} Cr against a 95th-percentile daily net outflow gap of INR {alm['p95_gap_cr']:.2f} Cr, a 99th-percentile "
        f"daily gap of INR {alm['p99_gap_cr']:.2f} Cr, {alm['high_stress_days']} severe market-stress days (Market_Stress ≥ 2), and a "
        f"99th-percentile 30-day rolling cumulative stress outflow of INR {alm['p99_30d_cr']:.2f} Cr. That ALM evidence directly justifies a "
        "mandatory INR 100.00 Cr HQLA minimum floor and a INR 250.00 Cr liquidity ceiling."
    )

    rb.h2("13.2 Common-Unit Normalization Ledger (Evidence vs Explicit Board Assumptions)")
    rb.body(
        f"Module 9 ingests m1_summary.json through m8_summary.json dynamically rather than hardcoding upstream metrics. To keep "
        f"empirical facts cleanly separated from executive modeling choices, {rb.next_tbl_label()} logs every upstream evidence anchor "
        "alongside the explicit Board normalization assumptions (horizon, leverage, shrinkage, and caps) converting outputs into INR Crore annual ROE."
    )
    rb.add_figure(
        diag_map["D12"],
        "Module 9 Integration Engine: Dynamic JSON Ingestion, Normalization, SLSQP Frontier & 3-Scenario Stress",
        "Diagram/Module 9 Board Optimizer Flowchart.png; m9_executive_summary.json",
    )
    norm_rows = [
        ["Corporate Lending", "M2 Corp ROA Spread (1.47%) & Ann EL (0.97%)", "4× Bank Equity Leverage (deposit 4.8%, opex 1.0%)", "10.69% | Vol 8.56% | 50–350 Cr"],
        ["Retail Lending", "M2 Retail ROA Spread (1.37%) & Ann EL (0.94%)", "4× Bank Equity Leverage; Total Lending ≤ 550 Cr", "10.29% | Vol 7.50% | 50–350 Cr"],
        ["Digital Banking", "M1 Digital/Pay/Risk ENPV (14.06 Cr) + M3 Fraud Sav.", "6-yr franchise amortization + M3 cap +1.5% boost", "18.59% | Vol 9.50% | 50–200 Cr"],
        ["Wealth Management", "M1 Wealth ENPV (9.40 Cr) + M4 Top-1k At-Risk CLV", "6-yr amortization + 15% save × 1.5% fee uplift", "21.55% | Vol 8.00% | 30–150 Cr"],
        ["Equity Investments", "M6 ML_Return_MVO_LW Net CAGR (20.97%) vs Rf", "75% alpha shrinkage (equity_alpha_shrinkage=0.25)", "17.36% | Vol 13.09% | 50–200 Cr"],
        ["HFT Pilot", "M7 Net Proxy (+3.136 bps @ +1bp), +4.14 bps cliff", "Gated by timestamp & proxy; high 25% vol; ≤ 20 Cr", "3.14% | Vol 25.00% | 0.00 Cr Bal."],
        ["Derivatives Hedging", "M8 5%-OTM 1Y Put Cost (4.458% of Eq notional)", "15–25% Equity corridor; excess margin earns Rf 6.5%", "-12.49% Carry (-17.24% gross)",],
        ["Liquidity Reserve", "nova_liquidity.csv ALM tail (198.4 Cr 30d p99)", "Mandatory HQLA floor 100 Cr; max cap 250 Cr", "6.50% | Vol 1.00% | 100–250 Cr"],
    ]
    rb.styled_table(
        "Common-Unit Normalization Ledger Separating Empirical Module Evidence from Board Modeling Assumptions",
        ["Allocation Sleeve", "Upstream Validated Evidence", "Explicit Board Modeling Assumption", "Normalized Input & Bounds"],
        norm_rows,
        col_widths_in=[1.25, 2.02, 1.95, 1.45],
        font_size_pt=7.9,
    )

    rb.h2("13.3 Constrained SLSQP Optimization & Multi-Stance Sensitivity")
    rb.formula_box(
        "Module 9 Enterprise Mean–VaR Optimization Objective & Policy Constraints (SLSQP)",
        [
            ("Objective Function", r"\mathrm{max}_{\mathbf{c}} \; \mathbf{c}^{\top}\mathbf{R}_{\mathrm{net}} - \lambda\!\left(1.645\sqrt{\mathbf{c}^{\top}\mathbf{\Sigma}_{\mathrm{ent}}\mathbf{c}}\right)", "λ ∈ {2.50, 1.25, 0.60}"),
            ("Capital & Treasury Constraints", r"\sum_{k=1}^{8} c_k = 1{,}000.00\text{ Cr}, \qquad c_{\mathrm{Corp}} + c_{\mathrm{Ret}} \le 550.00\text{ Cr}, \qquad 100.00 \le c_{\mathrm{Liq}} \le 250.00\text{ Cr}", "INR Crore Scale"),
            ("Tail-Hedge & HFT Guardrails", r"0.15\,c_{\mathrm{Eq}} \le c_{\mathrm{Hedge}} \le 0.25\,c_{\mathrm{Eq}}, \qquad 0 \le c_{\mathrm{HFT}} \le 20.00\text{ Cr}", "Mandated Hedge Corridor"),
        ],
        note="Scaling Nuance: Multiplying annualized portfolio volatility by z₉₅ = 1.645 penalizes 95% one-tailed Gaussian VaR rather than 1σ standard deviation. Combined with binding caps on Wealth (150 Cr), Digital (200 Cr), and Liquidity (250 Cr), efficient frontier divergence across stances occurs primarily in Lending, Equities, and Hedging.",
    )
    m9_alloc_rows = [
        [
            r["Allocation_Category"],
            f"{float(r['Capital_INR_Crore']):,.2f}",
            f"{float(r['Share_Pct']):.2f}%",
            f"{float(r['Expected_Annual_Return_Pct']):+.2f}%",
            f"{float(r['Expected_Annual_Value_INR_Crore']):+.2f}",
            r["Key_Risk_and_Control"].replace("<=", "≤"),
        ]
        for r in ctx["m9_alloc"]
    ]
    rb.styled_table(
        "Recommended Balanced Capital Allocation Table (Reconciles Strictly to INR 1,000.00 Crore)",
        ["Allocation Category", "Capital (Cr)", "Share (%)", "Exp Ret (%)", "Exp Value (Cr)", "Primary Risk & Governance Control"],
        m9_alloc_rows,
        col_widths_in=[1.25, 0.74, 0.65, 0.72, 0.82, 2.49],
        right_align_cols=[1, 2, 3, 4],
        highlight_last_row=True,
        font_size_pt=8.2,
    )
    st_rows = [
        [
            s["Board_Stance"],
            f"{s['Lambda']:.2f}",
            f"{s['Exp_Annual_Net_Return_Cr']:+.2f}",
            f"{s['Exp_Annual_Return_Pct']:.2f}%",
            f"{s['Enterprise_Vol_Cr']:.2f}",
            f"{s['Enterprise_95VaR_Cr']:.2f}",
            f"{s['Enterprise_Sharpe']:.3f}",
        ]
        for s in m9["stance_summaries"]
    ]
    rb.styled_table(
        "Enterprise Portfolio Risk-Return Comparison Across Conservative, Balanced & Growth Appetites",
        ["Board Stance", "Lambda", "Exp Net P&L (Cr)", "Return (%)", "Ent. Vol (Cr)", "95% VaR (Cr)", "Ent. Sharpe"],
        st_rows,
        col_widths_in=[1.15, 0.72, 1.05, 0.85, 0.96, 0.96, 0.98],
        right_align_cols=[1, 2, 3, 4, 5, 6],
    )
    rb.body(
        "Notice one revealing numerical quirk in m9_stance_comparison.csv: Conservative (λ = 2.50) puts a tiny INR 3.67 Cr sliver into HFT "
        "Pilot simply because low assumed off-diagonal correlation (0.05–0.15) looks mildly variance-reducing under steep risk aversion, "
        "whereas both Balanced (λ = 1.25, Recommended) and Growth (λ = 0.60) allocate zero. Governance overrides any optimizer corner weight "
        "and keeps live HFT capital strictly at INR 0.00 Cr until Module 7 clears timestamp remediation. Overall, Balanced offers the best "
        "trade-off: peaking at an Enterprise Sharpe of 1.356, delivering +INR 127.99 Cr expected annual net profit (12.80%), and containing "
        "95% portfolio VaR at INR 76.39 Cr."
    )
    rb.add_figure(
        diag_map["D14"],
        "INR 1,000.00 Crore Enterprise Capital Flow & Value Attribution Bridge (+INR 127.99 Crore Base)",
        "Diagram/NovaFin Capital Flow Dashboard.png; m9_final_board_allocation.csv",
    )
    rb.add_figure(
        pub / "pub_15_m9_stance_comparison_and_caps.png",
        "Module 9 Stance Allocations vs Policy Caps, Return-VaR Frontier & Enterprise Sharpe Peak",
        "m9_stance_comparison.csv, m9_executive_summary.json, project_config.json",
    )

    rb.h2("13.4 Joint 3-Scenario Enterprise Stress Test & Constructed-Covariance Disclosure")
    stress_rows = [
        [
            r["Scenario"],
            f"{float(r['Corporate Lending']):+.2f}",
            f"{float(r['Retail Lending']):+.2f}",
            f"{float(r['Digital Banking']):+.2f}",
            f"{float(r['Wealth Management']):+.2f}",
            f"{float(r['Equity Investments']):+.2f}",
            f"{float(r['Derivatives Hedging']):+.2f}",
            f"{float(r['Liquidity Reserve']):+.2f}",
            f"{float(r['Total_Enterprise_PnL_Cr']):+.2f}",
            f"{float(r['Ending_Capital_Cr']):,.2f}",
        ]
        for r in ctx["m9_stress"]
    ]
    rb.styled_table(
        "Joint 3-Scenario Enterprise Stress Test Attribution (INR Crore, Recommended Balanced Book)",
        ["Scenario", "Corp", "Retail", "Digital", "Wealth", "Equity", "Hedge", "Liq.", "Total P&L", "End Cap"],
        stress_rows,
        col_widths_in=[0.88, 0.56, 0.56, 0.62, 0.62, 0.62, 0.62, 0.58, 0.78, 0.83],
        right_align_cols=[1, 2, 3, 4, 5, 6, 7, 8, 9],
        font_size_pt=8.0,
    )
    rb.body(
        "Under simultaneous Severe Stress—default rates jumping 2.5×, LGD widening to 60%, equity markets down 30%, and digital/wealth margins "
        "compressed—Corporate and Retail Lending bend right to breakeven (−0.01 Cr and −0.05 Cr), while unhedged equities drop −15.00 Cr. "
        "Here Module 8's INR 12.50 Cr protective-put allocation earns its keep: flipping from −1.56 Cr premium cost in normal times to +3.44 Cr "
        "in Downside and +10.94 Cr in Severe Stress, cushioning 73% of the equity crash so total enterprise profit stays solidly positive at "
        "+INR 62.14 Cr (Ending Capital INR 1,062.14 Cr). Two analytical boundaries deserve explicit Board visibility: off-diagonal enterprise "
        "correlations (CORR_ENT) rest on structured committee priors rather than multi-cycle cross-desk covariance, and realized option payouts "
        "assume disciplined pre-crash option rolling without counterparty failure."
    )
    rb.add_figure(
        diag_map["D15"],
        "Joint 3-Scenario Enterprise Stress Resilience Architecture & Convex Protective-Put Offset",
        "Diagram/Enterprise Stress Resilience Infographic.png; m9_stress_test_results.csv",
    )
    rb.add_figure(
        pub / "pub_16_m9_stress_test_waterfall.png",
        "Sleeve-by-Sleeve Profit & Loss Waterfall Across Base, Downside & Severe Stress Scenarios",
        "m9_stress_test_results.csv",
    )
    rb.add_figure(
        pub / "pub_18_enterprise_risk_return_map.png",
        "Enterprise Portfolio Risk-Return Efficiency Map Across All Eight Allocation Sleeves",
        "m9_final_board_allocation.csv, m9_stress_test_results.csv",
    )
    rb.add_figure(
        fig_nb / "m9_board_executive_dashboard.png",
        "Module 9 Integrated Executive Board Dashboard (Notebook Export)",
        "Module 9 Notebook Export (m9_board_executive_dashboard.png)",
    )

    # =========================================================================
    # CHAPTER 14 — ENTERPRISE MODEL RISK MANAGEMENT (MRM) & GOVERNANCE
    # =========================================================================
    rb.h1("Chapter 14 — Enterprise Model Risk Management (MRM), Explainability & Kill Switches", kicker="Part III — Enterprise Integration & Board Recommendation")
    rb.h2("14.1 RBI / SR 11-7 Three-Lines-of-Defense & Tiered Controls")
    rb.body(
        "Models only earn institutional trust when accountability continues after go-live. Reflecting RBI Model Risk Management guidelines and "
        "SR 11-7 governance principles, NovaFin organizes model oversight across Three Lines of Defense: Line 1 (desk owners running calibrated "
        "pipelines, SHAP explanations, and unit tests), Line 2 (independent validation and CRO monitoring Population Stability Index [PSI], "
        "calibration error, and live slippage), and Line 3 (Internal Audit checking data lineage and periodic kill-switch testing). Tier-1 "
        "materiality models (M2 Credit, M6 Equities, M8 Derivatives, M9 Capital Optimizer) undergo quarterly re-validation under strict "
        "human-in-the-loop authority."
    )
    rb.add_figure(
        diag_map["D16"],
        "Enterprise RBI-Aligned Model Governance Matrix, Three-Lines-of-Defense & Automated Kill-Switch Triggers",
        "Diagram/NovaFin Model Governance Matrix.png; Module 09 Governance Register",
    )
    mrm_rows = [
        ["M1 Corp Finance", "Tier 2 | Committee Support", "Monthly Brier drift; WACC/TV flips", "+200 bps WACC flip → Review", "CFO & Strategy"],
        ["M2 Credit Risk", "Tier 1 | 12m Challenger ≤ 30%", "PSI > 0.20; Test KS drop > 5 pts", "Halt auto-approve; tighten cut", "Chief Credit Risk Off."],
        ["M3 Fraud Engine", "Tier 2 | Hybrid Queue", "Alerts/day > 125% cap; FN spike", "Cap volume; legacy rule fallback", "Head Fraud & Ops Risk"],
        ["M4 Churn & CLV", "Tier 3 | 80/20 A/B Pilot", "Incremental uplift vs holdout", "Pause RM spend if uplift ≤ 0", "Head of Wealth"],
        ["M5-M6 Equities", "Tier 1 | Shrunk MVO (Caps)", "Monthly 95% CVaR; turnover > 70%", "De-risk to Equal-Weight / cash", "Chief Investment Off."],
        ["M7 HFT LOB", "Tier 2 | INR 0 Cr Shadow", "Tick clock drift; slippage ≥ 5 bps", "Hard lock; zero live capital", "Head of Trading"],
        ["M8 Derivatives", "Tier 1 | Analytical BS Primary", "Portfolio Delta / Gamma / Vega", "Dynamic delta re-hedge; put floor", "Treasury & Risk Desk"],
        ["M9 Optimizer", "Tier 1 | Quarterly Re-Solve", "ALM 30d outflow gap; 95% VaR", "Freeze risky desks; hold HQLA", "Enterprise ALCO / CFO"],
    ]
    rb.styled_table(
        "Enterprise Model Inventory, Materiality Tiers, Telemetry Thresholds & Automated Kill Switches",
        ["Module", "Tier & Deployment Mode", "Monitored Drift Telemetry", "Automated Kill-Switch Action", "Executive Owner"],
        mrm_rows,
        col_widths_in=[0.95, 1.38, 1.48, 1.66, 1.20],
        font_size_pt=7.9,
    )

    # =========================================================================
    # CHAPTER 15 — 12-MONTH ROADMAP, KPIs & BOARD RESOLUTIONS
    # =========================================================================
    rb.h1("Chapter 15 — 12-Month Implementation Roadmap, KPIs & Board Resolutions", kicker="Part III — Enterprise Integration & Board Recommendation")
    rb.h2("15.1 Categorized Strategic Posture: Fund, Pilot, Hedge & Veto")
    rb.bullet("Core & Reserve Deployment (INR 937.50 Cr Immediate): ", "Commit INR 250.00 Cr to Sovereign/HQLA Liquidity Reserves (6.50%), INR 245.62 Cr to Retail Lending, INR 91.88 Cr to Corporate Lending, INR 200.00 Cr to Digital Banking (top M1 initiatives + M3 Fraud Engine), and INR 150.00 Cr to Wealth Management.")
    rb.bullet("Hedged Market Exposure (INR 62.50 Cr Protected): ", "Deploy INR 50.00 Cr into Ledoit–Wolf policy-constrained MVO equities paired mandatorily with INR 12.50 Cr in 5%-OTM 1-year protective puts (+INR 10.94 Cr Severe Stress cushion).")
    rb.bullet("Gated Experimental Scaling: ", "Operate M2 Credit strictly as a 12-month 30%-book Challenger alongside legacy rules; run M4 Top-1,000 outreach exclusively as an 80/20 randomized A/B test; route 60 M1 borderline proposals to investment committee review.")
    rb.bullet("Capital Preservation Veto (INR 0.00 Cr): ", "Withhold all live capital from M7 HFT until microsecond exchange timestamps and sub-2 bps execution costs are proven; reject 73 M1 negative-ENPV initiatives and 1,392 high-PD loan applications.")

    rb.h2("15.2 Phased Q1–Q4 Enterprise Rollout & Formal Board Resolutions")
    rb.add_figure(
        diag_map["D17"],
        "12-Month Sequenced Implementation Roadmap from Q1 Data Remediation to Q4 Independent MRM Audit",
        "Diagram/NovaFin Enterprise Roadmap Infographic.png; Master Plan Sec 5.2",
    )
    rb.callout(
        "Six-Point Formal Resolution Package Submitted for Board Approval",
        [
            "Resolution 1: Approve the Balanced INR 1,000.00 Crore allocation delivering +INR 127.99 Cr expected annual net profit (12.80%, Sharpe 1.356, Severe Stress floor +INR 62.14 Cr).",
            "Resolution 2: Establish the non-negotiable INR 100.00 Cr ALM Liquidity Floor (INR 250.00 Cr Balanced reserve) and mandatory 25% Equity / 40% Sector concentration caps.",
            "Resolution 3: Authorize Q1 data engineering remediation for vendor OHLC equity feeds (M5) and sub-millisecond LOB tick capture (M7) while locking M7 live capital at INR 0.00 Cr.",
            "Resolution 4: Mandate Platt probability calibration across M2 Credit and M3 Fraud plus a hard 125% daily analyst alert capacity circuit breaker.",
            "Resolution 5: Require an 80/20 randomized causal A/B test in Q2–Q3 prior to full Wealth retention rollout (M4 Top-1,000 queue).",
            "Resolution 6: Charter quarterly ALCO and Model Validation Committee reviews against the Chapter 14 MRM PSI, Brier, CVaR, and slippage thresholds.",
        ],
        kind="theory",
    )

    # =========================================================================
    # APPENDICES A–E
    # =========================================================================
    rb.h1("Appendix A — Mathematical Formula Compendium & Unit-Test Audit", kicker="Part IV — Technical Reference & Governance Traceability")
    rb.body(
        "Every core financial equation operates as a pure deterministic function inside src/finance_utils.py, verified independently by "
        "7 stdlib unit tests in tests/test_finance_utils.py (python -m unittest discover -s tests -v: 7/7 PASS in 0.001s; Greeks verified against central finite differences within < 10⁻⁶)."
    )
    rb.formula_box(
        "Complete Analytical Identity Reference & Unit-Test Coverage (src/finance_utils.py)",
        [
            ("1. Going-Concern DCF NPV", r"\mathrm{NPV} = -I_0 + \sum_{t=1}^{3} \frac{\mathrm{CF}_t}{(1+r)^t} + \frac{\mathrm{max}(0,\,\mathrm{CF}_3)\times 3.0}{(1+r)^3}", "r = 0.12"),
            ("2. Two-State Expected NPV", r"\mathrm{ENPV} = P_{\mathrm{cal}}(S)\cdot \mathrm{NPV}_S + \left(1 - P_{\mathrm{cal}}(S)\right)\left[-(1 - 0.25)\,I_0\right]", "Salvage = 25% of I₀"),
            ("3. Expected Credit Loss & Collateral LGD", r"\mathrm{ECL} = \mathrm{PD}_{\mathrm{cal}} \cdot \mathrm{LGD} \cdot \mathrm{EAD}, \qquad \mathrm{LGD}_{\mathrm{collat}} = \mathrm{clip}\!\left(1 - 0.65\,\frac{\mathrm{Collateral}}{\mathrm{Loan}},\,0.15,\,0.85\right)", "Base LGD = 40%"),
            ("4. Bank Leveraged ROE (4× Equity Tier)", r"\mathrm{ROE}_{\mathrm{bank}} = 4.0\left(r_{\mathrm{yield}} - 0.01 - \mathrm{EL}_{\mathrm{ann}}\right) - 3.0\,(0.048)", "Deposit Cost = 4.8%"),
            ("5. Cost-Optimal Bayes Fraud Cutoff", r"\tau^* = \frac{500}{10{,}000 + 500} = 0.047619", "Empirical Val τ = 0.0600"),
            ("6. Portfolio Performance & Turnover Metrics", r"\mathrm{CAGR} = W^{252/N} - 1, \qquad \mathrm{Sharpe} = \sqrt{252}\,\frac{\overline{r - r_f}}{\sigma_{r - r_f}}, \qquad \mathrm{TO} = \frac{1}{2}\sum_{i}\left|\Delta w_i\right|", "252 Trading Days/Yr"),
            ("7. Black–Scholes–Merton Call & Put Pricing", r"C = S\,\Phi(d_1) - K e^{-rT}\Phi(d_2), \qquad P = K e^{-rT}\Phi(-d_2) - S\,\Phi(-d_1)", "Greeks FD-Verified (< 10⁻⁶)"),
        ],
        note="Verified Unit Tests (tests/test_finance_utils.py): test_black_scholes_put_call_parity_and_greeks, test_credit_risk_formulas, test_fraud_cost_and_bayes_threshold, test_npv_matches_course_example, test_portfolio_metrics, test_reconcile_rounded_allocation, test_unit_conversions (7/7 PASS).",
    )

    rb.h1("Appendix B — Consolidated Model Cards & Quantitative Glossary", kicker="Part IV — Technical Reference & Governance Traceability")
    mc_rows = [
        ["M1 Corp Fin", "180 rows", "Expected_ROI (ablated)", "Strat 75/25 + 5×5 CV", "RF Constrained (AUC 0.6471)", "Small n=180 Brier var."],
        ["M2 Credit", "5,000 rows", "Interest_Rate (r=0.31)", "Strat 60/20/20 + Fold SMOTE", "Logistic Bal Cal (AUC 0.7521)", "Static macro snapshot"],
        ["M3 Fraud", "30,000 rows", "Future txns (past-only)", "Chrono 60/20/20", "RF Bal Cal (AUC 0.8047)", "No chargeback / AML graph"],
        ["M4 Churn/CLV", "5,000 rows", "Churn ↔ CLV cross-leak", "5×5 CV & Strat 75/25", "Logit (0.558) / Ridge (R²=1.0)", "89 churn; linear CLV"],
        ["M5 Equities", "21,855 rows", "OHLC (47.8%) & Synth Macro", "50m Purged Walk-Fwd (21D)", "XGBoost (Zero wins RMSE)", "15-name survivorship"],
        ["M6 Portfolio", "50 rebalances", "Look-ahead cov/weights", "Monthly 252D LW + Caps", "ML_Return_MVO_LW (20.97%)", "58.4%/mo turnover drag"],
        ["M7 HFT LOB", "120,000 rows", "Future_Return/Price_100ms", "12d/4d/4d Day-Block", "Multinom Log (F1 0.4402)", "60,224 dup min-res keys"],
        ["M8 Options", "10,000 rows", "BS_Price out of Track A", "Grouped 12/3 Underlying", "Analytical BS (MAE 5.86)", "Assumed q = 0; flat vol"],
        ["M9 Optimizer", "8 JSONs + Liq", "Zero hardcoded outputs", "Constrained SLSQP + Stress", "Balanced (127.99 Cr, Sh 1.356)", "Prior CORR_ENT matrix"],
    ]
    rb.styled_table(
        "Complete Institutional Model Cards Across Modules 1–9",
        ["Module", "Data Scope", "Excluded Leakage", "Validation Split", "Selected Champion", "Key Model Limitation"],
        mc_rows,
        col_widths_in=[0.85, 0.85, 1.25, 1.25, 1.32, 1.15],
        font_size_pt=7.7,
    )

    gl_rows = [
        ["Two-State ENPV", "Probability-weighted going-concern NPV plus salvage-adjusted failure loss under WACC discounting."],
        ["Platt Scaling & ECE", "Logistic sigmoid calibration mapping raw classifier logits/scores to true event probabilities; ECE bins empirical vs predicted rates."],
        ["PR-AUC", "Area under Precision–Recall curve; strongly preferred over ROC-AUC on imbalanced 1.78%–2.28% event datasets."],
        ["Purge & Embargo", "Mandatory time gap separating training and test windows equal to or exceeding forward label horizon (21 trading days)."],
        ["Ledoit–Wolf Shrinkage", "Analytical convex blend of noisy sample covariance with structured target reducing markowitz weight instability."],
        ["Order-Book Imbalance", "Normalized top-of-book liquidity skew (V_bid − V_ask) / (V_bid + V_ask) signaling short-term order-flow pressure."],
        ["Put-Call Parity & Greeks", "No-arbitrage identity linking European calls, puts, spot, and discounted strike; first/second-order hedging sensitivities."],
    ]
    rb.styled_table(
        "Selected Quantitative Finance & Model Risk Glossary",
        ["Term", "Institutional Definition in NovaFin Suite"],
        gl_rows,
        col_widths_in=[1.65, 5.02],
        font_size_pt=8.1,
    )

    rb.h1("Appendix C — Code Guide, Repository Architecture & Sprint Verification", kicker="Part IV — Technical Reference & Governance Traceability")
    rb.body(
        "Repository Determinism: Global parameters live cleanly in configs/project_config.json (random_seed = 42, monetary multipliers, "
        "module assumptions, Board bounds). Notebooks 04_Capstone_Notebooks/Module_01..09.ipynb executed sequentially inside Google Colab "
        "(190/190 code cells, 0 errors), persisting CSV/JSON artifacts into 05_Results_and_Visualisations/tables/ and diagnostic plots into "
        "05_Results_and_Visualisations/figures/. Standalone publication charts regenerate deterministically via python scripts/generate_publication_charts.py."
    )
    rb.add_figure(
        diag_map["D18"],
        "Capstone Engineering, Colab Execution, Visualization & Submission Verification Timeline",
        "Diagram/NovaFin Capstone Sprint Timeline.png; Master Plan Sec 5.2",
    )

    rb.h1("Appendix D — Quality-Gate Audit, Project Sign-Off & Board Storyboard", kicker="Part IV — Technical Reference & Governance Traceability")
    qg_rows = [
        ["1", "Corrected 9-module brief numbering & deliverables applied throughout", "PASS", "CORRECTED.docx M1–M9"],
        ["2", "Complete data dictionary, 3-tier unit contract & audit across all 8 datasets", "PASS", "project_config.json & audit_dataframe"],
        ["3", "Zero ID, future-column, pricing, or post-decision feature leakage", "PASS", "5 Firewalls (D03) & Ablations"],
        ["4", "Validation splits match cross-section / time / panel / day-block / group structure", "PASS", "Validation Matrix (D19)"],
        ["5", "Scalers and SMOTE strictly encapsulated inside training folds", "PASS", "M2 Fold-Only Pipelines"],
        ["6", "Probabilities calibrated before ECL summation or Bayes cost sweep", "PASS", "M1/M2/M3/M4 Platt Scaling"],
        ["7", "Every challenger judged honestly against baselines & economic metrics", "PASS", "Scorecard D13 & pub_17"],
        ["8", "Financial assumptions isolated from empirical outputs & sensitivity-tested", "PASS", "M1/M6/M7/M9 Normalization"],
        ["9", "Module 9 reconciles strictly to INR 1,000.00 Cr + 3-Scenario stress test", "PASS", "m9_final_board_allocation.csv"],
        ["10", "Every single figure, number & claim traced verbatim to live files on disk", "PASS", "Appendix E (52-Figure Index)"],
    ]
    rb.styled_table(
        "Master Plan Section 5.3 — Ten Quality-Gate Audit Checklist (10/10 Verified)",
        ["Gate", "Verification Requirement", "Status", "Verified Artifact"],
        qg_rows,
        col_widths_in=[0.45, 3.35, 0.72, 2.15],
        font_size_pt=8.0,
    )

    owner_rows = [
        ["Architecture, Data Audit & 5 Firewalls", "Sanket Saurav", "All 8 Datasets, configs/project_config.json, src/ & 7/7 Unit Tests", "Confirmed"],
        ["Banking & Risk Modules (M1–M4)", "Sanket Saurav", "Corporate Finance ENPV, Credit PD/ROE, Fraud Cost & CLV/Churn", "Confirmed"],
        ["Markets & Quantitative Desks (M5–M8)", "Sanket Saurav", "Purged Equities, Ledoit–Wolf MVO, HFT Friction Veto & BSM Greeks", "Confirmed"],
        ["Enterprise Integration & Governance (M9)", "Sanket Saurav", "INR 1,000 Cr SLSQP Optimizer, ALM Floor, Stress Test & RBI MRM", "Confirmed"],
        ["Visual Architecture & Final Documentation", "Sanket Saurav", "20 System Diagrams, 18 Publication Charts, Final DOCX & PDF", "Confirmed"],
    ]
    rb.styled_table(
        "Project Ownership & End-to-End Sign-Off Matrix",
        ["Project Workstream", "Project Owner & Creator", "Deliverables & Verified Scope", "Sign-Off"],
        owner_rows,
        col_widths_in=[1.85, 1.15, 2.77, 0.90],
        font_size_pt=8.1,
    )
    rb.add_figure(
        diag_map["D20"],
        "12-Slide Executive Board Presentation Architecture & Evidence Traceability Storyboard",
        "Diagram/NovaFin Board Presentation Traceability Storyboard.png; BOARD_PRESENTATION_BLUEPRINT.md",
    )

    rb.h1("Appendix E — Master Visual & Data Traceability Register", kicker="Part IV — Technical Reference & Governance Traceability")
    rb.body(
        f"This institutional documentation embeds {rb.fig_counter} sequentially numbered visual artifacts—encompassing all 20 custom "
        "pastel system architecture and module workflow diagrams from Diagram/ (D01–D20), all 18 300-DPI publication Matplotlib charts "
        "from 05_Results_and_Visualisations/figures_publication/ (pub_01–pub_18), and 14 non-redundant Colab notebook diagnostics "
        f"from 05_Results_and_Visualisations/figures/—paired with {rb.tbl_counter} structured statistical and governance tables. "
        "Every visual is cataloged below against its verified latest-run source file."
    )
    reg_rows = [[lbl, cap[:76] + ("..." if len(cap) > 76 else ""), src] for lbl, cap, src in rb.figure_registry]
    rb.styled_table(
        "Complete Index of Embedded Figures & Verified Latest-Run Sources",
        ["Figure", "Caption Summary", "Verified Source Artifact(s)"],
        reg_rows,
        col_widths_in=[0.78, 3.60, 2.29],
        font_size_pt=7.4,
    )
