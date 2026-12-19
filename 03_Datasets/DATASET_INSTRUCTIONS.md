# NovaFin Datasets Directory (`03_Datasets/`)

Place the supplied NovaFin capstone datasets in this folder before running the notebooks in Google Colab.

`src/data_utils.py` automatically resolves **either** the canonical `.csv`/`.zip` names **or** the alternative `_csv_to_txt.txt` export filenames:

| # | Canonical Filename | Accepted Alternative Filename(s) | Used By |
|---:|---|---|---|
| 1 | `strategic_initiatives.csv` | `MLF_Machine Learning for Finance_strategic_initiatives_csv_to_txt.txt` | Module 1 |
| 2 | `nova_loans.csv` | `MLF_Machine Learning for Finance_nova_loans_csv_to_txt.txt` | Module 2 |
| 3 | `nova_transactions.csv` | `MLF_Machine Learning for Finance_nova_transactions_csv_to_txt.txt` | Module 3 |
| 4 | `nova_customers.csv` | `MLF_Machine Learning for Finance_nova_customers_csv_to_txt.txt` | Module 4 |
| 5 | `nova_market_data.csv` | `MLF_Machine Learning for Finance_nova_market_data_csv_to_txt.txt` | Modules 5 & 6 |
| 6 | `nova_hft_orderbook.csv` | `nova_hft_orderbook.zip` or `MLF_Machine Learning for Finance_nova_hft_orderbook_csv_to_txt.txt` | Module 7 |
| 7 | `nova_options.csv` | `MLF_Machine Learning for Finance_nova_options_csv_to_txt.txt` | Module 8 |
| 8 *(Optional)* | `nova_liquidity.csv` | `MLF_Machine Learning for Finance_nova_liquidity_csv_to_txt.txt` | Module 9 (Liquidity Stress Overlay) |

> **Important (HFT):** Do **not** load the 7 split `part1..part7` HFT files together with the master file — they contain the exact same 120,000 rows. Place only the single master file (`nova_hft_orderbook.csv`, `nova_hft_orderbook.zip`, or the single master `_csv_to_txt.txt` export).
