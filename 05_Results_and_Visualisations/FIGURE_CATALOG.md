# NovaFin MLF Capstone — Unified Figure Catalog (48 Figures)

All visual figures below are generated strictly from the **latest executed run** (`05_Results_and_Visualisations/tables/`, `20-11-2026`, `seed=42`).  
- **`figures/` (30 PNGs):** Original notebook-exported charts produced directly by Google Colab execution of Modules 1–9 (preserved untouched).  
- **`figures_publication/` (18 PNGs):** Newly generated 300-DPI executive Matplotlib figures via [`scripts/generate_publication_charts.py`](file:///d:/ePGD_AI_DS/S3_MLF/MLF_CapstoneProject_v2/scripts/generate_publication_charts.py), styled in NovaFin's locked editorial palette (`#F7F8F4` / `#246B4D` / `#43A86B` / `#D6AA55`).

---

## Part 1 — Publication-Grade Matplotlib Suite (`05_Results_and_Visualisations/figures_publication/`, 18 Charts)

| File | Module | Exact Source Tables | Master Plan Required-Evidence Covered | Report Ch. | Board Slide |
|---|---|---|---|---|---|
| `pub_01_m1_bu_economics_and_decisions.png` | M1 | `m1_business_unit_summary.csv`, `m1_initiative_decisions.csv` | BU performance, Fund/Review/Reject counts, Dual-horizon DCF shift (`TV=0` vs `TV=3.0x`) | Ch 6 | Slide 4 |
| `pub_02_m1_model_comparison_tradeoff.png` | M1 | `m1_summary.json` | 6-model holdout ROC-AUC / PR-AUC vs Brier calibration penalty (`n=45`) | Ch 6 | Slide 4 |
| `pub_03_m2_credit_model_calibration_impact.png` | M2 | `m2_summary.json` | Pre- vs post-calibration Brier dumbbell (`0.2109 -> 0.1377`) + ROC/KS | Ch 7 | Slide 5 |
| `pub_04_m2_ecl_concentration_and_decisions.png` | M2 | `m2_loan_decisions.csv`, `m2_summary.json` | PD-band ECL concentration (`53.3%` in Very High), Base 40% vs Collat-Adj LGD, Approve/Review/Reject | Ch 7 | Slide 5 |
| `pub_05_m3_fraud_cost_and_model_lift.png` | M3 | `m3_summary.json` | Supervised vs IsoForest matched-alert recall & cost (`@2.5%/5%/10%`) + `₹5.25L` test savings | Ch 8 | Slide 5 |
| `pub_06_m3_fraud_temporal_and_segment_profile.png` | M3 | `m3_fraud_alert_queue.csv` | Fraud & alert rate by Transaction Type, Merchant Category, Location & Amount Band | Ch 8 | Slide 5 |
| `pub_07_m4_churn_vs_clv_diagnostics.png` | M4 | `m4_summary.json`, `m4_customer_prioritization.csv` | Rare-event Churn 5×5 CV AUC (`0.5582 ± 0.078`), CLV RMSE & Actual-vs-Pred parity | Ch 9 | Slide 4 |
| `pub_08_m4_quadrant_and_top1000_lift.png` | M4 | `m4_customer_prioritization.csv`, `m4_summary.json` | 2×2 Retention Quadrant (`Protect/Priority/Maintain/Low-Cost`) + Top-1,000 `42.5%` lift curve | Ch 9 | Slide 4 |
| `pub_09_m5_walkforward_ic_and_deciles.png` | M5 | `m5_summary.json`, `m5_oos_return_forecasts.csv` | OOS RMSE (`Zero_Baseline` wins), 50-month Rank IC series, Top-5 vs Mid-5 vs Bot-5 spread | Ch 10 | Slide 6 |
| `pub_10_m6_risk_return_frontier_and_metrics.png` | M6 | `m6_portfolio_backtest_metrics.csv` | Volatility-vs-Net-CAGR frontier + Gross-vs-Net CAGR & `15 bps` tx drag | Ch 11 | Slide 6 |
| `pub_11_m6_portfolio_weights_and_concentration.png` | M6 | `m6_portfolio_weights_history.csv`, `m6_portfolio_backtest_metrics.csv` | Weight evolution (`ML_Return_MVO_LW` vs Unconstrained Markowitz) + Effective-N & max cap | Ch 11 | Slide 6 |
| `pub_12_m7_hft_model_and_friction_cliff.png` | M7 | `m7_summary.json`, `m7_hft_signal_summary.csv` | 3-class Macro-F1 / Bal Acc + Net bps & cumulative P&L friction cliff (`~4.14 bps` break-even) | Ch 12 | Slide 7 |
| `pub_13_m8_options_pricing_benchmark.png` | M8 | `m8_summary.json`, `m8_options_pricing_summary.csv` | Unseen-underlying MAE/RMSE (`BS` beats `Track B` & `Track A`) + 1Y Put payoff floor | Ch 13 | Slide 7 |
| `pub_14_m9_board_allocation_and_value.png` | M9 | `m9_final_board_allocation.csv`, `m9_executive_summary.json` | Final `₹1,000.00 Cr` sleeve weights & `+₹127.99 Cr` (`12.80%`) annual value bridge | Ch 1, 14 | Slide 1, 9 |
| `pub_15_m9_stance_comparison_and_caps.png` | M9 | `m9_stance_comparison.csv`, `m9_executive_summary.json`, `project_config.json` | Conservative / Balanced / Growth vs policy upper caps + Sharpe & 95% VaR strip | Ch 14 | Slide 9 |
| `pub_16_m9_stress_test_waterfall.png` | M9 | `m9_stress_test_results.csv` | Base / Downside / Severe Stress sleeve P&L attribution + Put Hedge offset (`+₹10.94 Cr`) | Ch 14 | Slide 8 |
| `pub_17_cross_module_ml_vs_baseline_scorecard.png` | M1–M8 | `m1_summary.json` – `m8_summary.json` | Honest baseline vs best ML verdict & deployment tier across all 8 analytical modules | Ch 1, 15 | Slide 3, 12 |
| `pub_18_enterprise_risk_return_map.png` | M9 | `m9_final_board_allocation.csv`, `m9_stress_test_results.csv` | Enterprise portfolio map: Base yield vs Severe Stress resilience across funded sleeves | Ch 14 | Slide 8, 9 |

---

## Part 2 — Notebook-Exported Colab Figures (`05_Results_and_Visualisations/figures/`, 30 Charts)

| File | Module | Analytical Role | Report Chapter |
|---|---|---|---|
| `m1_eda_overview.png` | M1 | Investment, Expected ROI, Risk Rating & Business Unit EDA distributions | Ch 5, 6 |
| `m1_roc_pr_calibration.png` | M1 | Holdout ROC, Precision-Recall & Calibration curves across 6 models | Ch 6 |
| `m1_confusion_matrix.png` | M1 | Holdout confusion matrix for `Random_Forest_Constrained` | Ch 6 |
| `m1_explainability_coef_perm.png` | M1 | Logistic scorecard coefficients & RF permutation importance | Ch 6 |
| `m1_shap_summary.png` | M1 | Supporting SHAP beeswarm for initiative success drivers | Ch 6 |
| `m1_sensitivity_and_decisions.png` | M1 | WACC/TV/Recovery sensitivity grid & Fund/Review/Reject breakdown | Ch 6 |
| `m2_eda_credit_risk.png` | M2 | Default rate by segment, credit score, DTI & collateral coverage | Ch 5, 7 |
| `m2_roc_pr_calibration.png` | M2 | Credit risk ROC, PR & Platt calibration reliability curves | Ch 7 |
| `m2_shap_summary.png` | M2 | SHAP feature drivers (`Credit_Score`, `DTI`, `Past_Default`, `LTI`) | Ch 7 |
| `m2_pd_bands_and_ecl.png` | M2 | PD risk bands & Expected Credit Loss distribution | Ch 7 |
| `m3_eda_fraud.png` | M3 | Temporal fraud rate & amount/channel distributions | Ch 5, 8 |
| `m3_supervised_vs_isoforest_pr.png` | M3 | Supervised PR curves vs Isolation Forest benchmark | Ch 8 |
| `m3_cost_threshold_and_cm.png` | M3 | Validation cost-vs-threshold sweep & locked test confusion matrix | Ch 8 |
| `m3_shap_summary.png` | M3 | Fraud SHAP drivers (past-only velocity & amount-ratio features) | Ch 8 |
| `m4_eda_churn_clv.png` | M4 | Churn prevalence (`1.78%`) & CLV distribution across balances/AUM | Ch 5, 9 |
| `m4_churn_roc_pr_cal.png` | M4 | Churn ROC, PR & probability calibration curves | Ch 9 |
| `m4_clv_diagnostics.png` | M4 | CLV regression actual-vs-predicted & quartile residual plots | Ch 9 |
| `m4_clv_shap_summary.png` | M4 | CLV SHAP summary (`Total_AUM`, `Investment`, `Account`, `Loan_Balance`) | Ch 9 |
| `m4_quadrant_and_top1000.png` | M4 | 2×2 Churn/CLV quadrant & Top-1,000 retention list summary | Ch 9 |
| `m5_eda_equities.png` | M5 | 15-ticker panel coverage, returns, volatility & OHLC audit summary | Ch 5, 10 |
| `m5_rank_ic_and_top5.png` | M5 | 50-month Rank IC & Top-5 vs Equal-Weight 15 performance | Ch 10 |
| `m5_shap_summary.png` | M5 | Equity return model SHAP feature importance | Ch 10 |
| `m6_portfolio_backtest_overview.png` | M6 | Cumulative wealth, drawdown, turnover & strategy comparison | Ch 11 |
| `m7_eda_microstructure.png` | M7 | Order-book spread, OBI, arrival/cancel rates & class balance | Ch 5, 12 |
| `m7_confusion_matrix.png` | M7 | 3-class (`DOWN`, `NO_MOVE`, `UP`) test confusion matrix | Ch 12 |
| `m7_feature_importance.png` | M7 | Top microstructure predictors (`OBI_L1`, `Microprice_Diff`, `Spread`) | Ch 12 |
| `m7_friction_sensitivity.png` | M7 | HFT signal proxy cumulative P&L across `0–10 bps` friction grid | Ch 12 |
| `m8_bs_residual_analysis.png` | M8 | Black-Scholes vs ML residuals across moneyness & maturity buckets | Ch 13 |
| `m8_greeks_and_hedging.png` | M8 | Analytical vs finite-diff Greeks & 2D Spot×Vol delta-hedge heatmap | Ch 13 |
| `m9_board_executive_dashboard.png` | M9 | 4-panel Board Capital Allocation, Stances & Stress Dashboard | Ch 1, 14 |
