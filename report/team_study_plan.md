# Smart Inventory Replenishment DSS — 3-Person Study & Demo Plan

This plan distributes the **core DSS engineering work** evenly across **3 team members**.  
*(Note: The `tkinter` desktop interface in [gui.py](file:///d:/dss_project/src/gui.py) is treated as an AI-assisted UI shell that displays the outputs of the three core modules below.)*

```mermaid
flowchart LR
    M1["Member 1: Schema, Data & Dataset"] --> M2["Member 2: SQL & OLAP Analytics"]
    M1 --> M3["Member 3: Decision Model & Criteria"]
    M2 --> M3
```

---

## Balanced 3-Member Split

| Member | Core Ownership | Demo Tab in `py src/gui.py` | Files to Study |
| :--- | :--- | :--- | :--- |
| **Member 1** | Star Schema, Data Generator & CSV Dataset | `1. Data Summary` + `Regenerate DB & CSVs` | [schema.sql](file:///d:/dss_project/database/schema.sql), [generate_data.py](file:///d:/dss_project/src/generate_data.py), `dataset/*.csv` |
| **Member 2** | 6 SQL Queries & 5 OLAP Operations | `2. SQL Analysis` & `3. OLAP Operations` | [analysis.sql](file:///d:/dss_project/database/analysis.sql), [run_sql.py](file:///d:/dss_project/src/run_sql.py), [olap.py](file:///d:/dss_project/src/olap.py) |
| **Member 3** | Payoff Matrix, 4 Decision Criteria & What-If Logic | `4. Payoff Matrix & Criteria`, `5. Final Recommendation`, `Apply What-If` | [decision.py](file:///d:/dss_project/src/decision.py) |

---

## Member 1: Star Schema, Data Generation & Dataset (~1.5 min)

**What to study:**
1. **Business Problem & Focus Product**:
   - Retail chain ordering **`Winter Parka Jacket`** (`Price = $120.00`, `Cost = $70.00`, `Salvage = $20.00`) under uncertain demand.
2. **Star Schema ([schema.sql](file:///d:/dss_project/database/schema.sql))**:
   - **Fact table**: `sales` (`sale_id`, `date_id`, `store_id`, `product_id`, `units_sold`, `revenue`).
   - **3 Dimension tables**: `products` (`9` items across `3` categories), `stores` (`6` stores across `3` regions), `dates` (`24` months: Jan 2024 – Dec 2025).
   - **6 Indexes** (`idx_sales_date`, `idx_sales_store`, `idx_sales_product`, `idx_dates_yqm`, `idx_products_cat`, `idx_stores_region`).
3. **Deterministic Data Generation ([generate_data.py](file:///d:/dss_project/src/generate_data.py))**:
   - `RANDOM_SEED = 42` builds `database/dss_inventory.db` (`1,296` rows = `24 × 6 × 9`) and exports `dataset/products.csv`, `stores.csv`, `dates.csv`, `sales.csv`.
   - [`seasonal_multiplier`](file:///d:/dss_project/src/generate_data.py#L150) creates strong winter seasonality (`Nov–Feb` peak) and regional effects (`North ×1.15`, `South ×0.80`); [`populate_stores`](file:///d:/dss_project/src/generate_data.py#L85) adds store-size differences (`0.75×` to `1.40×`).

**Demo steps (0:00 – 1:30):**
- Briefly note the GUI shell was built with AI assistance to visualize the backend, click **`1. Data Summary`** (show `68,036` units, `$4,749,819.00` revenue, `1,296` rows, and `dataset/` CSVs).

**1-line Q&A prep:**
- *Why Star Schema?* Separates numeric facts (`sales`) from descriptive dimensions (`products`, `stores`, `dates`) for fast `JOIN` and `GROUP BY` queries.

---

## Member 2: SQL Business Queries & OLAP Cube (~1.5 min)

**What to study:**
1. **6 SQL Queries ([analysis.sql](file:///d:/dss_project/database/analysis.sql))**:
   - `Q1` / `Q2`: Total units, revenue, unit margin, and Top 5 products (`Winter Parka Jacket` is #1 with `11,442` units and `$1,373,040.00`).
   - `Q3`: Store performance using `GROUP BY` + `HAVING SUM(s.revenue) > 200000` (`Northgate Flagship` leads at `$1,100,542.00`).
   - `Q4`: Quarterly sales across 2024 and 2025.
   - `Q5` / `Q6`: Focus product demand stats (`COUNT=24`, `MIN=190`, `AVG=476.80`, `MAX=837`) and 24-month history (`WHERE p.name = 'Winter Parka Jacket'`).
   - *(Know at a high level that [run_sql.py](file:///d:/dss_project/src/run_sql.py) parses `;` statements and prints formatted tables.)*
2. **OLAP Operations ([olap.py](file:///d:/dss_project/src/olap.py))**:
   - **Slice** ([`olap_slice`](file:///d:/dss_project/src/olap.py#L30)): Fixes `year = 2024` (`Winter Apparel` = `$1,028,862.00`).
   - **Dice** ([`olap_dice`](file:///d:/dss_project/src/olap.py#L51)): Filters `region IN ('North', 'East') AND quarter IN (1, 4)`.
   - **Roll-up** ([`olap_rollup`](file:///d:/dss_project/src/olap.py#L75)): Aggregates `Month -> Quarter -> Year` via separate `GROUP BY` levels (`33,309` in 2024 -> `34,727` in 2025).
   - **Drill-down** ([`olap_drilldown`](file:///d:/dss_project/src/olap.py#L120)): Zooms into 2025 `Winter Parka Jacket` quarters (`Q1..Q4`) -> `Q4` months (`Oct=529`, `Nov=685`, `Dec=837`).
   - **Pivot** ([`olap_pivot`](file:///d:/dss_project/src/olap.py#L158)): `Product × Quarter` dictionary cross-tab contrasting winter vs. summer products.

**Demo steps (1:30 – 3:00):**
- Click **`2. SQL Analysis (6 Queries)`** (highlight `Q1`, `Q3`, `Q5`) -> click **`3. OLAP Operations (5 Views)`** (highlight Roll-up, Drill-down `Dec=837`, and Pivot).

**1-line Q&A prep:**
- *`WHERE` vs `HAVING`?* `WHERE` filters individual rows before grouping; `HAVING` filters grouped totals after `GROUP BY`.
- *Why separate `GROUP BY` queries for Roll-up?* SQLite has no built-in `ROLLUP` keyword.

---

## Member 3: Decision Model, 4 Criteria & What-If Logic (~2.0 min)

**What to study (all plain Python lists & loops in [decision.py](file:///d:/dss_project/src/decision.py)):**
1. **Data-Driven Parameters ([`load_focus_data`](file:///d:/dss_project/src/decision.py#L21), [`derive_parameters`](file:///d:/dss_project/src/decision.py#L65))**:
   - Reads the 24 monthly `Winter Parka Jacket` demand totals from SQLite.
   - 25th, 50th, 75th percentiles (`210.25`, `485.5`, `707.5`), rounded to nearest 10 -> **`210` (Low)**, **`490` (Medium)**, **`710` (High)** for both alternatives ($Q$) and states ($D$).
   - Midpoint thresholds (`350.0`, `600.0`) classify historical months -> **`8/24 = 0.3333`** (`33.3%`) per state.
2. **Payoff Formula ([`calculate_payoff`](file:///d:/dss_project/src/decision.py#L97), [`build_payoff_matrix`](file:///d:/dss_project/src/decision.py#L104))**:
   $$\text{Payoff}(Q, D) = \min(Q, D)\cdot\text{price} - Q\cdot\text{cost} + \max(Q - D, 0)\cdot\text{salvage}$$
   - Worked cell `(Q=490, D=210)`: `210*120 - 490*70 + 280*20 = $25,200 - $34,300 + $5,600 = -$3,500.00`.
3. **4 Decision Criteria (plain nested lists & `for` loops)**:
   - **Maximin** ([`solve_maximin`](file:///d:/dss_project/src/decision.py#L117)): Picks **`210`** (`$10,500.00` worst-case floor — pessimistic).
   - **Maximax** ([`solve_maximax`](file:///d:/dss_project/src/decision.py#L135)): Picks **`710`** (`$35,500.00` best-case upside — optimistic).
   - **Minimax Regret** ([`solve_minimax_regret`](file:///d:/dss_project/src/decision.py#L153)): Builds `regret_matrix = col_best - payoff` -> picks **`490`** (`$14,000.00` max regret vs `$25,000.00`).
   - **EMV** ([`solve_emv`](file:///d:/dss_project/src/decision.py#L193)): Probability-weighted sum -> picks **`490`** (`$15,166.67` expected profit).
4. **Recommendation & Sensitivity**:
   - Recommends **490 units (`Medium Order`)** — consensus winner of both EMV and Minimax Regret (`$50` selling margin equals `$50` overstock loss).

**Demo steps (3:00 – 4:50):**
- Click **`4. Payoff Matrix & Criteria`** (walk through the worked cell `-$3,500.00`, Regret matrix, and Comparison table) -> click **`5. Final Recommendation`** -> change `Unit Selling Price ($)` to `160.00` -> click **`Apply What-If`** (`EMV` jumps to `$31,033.33`) -> click **`Reset to DB Defaults`** -> click **`Save All Reports (outputs/)`**.
