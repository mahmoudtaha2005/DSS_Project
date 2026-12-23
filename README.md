# Smart Inventory Replenishment DSS

A Decision Support Systems (DSS) mini-project built with **Python 3** (standard library only) and **SQLite (`sqlite3`)**. It helps a retail chain decide how many units of a seasonal focus product (**Winter Parka Jacket**) to order before a selling period under uncertain demand.

---

## Repository Structure

```text
dss_project/
├── README.md
├── src/
│   ├── generate_data.py       # Builds SQLite DB + exports CSV dataset (RANDOM_SEED = 42)
│   ├── run_sql.py             # Executes database/analysis.sql & saves report/outputs/
│   ├── olap.py                # 4 required OLAP ops (Slice, Dice, Roll-up, Drill-down) + Pivot
│   ├── decision.py            # Payoff matrix + Maximin, Maximax, Minimax Regret, EMV
│   ├── gui.py                 # Modern Desktop GUI (tkinter/ttk) with KPI cards & What-If
│   └── main.py                # Interactive CLI menu + What-If analysis + --run-all mode
├── dataset/
│   ├── products.csv           # 9 products across 3 categories
│   ├── stores.csv             # 6 stores across 3 regions
│   ├── dates.csv              # 24 monthly dates (2024-01-01 to 2025-12-01)
│   └── sales.csv              # 1,296 monthly store-product sales rows
├── database/
│   ├── schema.sql             # Star-schema DDL (tables + indexes)
│   ├── analysis.sql           # 6 core SQL business analysis queries
│   └── dss_inventory.db       # Generated SQLite database
└── report/
    ├── project_report.md      # Complete DSS project report
    ├── presentation_outline.md# 9-slide outline + live demo script
    ├── code_explanation.md    # Plain-language code Q&A guide
    ├── team_study_plan.md     # 3-member study & presentation split
    ├── report_outline.md      # Structured report summary/outline
    └── outputs/               # Generated text reports & CSV tables for screenshots
```

---

## Requirements & Setup

- **Python 3** (`sqlite3`, `csv`, `random`, `pathlib`, `argparse` — **zero external dependencies**).

### 1. Generate Database & Dataset CSVs
```bash
py src/generate_data.py
```
Creates `database/dss_inventory.db` from `database/schema.sql` and exports `products.csv`, `stores.csv`, `dates.csv`, and `sales.csv` into `dataset/` (`68,036` total units sold, `$4,749,819.00` total revenue).

### 2. Run the DSS (Desktop GUI or CLI)
Launch the modern Desktop GUI (recommended for live demo & video recording):
```bash
py src/gui.py
```
Or use the CLI menu:
```bash
py src/main.py
```
One-command batch run (saves all reports & CSVs to `report/outputs/`):
```bash
py src/main.py --run-all
```

Individual modules can also be run directly:
- `py src/run_sql.py` — executes all 6 SQL queries in `database/analysis.sql`.
- `py src/olap.py` — executes Slice, Dice, Roll-up, Drill-down, and Pivot.
- `py src/decision.py` — builds the payoff matrix and runs Maximin, Maximax, Minimax Regret, and EMV.

---

## Data Source & Modeling Assumptions

1. **Synthetic Retail Dataset**: Generated deterministically (`RANDOM_SEED = 42`) across 24 months (2024–2025), 6 stores (`0.75×` to `1.40×` store-size multipliers), 3 regions (`North`, `East`, `South`), and 9 products in 3 categories.
2. **Focus Product Economics (`Winter Parka Jacket`)**: `unit_price = $120.00`, `unit_cost = $70.00` (`+$50.00` margin), `salvage_value = $20.00` (`-$50.00` loss per unsold unit).
3. **Alternatives & States (Derived from DB)**: 25th, 50th, and 75th percentiles of 24-month `Winter Parka Jacket` demand (`210.25`, `485.50`, `707.50`), rounded to nearest 10 units: **`210` (Low)**, **`490` (Medium)**, **`710` (High)**.
4. **Estimated Probabilities**: Each historical month is assigned to the nearest demand state using midpoint cutoffs (`350.0` and `600.0`), yielding `8/24 = 0.3333` (`33.3%`) per state (sum = `1.00`).
5. **Payoff Formula**:
   $$\text{Payoff}(Q, D) = \min(Q, D)\cdot 120 - Q\cdot 70 + \max(Q - D, 0)\cdot 20$$

---

## Summary of Decision Results

| Criterion | Decision Mindset | Recommended Order | Key Metric |
| :--- | :--- | :---: | :---: |
| **Maximin** | Pessimistic | `210` units (Low) | `$10,500.00` min payoff |
| **Maximax** | Optimistic | `710` units (High) | `$35,500.00` max payoff |
| **Minimax Regret** | Regret-averse | `490` units (Medium) | `$14,000.00` max regret |
| **EMV** | Risk-neutral | `490` units (Medium) | `$15,166.67` expected profit |

**Final Recommendation**: Order **490 units (`Medium Order`)** of `Winter Parka Jacket` (consensus winner of both EMV and Minimax Regret).
