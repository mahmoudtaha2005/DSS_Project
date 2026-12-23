# Presentation Outline & Live Demo Script (9 Slides)

## Slide-by-Slide Outline

### Slide 1: Title & Project Overview
- **Title**: Smart Inventory Replenishment Decision Support System (DSS)
- **Focus**: Determining optimal seasonal order quantities under uncertain demand.
- **Tech Stack**: Python 3 (standard library) + SQLite star-schema warehouse.

### Slide 2: Business Problem & Trade-Off
- Retail chain ordering **Winter Parka Jacket** (`Price = $120`, `Cost = $70`, `Salvage = $20`).
- **Overstock risk**: Every unsold unit loses `$50` (`$70 - $20`).
- **Understock risk**: Every missed sale forfeits `$50` margin (`$120 - $70`).
- Goal: Balance stockout vs. overstock using historical data and formal decision criteria.

### Slide 3: Star Schema & Dataset Design (`database/schema.sql`, `src/generate_data.py`)
- **Fact Table**: `sales` (`1,296` rows).
- **Dimension Tables**: `products` (`9`), `stores` (`6` across `3` regions), `dates` (`24` months, 2024–2025).
- Fixed seed (`RANDOM_SEED = 42`), store-size multipliers (`0.75–1.40`), regional climate effects, and seasonal curves.

### Slide 4: SQL Business Analysis (`database/analysis.sql`)
- 6 queries using `JOIN`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`, `SUM`, `AVG`, `MIN`, `MAX`, `COUNT`.
- Key insight: `Winter Parka Jacket` is #1 in revenue (`$1,373,040.00`, `11,442` units); monthly chain demand spans `190` to `837` units (avg `476.80`).

### Slide 5: OLAP Multidimensional Analysis (`src/olap.py`)
- **Slice** (`year = 2024`), **Dice** (`North/East` × `Q1/Q4`), **Roll-up** (`Month → Quarter → Year`), **Drill-down** (`2025 → Q4 → Oct/Nov/Dec`), **Pivot** (`Product × Quarter`).
- Pivot immediately reveals opposing seasonalities: Winter Parka peaks in Q1/Q4 (`4,084` / `4,052`), while Cooling Fan peaks in Q2/Q3 (`2,545` / `3,018`).

### Slide 6: Decision Model Formulation (`src/decision.py`)
- Alternatives & States derived from DB percentiles (25th / 50th / 75th rounded to nearest 10): **Low = 210**, **Medium = 490**, **High = 710**.
- Historical probabilities from 24-month frequencies: **33.33% each** (`8/24`).
- Payoff formula + worked example for `(Q=490, D=210)` = `-$3,500.00`.

### Slide 7: Decision Criteria Results (Plain Lists & Loops)
- **Maximin**: `210` units (`$10,500.00` guaranteed floor).
- **Maximax**: `710` units (`$35,500.00` upside).
- **Minimax Regret**: `490` units (`$14,000.00` max regret vs `$25,000.00` for extremes).
- **EMV**: `490` units (`$15,166.67` expected profit).

### Slide 8: What-If Sensitivity & Management Recommendation
- Recommendation: Order **490 units (`Medium Order`)** — consensus winner of both EMV and Minimax Regret.
- Interactive What-If demo shows how raising selling price or salvage shifts optimal order upward toward `710`.

### Slide 9: Limitations & Future Work
- Monthly granularity, discrete 3-state demand model, single-period salvage assumption.
- Future extensions: store-level allocation, multi-period carry-over, continuous Newsvendor demand fit.

---

## Live Demo Script (Step-by-Step)

1. **Setup Verification (Terminal)**:
   ```bash
   py src/generate_data.py
   ```
   Point out: 9 products, 6 stores, 24 months, 1,296 sales rows created deterministically and exported to `dataset/`.

2. **Launch Desktop GUI (`py src/gui.py`)** *(or CLI `py src/main.py`)*:
   ```bash
   py src/gui.py
   ```
   Click through the sidebar buttons in order:
   - **`1. Data Summary`**: Show the 4 top KPI cards, 24-month coverage, `$4,749,819.00` total revenue, and star-schema row counts.
   - **`2. SQL Analysis (6 Queries)`**: Scroll briefly to `Q1` (product totals), `Q5` (focus product min/avg/max), and `Q6` (24-month demand history).
   - **`3. OLAP Operations (5 Views)`**: Highlight Roll-up (`Month -> Quarter -> Year`), Drill-down (`2025 -> Q4 -> Dec`), and the `Product × Quarter` Pivot table.
   - **`4. Payoff Matrix & Criteria`**: Show the 3×3 payoff table, worked cell calculation (`Q=490, D=210 -> -$3,500.00`), regret matrix, and comparison table.
   - **`5. Final Recommendation`**: Present the `490`-unit recommendation (`EMV = $15,166.67`).
   - **What-If Panel (Left Sidebar)**: Enter `160.00` in `Unit Selling Price ($)` and click **Apply What-If** to show live KPI updates (`EMV = $31,033.33`), then click **Reset to DB Defaults**.
