# Plain-Language Code Explanation (Demo Q&A Guide)

---

## 1. `database/schema.sql` — Database Blueprint
Defines a **star schema** in SQLite:
- **Dimension tables**: `products`, `stores`, `dates` (24 monthly dates, 2024–2025).
- **Fact table**: `sales` (`units_sold`, `revenue`) linked via foreign keys.
- **Indexes**: 6 indexes speed up `JOIN` and `GROUP BY` queries.

## 2. `src/generate_data.py` — Reproducible Data Generator
Builds `database/dss_inventory.db` from `database/schema.sql` using `RANDOM_SEED = 42` and exports CSVs to `dataset/`:
- `populate_products`, `populate_stores`, `populate_dates`: insert 9 products (3 categories), 6 stores (3 regions, multipliers `0.75`–`1.40`), and 24 months.
- `seasonal_multiplier` & `populate_sales`: generate `1,296` rows (`24 × 6 × 9`) with clear winter demand peaks for `Winter Parka Jacket`, `+5%` 2025 growth, and bounded Gaussian noise.
- `export_dataset_csvs`: writes `products.csv`, `stores.csv`, `dates.csv`, and `sales.csv` into `dataset/`.

## 3. `database/analysis.sql` & `src/run_sql.py` — SQL Business Analysis
- `database/analysis.sql`: **6 core SQL queries** (`Q1`–`Q6`) using `SELECT`, `WHERE`, `JOIN`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`, and `SUM`/`AVG`/`COUNT`/`MIN`/`MAX`.
- `src/run_sql.py`: `parse_sql_queries` splits statements, `format_table` builds aligned ASCII tables, and `run_all_queries` saves `report/outputs/sql_analysis.txt` + `sql_q1.csv`..`sql_q6.csv`.

## 4. `src/olap.py` — Multidimensional OLAP Operations
Implements the **4 required OLAP operations + Pivot**:
- `olap_slice`: fixes `year = 2024` to show category totals for 2024.
- `olap_dice`: filters `region IN ('North', 'East') AND quarter IN (1, 4)`.
- `olap_rollup`: aggregates `Month (2025) -> Quarter -> Year` via separate `GROUP BY` levels.
- `olap_drilldown`: zooms into 2025 `Winter Parka Jacket` quarters (`Q1`–`Q4`) and drills down into `Q4` months (`Oct`, `Nov`, `Dec`).
- `olap_pivot`: builds a `Product × Quarter` (`Q1..Q4`, `Total`) cross-tabulation using a plain Python dictionary.

## 5. `src/decision.py` — Payoff Matrix & Decision Criteria
Uses **plain Python lists, nested lists, and simple `for` loops**:
- `load_focus_data` & `derive_parameters`: reads 24-month `Winter Parka Jacket` demand, computes 25th/50th/75th percentiles (`210`, `490`, `710`), and computes empirical probabilities (`8/24 = 0.3333` each).
- `calculate_payoff` & `build_payoff_matrix`: computes `min(Q, D)*price - Q*cost + max(Q - D, 0)*salvage` in a `3 × 3` nested list.
- `solve_maximin`, `solve_maximax`, `solve_minimax_regret`, `solve_emv`: compute all 4 criteria step by step with loops.
- `run_decision_analysis`: formats the payoff matrix, worked cell example (`Q=490, D=210`), regret matrix, comparison table, and recommendation, saving reports/CSVs to `report/outputs/`.

## 6. `src/main.py` & `src/gui.py` — CLI & Desktop GUI Interfaces
- `src/main.py`: `show_data_summary`, `run_what_if`, `interactive_menu`, and `--run-all` CLI mode.
- `src/gui.py`: `DSSApp` wraps all analytics into a clean `tkinter`/`ttk` workbench with 4 live KPI cards, 5 tabs (`Data Summary`, `SQL Analysis`, `OLAP Cube`, `Payoff & Criteria`, `Final Recommendation`), sidebar **What-If** inputs (`apply_what_if`, `reset_what_if`), `regenerate_db`, and `export_reports`.
