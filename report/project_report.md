# Project Report: Smart Inventory Replenishment DSS

## 1. Problem Definition
A 6-store retail chain must decide how many units ($Q$) of its top-selling seasonal product, **Winter Parka Jacket**, to order before a selling period when customer demand ($D$) is uncertain.

- **Decision to Make**: Select an order quantity ($Q$) for the selling period.
- **Core Trade-Off**:
  - **Overstocking ($Q > D$)**: Leftover jackets are liquidated at salvage value (`$20.00`), causing a net loss of `$50.00` per unsold unit against the `$70.00` purchase cost.
  - **Understocking ($Q < D$)**: Unmet demand forfeits `$50.00` of contribution margin per unit (`$120.00 - $70.00`).
- **Alternatives (Derived from DB Percentiles)**:
  - `Low Order`: **210 units**
  - `Medium Order`: **490 units**
  - `High Order`: **710 units**
- **States of Nature**:
  - `Low Demand`: **210 units** (`P = 0.3333`)
  - `Medium Demand`: **490 units** (`P = 0.3333`)
  - `High Demand`: **710 units** (`P = 0.3333`)

---

## 2. Dataset and Database
The dataset is stored in a SQLite star-schema warehouse ([database/dss_inventory.db](file:///d:/dss_project/database/dss_inventory.db)) defined in [database/schema.sql](file:///d:/dss_project/database/schema.sql) and exported as CSV files in `dataset/`:

- **`products` ([dataset/products.csv](file:///d:/dss_project/dataset/products.csv))**: 9 products across 3 categories (`Winter Apparel`, `Outdoor & Sports`, `Home & Electronics`) with `unit_cost`, `unit_price`, and `salvage_value`.
- **`stores` ([dataset/stores.csv](file:///d:/dss_project/dataset/stores.csv))**: 6 stores across 3 regions (`North`, `East`, `South`) with realistic store-size differences (`0.75×` to `1.40×`).
- **`dates` ([dataset/dates.csv](file:///d:/dss_project/dataset/dates.csv))**: 24 monthly periods from `2024-01-01` to `2025-12-01` with `month`, `quarter`, `year`, and `season`.
- **`sales` ([dataset/sales.csv](file:///d:/dss_project/dataset/sales.csv))**: 1,296 fact rows (`24 × 6 × 9`) generated deterministically with `RANDOM_SEED = 42`, totaling `68,036` units and `$4,749,819.00` in revenue.

---

## 3. SQL Analysis
Six business queries in [database/analysis.sql](file:///d:/dss_project/database/analysis.sql) (executed by [src/run_sql.py](file:///d:/dss_project/src/run_sql.py)) demonstrate `SELECT`, `WHERE`, `JOIN`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`, and aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`):

- **`Q1` & `Q2` (Product Totals & Top 5)**: `Winter Parka Jacket` is #1 with `11,442` units, `$1,373,040.00` revenue, and `$50.00` unit margin.
- **`Q3` (Store Performance with `HAVING > 200,000`)**: `Northgate Flagship` (Chicago) leads at `$1,100,542.00`, followed by `Midtown Plaza` (New York) at `$982,024.00`; `Metro Galleria` (Atlanta) is smallest at `$528,459.00`.
- **`Q4` (Quarterly Trend)**: Demand peaks in Q1 and Q4 (`10,266` units in 2025 Q4) and dips in Q3 (`7,105` units in 2024 Q3; `7,482` in 2025 Q3).
- **`Q5` & `Q6` (Focus Product Demand)**: Across 24 months, `Winter Parka Jacket` monthly demand ranges from `190` (min) to `837` (max), averaging `476.80` units/month (`11,442` total).

---

## 4. OLAP Analysis
[src/olap.py](file:///d:/dss_project/src/olap.py) implements all four required OLAP operations plus Pivot:

1. **Slice (`year = 2024`)**: Isolates 2024 category sales — `Winter Apparel` leads at `$1,028,862.00` (`14,074` units).
2. **Dice (`region IN {'North', 'East'} AND quarter IN {Q1, Q4}`)**: Extracts the cold-weather sub-cube, confirming `North` Q4 `Winter Apparel` (`4,430` units) is the largest segment.
3. **Roll-up (`Month -> Quarter -> Year`)**: Aggregates monthly sales upward into quarterly and annual totals, showing growth from `33,309` units (`$2,327,258.00`) in 2024 to `34,727` units (`$2,422,561.00`) in 2025.
4. **Drill-down (`2025 -> Q1..Q4 -> Q4 Months`)**: Drills into `Winter Parka Jacket` 2025 quarterly totals (`Q1=2,071`, `Q2=1,066`, `Q3=619`, `Q4=2,051`) down to Q4 months (`Oct=529`, `Nov=685`, `Dec=837`).
5. **Pivot (`Product × Quarter`)**: Cross-tabulates products against quarters, clearly contrasting winter products (`Winter Parka Jacket`: `4,084` in Q1, `4,052` in Q4 vs `1,206` in Q3) with summer products (`Portable Cooling Fan`: `3,018` in Q3 vs `899` in Q1).

---

## 5. Decision Modeling
[src/decision.py](file:///d:/dss_project/src/decision.py) uses plain Python lists, nested lists, and loops:

### Payoff Formula & Worked Example
$$\text{Payoff}(Q, D) = \min(Q, D)\cdot 120 - Q\cdot 70 + \max(Q - D, 0)\cdot 20$$
- **Worked Cell (`Q=490, D=210`)**:
  `Sold = min(490, 210) = 210` (`$25,200.00` revenue) `- 490 * $70.00` (`$34,300.00` purchase cost) `+ 280 * $20.00` (`$5,600.00` salvage) = **`-$3,500.00`**.

### Payoff Matrix ($)
| Alternative | Low (`D=210`, `P=0.33`) | Medium (`D=490`, `P=0.33`) | High (`D=710`, `P=0.33`) |
| :--- | :---: | :---: | :---: |
| **Low Order (`Q=210`)** | `$10,500.00` | `$10,500.00` | `$10,500.00` |
| **Medium Order (`Q=490`)** | `-$3,500.00` | `$24,500.00` | `$24,500.00` |
| **High Order (`Q=710`)** | `-$14,500.00` | `$13,500.00` | `$35,500.00` |

### Probability Estimation
The 24 monthly demand observations are classified into Low (`< 350.0`), Medium (`[350.0, 600.0)`), and High (`>= 600.0`) regimes using midpoint thresholds, giving `8/24 = 0.3333` (`33.3%`) per state.

---

## 6. Decision Support Interface
The system provides both a **Desktop GUI** ([src/gui.py](file:///d:/dss_project/src/gui.py)) built with Python's standard `tkinter`/`ttk` and an interactive **CLI** ([src/main.py](file:///d:/dss_project/src/main.py)):
- **Desktop GUI (`py src/gui.py`)**: Displays top KPI summary cards (`Recommended Order`, `Expected Profit (EMV)`, `Minimax Max Regret`, `24-Month Chain Revenue`), sidebar navigation across 5 tabbed views (`Data Summary`, `SQL Analysis`, `OLAP Cube`, `Payoff & Criteria`, `Final Recommendation`), interactive **What-If Sensitivity** inputs (`Price`, `Cost`, `Salvage`), database regeneration, and one-click report export to `report/outputs/`.
- **CLI (`py src/main.py` / `--run-all`)**: Menu options `0`–`7` and batch export mode.

---

## 7. Results, Discussion & Final Recommendation

| Criterion | Mindset | Recommended Order | Metric Value |
| :--- | :--- | :---: | :---: |
| **Maximin** | Pessimistic (maximize worst-case floor) | `210` units | `$10,500.00` |
| **Maximax** | Optimistic (maximize best-case upside) | `710` units | `$35,500.00` |
| **Minimax Regret** | Regret-averse (minimize max opportunity loss) | `490` units | `$14,000.00` |
| **EMV** | Risk-neutral (maximize expected profit) | `490` units | `$15,166.67` |

- **Why Criteria Differ**: Maximin avoids all overstock risk by ordering only `210` units; Maximax chases the `$35,500.00` peak payoff despite a `-$14,500.00` loss risk in slow months. Because profit per sold unit (`$50.00`) equals overstock loss per unsold unit (`$50.00`), both **EMV** (`$15,166.67`) and **Minimax Regret** (`$14,000.00` max regret vs `$25,000.00` for extremes) converge on `490` units.
- **Final Recommendation**: Order **490 units (`Medium Order`)** of `Winter Parka Jacket`, maximizing expected seasonal profit while capping worst-case opportunity regret.

### Limitations
- Uses a discrete 3-state approximation and monthly granularity rather than continuous daily demand.
- Assumes single-period salvage liquidation without multi-period inventory carry-over.
