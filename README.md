# NovaFin Group — ML-Driven Enterprise Financial Strategy, Risk & Decision Support

**IIT Bombay ePGD AI & Data Science — Machine Learning for Finance (MLF) Capstone Project**  
**Project Owner & Creator:** Sanket Saurav  
**Authoritative Blueprint:** Corrected 9-Module Assignment Brief (`NovaFin_Group_Capstone_Project_CORRECTED.docx`) & Approved Master Plan (`NovaFin_MLF_Capstone_Master_Plan.docx`)

---

## 1. Central Board Question & Decision Chain

The NovaFin Group Board has authorized **₹1,000 crore of incremental capital**. Rather than building isolated predictive models, this nine-module notebook suite implements one coherent enterprise decision chain:

> **Data $\rightarrow$ ML Prediction $\rightarrow$ Financial Metric $\rightarrow$ Risk Assessment $\rightarrow$ Business Decision**

Every module runs a standardized **Data-Quality Gate**, starts from interpretable financial and ML baselines, applies data-structure-appropriate validation (stratified, chronological, walk-forward purged, day-block, or grouped by underlying), calibrates probabilities before economic calculations, and exports structured decision tables (`05_Results_and_Visualisations/tables/`) that flow dynamically into **Module 9**.

---

## 2. Repository Architecture

```text
MLF_CapstoneProject_v2/
├── README.md                                  # This guide
├── requirements.txt                           # Python package dependencies
├── configs/
│   └── project_config.json                    # Single source of truth: seed=42, unit dictionary, financial & cost assumptions
├── src/
│   ├── __init__.py
│   ├── data_utils.py                          # Colab/Drive/local path resolver, .csv/.zip/_csv_to_txt.txt loader, Data-Quality Gate
│   ├── finance_utils.py                       # Unit-tested NPV, Expected NPV, ECL, Fraud cost, Portfolio metrics/VaR, Black-Scholes & Greeks
│   └── eval_utils.py                          # Shared metrics (ROC-AUC, PR-AUC, KS, Gini, Brier), version-safe calibration, plot styling
├── 03_Datasets/
│   └── DATASET_INSTRUCTIONS.md                # Where to place the 7 core CSVs (+ optional nova_liquidity.csv)
├── 04_Capstone_Notebooks/
│   ├── Module_01_Corporate_Finance_Strategic_Capital_Allocation.ipynb
│   ├── Module_02_Credit_Risk_Corporate_Retail_Lending.ipynb
│   ├── Module_03_Fraud_Detection_Supervised_and_Anomaly.ipynb
│   ├── Module_04_Customer_Analytics_Churn_and_CLV.ipynb
│   ├── Module_05_Equity_Markets_ML_Investment_Strategy.ipynb
│   ├── Module_06_Portfolio_Optimization_and_Backtesting.ipynb
│   ├── Module_07_HFT_Orderbook_Direction_and_Signal_Backtest.ipynb
│   ├── Module_08_Derivatives_Options_Pricing_and_Greeks.ipynb
│   └── Module_09_Integrated_Capital_Allocation_Board_Recommendation.ipynb
├── 05_Results_and_Visualisations/
│   ├── FIGURE_CATALOG.md                      # Catalog of diagnostic & publication figures
│   ├── tables/                                # Verified CSV decision tables & m1..m9 JSON summaries
│   ├── figures/                               # Colab runtime diagnostic PNG charts (30 plots)
│   └── figures_publication/                   # Publication 300-DPI Matplotlib charts (18 charts)
├── 06_Final_Report/
│   ├── NovaFin_MLF_Capstone_Final_Report.docx # Final report (54 pages, 52 figures, 33 tables, 19 OMML equations)
│   └── NovaFin_MLF_Capstone_Final_Report.pdf  # Print-ready PDF exported via Microsoft Word
├── Diagram/                                   # 20 pastel architecture & workflow diagrams (D01–D20)
├── scripts/
│   ├── generate_publication_charts.py         # Rebuilds pub_01–pub_18 charts from latest tables/
│   ├── report_styles.py                       # White-paper pastel DOCX theme & native OMML math converter
│   ├── report_chapters_1_to_4.py              # Cover, Front Matter & Chapters 1–4
│   ├── report_chapters_5_to_10.py             # Chapters 5–10 (Modules 1–6)
│   ├── report_chapters_11_to_15_and_app.py    # Chapters 11–15 (Modules 7–9, MRM, Roadmap) & Appendices A–E
│   └── build_final_report.py                  # Final Report DOCX orchestrator
└── tests/
    └── test_finance_utils.py                  # Unit tests verifying core financial formulas (7/7 PASS)
```

---

## 3. Notebook Execution Order & Cross-Module Dependencies

| Step | Notebook | Primary Dataset | Validation Strategy | Key Exported Handoffs |
|---:|---|---|---|---|
| **1** | `Module_01_Corporate_Finance_Strategic_Capital_Allocation.ipynb` | `strategic_initiatives.csv` (180 rows) | Locked Stratified 75/25 + Repeated Stratified 5×5 CV | `m1_initiative_decisions.csv`, `m1_summary.json` |
| **2** | `Module_02_Credit_Risk_Corporate_Retail_Lending.ipynb` | `nova_loans.csv` (5,000 rows) | Stratified 60/20/20 + `Interest_Rate` ablation + fold-only SMOTE | `m2_loan_decisions.csv`, `m2_summary.json` |
| **3** | `Module_03_Fraud_Detection_Supervised_and_Anomaly.ipynb` | `nova_transactions.csv` (30,000 rows) | Strict Chronological 60/20/20 + past-only features + ₹10k/₹500 cost curve | `m3_fraud_alert_queue.csv`, `m3_summary.json` |
| **4** | `Module_04_Customer_Analytics_Churn_and_CLV.ipynb` | `nova_customers.csv` (5,000 rows; 89 churn) | Stratified 75/25 + Repeated 5×5 CV; strict Churn/CLV feature separation | `m4_top1000_retention_list.csv`, `m4_summary.json` |
| **5** | `Module_05_Equity_Markets_ML_Investment_Strategy.ipynb` | `nova_market_data.csv` (21,855 rows) | Expanding Walk-Forward + 21D Purge/Embargo (Close/Volume only; OHLC excluded) | `m5_oos_return_forecasts.csv` (**required by M6**), `m5_summary.json` |
| **6** | `Module_06_Portfolio_Optimization_and_Backtesting.ipynb` | `nova_market_data.csv` + `m5_oos_return_forecasts.csv` | Monthly Walk-Forward Backtest (Ledoit–Wolf shrinkage, caps, 15 bps/leg cost) | `m6_portfolio_backtest_metrics.csv`, `m6_summary.json` |
| **7** | `Module_07_HFT_Orderbook_Direction_and_Signal_Backtest.ipynb` | `nova_hft_orderbook.csv` (120,000 rows) | Full `Trading_Day` Block Split (12d/4d/4d); `FLAT->NO_MOVE`; future cols quarantined | `m7_hft_signal_summary.csv`, `m7_summary.json` |
| **8** | `Module_08_Derivatives_Options_Pricing_and_Greeks.ipynb` | `nova_options.csv` (10,000 rows) | Grouped Split by `Underlying` (12 train / 3 test); Track A standalone + Track B hybrid | `m8_options_pricing_summary.csv`, `m8_summary.json` |
| **9** | `Module_09_Integrated_Capital_Allocation_Board_Recommendation.ipynb` | `m1_summary.json` … `m8_summary.json` + optional `nova_liquidity.csv` | Constrained ₹1,000 Cr Optimizer + 3-Scenario Joint Stress Test | `m9_final_board_allocation.csv`, `m9_stress_test_results.csv`, `m9_executive_summary.json` |

### Strict Execution Dependency Rules
- **Modules 1, 2, 3, 4, 7, and 8** can be executed in any order.
- **Module 5 MUST run before Module 6** (`Module 6` consumes `m5_oos_return_forecasts.csv`).
- **Modules 1–8 MUST all run before Module 9** (`Module 9` dynamically ingests `m1_summary.json` through `m8_summary.json` with zero hardcoded fabricated results).

---

## 4. Monetary Unit Dictionary & Critical Data-Audit Safeguards

All datasets are synthetic educational datasets (`random_seed = 42`). Because the raw README's broad INR-lakh note does not match the raw numeric scales of every file, this suite enforces an explicit per-dataset unit dictionary (`configs/project_config.json`):

- **INR Lakh (`/ 100` to Crore):** `strategic_initiatives.csv`, optional `nova_liquidity.csv`
- **Raw INR (`/ 1e7` to Crore):** `nova_loans.csv`, `nova_transactions.csv`, `nova_customers.csv`
- **INR per Share:** `nova_market_data.csv`, `nova_hft_orderbook.csv`, `nova_options.csv`
- **Rate / Volatility Convention:** `nova_options.csv` uses annualized **decimals** (e.g., `0.065`, `0.24`), whereas `strategic_initiatives.csv`, `nova_loans.csv`, `nova_market_data.csv`, and `nova_liquidity.csv` express `Interest_Rate` in **percentage points** (e.g., `6.5`–`19.4`).

Key safeguards built directly into code:
- **M5 OHLC integrity:** Only ~47.8% of `nova_market_data.csv` rows satisfy `High >= max(Open, Close, Low)` and `Low <= min(Open, Close, High)`; intraday OHLC range indicators are therefore excluded.
- **M5 Cross-ticker macro variance:** `Market_Return`, `GDP_Growth`, `Interest_Rate`, and `VIX` vary across tickers on the same date and are tested strictly in a labelled synthetic-covariate ablation.
- **M7 HFT timestamp resolution:** `Timestamp` has minute resolution with ~60,224 repeated `(Timestamp, Stock)` keys; `Trading_Day` is parsed strictly as `%d-%m-%Y`; `Future_Return_100ms` and `Future_Price_100ms` are hard-quarantined from features; Task 2 is explicitly labelled a **short-horizon signal proxy**.

---

## 5. How to Run in Google Colab

1. **Upload the project folder to Google Drive** (recommended path: `MyDrive/NovaFin_MLF_Capstone/`).
2. **Place the raw datasets in `03_Datasets/`** — the loader (`src/data_utils.py`) automatically recognizes:
   - Canonical `.csv` names (`nova_loans.csv`, etc.),
   - Compressed `nova_hft_orderbook.zip`, **or**
   - Faculty text-export filenames (`MLF_Machine Learning for Finance_*_csv_to_txt.txt`).
   *(Note: Use the single master HFT export or `.zip`, never the 7 split part files simultaneously.)*
3. **Open any notebook in Google Colab** from Google Drive.
   - Cell 1 automatically mounts Google Drive, detects `PROJECT_ROOT`, adds `src/` to `sys.path`, and installs only missing optional packages (`shap`, `xgboost`, `lightgbm`, `imbalanced-learn`).
   - If you store the folder at a custom Google Drive path, simply uncomment and set:
     ```python
     os.environ["NOVAFIN_PROJECT_ROOT"] = "/content/drive/MyDrive/<Your_Folder_Name>"
     ```
4. **Run All Cells** in order (Modules 1–8, then Module 9).
5. **Review Outputs:** All executed `.ipynb` notebooks (with outputs intact), exported tables (`05_Results_and_Visualisations/tables/`), and rendered diagnostics (`05_Results_and_Visualisations/figures/`) are already committed in this repository for direct reproducibility.

---

## 6. Verified Headline Results (Latest Run, `seed = 42`)

All 9 notebooks (`190/190` code cells) have been executed cleanly in Google Colab with zero errors, and `tests/test_finance_utils.py` passes **7/7** unit tests.

- **Board Capital Mandate:** `₹1,000.00 Cr` reconciled exactly across 8 sleeves (`Balanced` recommended stance: `₹91.88 Cr` Corporate Lending, `₹245.62 Cr` Retail Lending, `₹200.00 Cr` Digital Banking, `₹150.00 Cr` Wealth Management, `₹50.00 Cr` Equity Investments, `₹0.00 Cr` HFT Pilot, `₹12.50 Cr` Derivatives Hedging, `₹250.00 Cr` Liquidity Reserve).
- **Base Expected Annual Net Return:** `+₹127.99 Cr` (`12.80%`) with Enterprise Sharpe `1.356` and 95% VaR `₹76.39 Cr`.
- **Joint Severe Stress Resilience:** `+₹62.14 Cr` (`6.21%`) net profit and `₹1,062.14 Cr` ending capital, cushioned by `+₹10.94 Cr` payoff from 5%-OTM 1-year protective puts.

## 7. Running Formula Unit Tests & Rebuilding Visuals Locally

Core financial formulas (`NPV`, `Expected NPV`, `ECL`, `Fraud Bayes threshold`, `Max Drawdown`, `VaR/CVaR`, `Black–Scholes` put–call parity, and analytical vs finite-difference `Greeks`) are verified by stdlib unit tests:

```bash
python -m unittest discover -s tests -v
```

To regenerate the publication charts or rebuild the final Word report locally from the latest exported tables:

```bash
python scripts/generate_publication_charts.py
python scripts/build_final_report.py
```
