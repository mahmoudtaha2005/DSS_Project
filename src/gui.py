"""
gui.py
------
Modern Desktop GUI for the Smart Inventory Replenishment DSS using Python's
built-in tkinter / ttk library (zero external dependencies).

Reuses all analytics and decision functions from generate_data.py, run_sql.py,
olap.py, and decision.py without duplicating business logic.

Run from the project root:
    py src/gui.py
"""

import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import generate_data
from decision import run_decision_analysis
from olap import run_all_olap
from run_sql import format_table, run_all_queries

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "dss_inventory.db"

# Color palette (clean Slate & Indigo dashboard theme)
BG_APP = "#F1F5F9"
BG_HEADER = "#0F172A"
BG_CARD = "#FFFFFF"
BG_SIDEBAR = "#E2E8F0"
BG_TEXT = "#F8FAFC"
FG_DARK = "#0F172A"
FG_MUTED = "#475569"
ACCENT = "#2563EB"
ACCENT_GREEN = "#059669"


class DSSApp:
    """Main tkinter application for the Smart Inventory Replenishment DSS."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Smart Inventory Replenishment DSS — Decision Workbench")
        self.root.geometry("1200x760")
        self.root.minsize(980, 640)
        self.root.configure(bg=BG_APP)

        # What-If parameter state (None = use DB default values)
        self.what_if: dict[str, float | None] = {
            "unit_price": None,
            "unit_cost": None,
            "salvage_value": None,
        }

        self._setup_styles()
        self._build_header()
        self._build_body()
        self._build_statusbar()

        if not DB_PATH.exists():
            generate_data.main()

        self.refresh_all_views()

    def _setup_styles(self) -> None:
        """Configure ttk styles for a clean modern look."""
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BG_APP)
        style.configure("Card.TFrame", background=BG_CARD, relief="flat")
        style.configure("Sidebar.TFrame", background=BG_SIDEBAR)
        style.configure("Nav.TButton", font=("Segoe UI", 10), padding=(10, 8), anchor="w")
        style.configure(
            "Accent.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 8),
            background=ACCENT,
            foreground="#FFFFFF",
        )
        style.map("Accent.TButton", background=[("active", "#1D4ED8")])
        style.configure("TNotebook", background=BG_APP, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(14, 7))

    def _build_header(self) -> None:
        """Create the top dark banner with title and active mode badge."""
        header = tk.Frame(self.root, bg=BG_HEADER, height=68, padx=20)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=BG_HEADER)
        left.pack(side="left", pady=10)
        tk.Label(
            left,
            text="Smart Inventory Replenishment DSS",
            font=("Segoe UI", 15, "bold"),
            bg=BG_HEADER,
            fg="#FFFFFF",
        ).pack(anchor="w")
        tk.Label(
            left,
            text="Focus Product: Winter Parka Jacket  |  SQLite Star Schema  •  SQL  •  OLAP  •  Newsvendor Decision Model",
            font=("Segoe UI", 9),
            bg=BG_HEADER,
            fg="#94A3B8",
        ).pack(anchor="w")

        self.mode_badge = tk.Label(
            header,
            text="DB DEFAULTS",
            font=("Segoe UI", 9, "bold"),
            bg=ACCENT_GREEN,
            fg="#FFFFFF",
            padx=12,
            pady=4,
        )
        self.mode_badge.pack(side="right", pady=18)

    def _build_body(self) -> None:
        """Create the left navigation/what-if sidebar and right KPI + tab panels."""
        body = tk.Frame(self.root, bg=BG_APP, padx=14, pady=12)
        body.pack(fill="both", expand=True)

        # --- Left Sidebar ---
        sidebar = tk.Frame(body, bg=BG_SIDEBAR, width=265, padx=12, pady=12)
        sidebar.pack(side="left", fill="y", padx=(0, 12))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="NAVIGATION", font=("Segoe UI", 9, "bold"), bg=BG_SIDEBAR, fg=FG_MUTED
        ).pack(anchor="w", pady=(0, 6))

        nav_items = [
            ("1. Data Summary", lambda: self.select_tab(0)),
            ("2. SQL Analysis (6 Queries)", lambda: self.select_tab(1)),
            ("3. OLAP Operations (5 Views)", lambda: self.select_tab(2)),
            ("4. Payoff Matrix & Criteria", lambda: self.select_tab(3)),
            ("5. Final Recommendation", lambda: self.select_tab(4)),
        ]
        for label, cmd in nav_items:
            ttk.Button(sidebar, text=label, style="Nav.TButton", command=cmd).pack(
                fill="x", pady=3
            )

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=12)

        # --- What-If Controls Card ---
        tk.Label(
            sidebar,
            text="WHAT-IF SENSITIVITY",
            font=("Segoe UI", 9, "bold"),
            bg=BG_SIDEBAR,
            fg=FG_MUTED,
        ).pack(anchor="w", pady=(0, 6))

        self.price_var = tk.StringVar(value="120.00")
        self.cost_var = tk.StringVar(value="70.00")
        self.salvage_var = tk.StringVar(value="20.00")

        for caption, var in [
            ("Unit Selling Price ($):", self.price_var),
            ("Unit Purchase Cost ($):", self.cost_var),
            ("Unit Salvage Value ($):", self.salvage_var),
        ]:
            tk.Label(sidebar, text=caption, font=("Segoe UI", 9), bg=BG_SIDEBAR, fg=FG_DARK).pack(
                anchor="w", pady=(4, 1)
            )
            ttk.Entry(sidebar, textvariable=var, font=("Consolas", 10)).pack(fill="x", pady=(0, 4))

        ttk.Button(
            sidebar, text="Apply What-If", style="Accent.TButton", command=self.apply_what_if
        ).pack(fill="x", pady=(6, 4))
        ttk.Button(
            sidebar, text="Reset to DB Defaults", style="Nav.TButton", command=self.reset_what_if
        ).pack(fill="x", pady=(0, 8))

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=10)

        ttk.Button(
            sidebar, text="Regenerate DB & CSVs", style="Nav.TButton", command=self.regenerate_db
        ).pack(fill="x", pady=3)
        ttk.Button(
            sidebar, text="Save All Reports (outputs/)", style="Nav.TButton", command=self.export_reports
        ).pack(fill="x", pady=3)

        # --- Right Workspace (KPI Strip + Tabbed Viewer) ---
        right = tk.Frame(body, bg=BG_APP)
        right.pack(side="left", fill="both", expand=True)

        self._build_kpi_strip(right)

        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill="both", expand=True, pady=(10, 0))

        self.text_boxes: list[tk.Text] = []
        tab_names = [
            "Data Summary",
            "SQL Analysis",
            "OLAP Cube",
            "Payoff & Criteria",
            "Final Recommendation",
        ]
        for name in tab_names:
            tab_frame = tk.Frame(self.notebook, bg=BG_CARD)
            self.notebook.add(tab_frame, text=name)
            self.text_boxes.append(self._make_scrollable_text(tab_frame))

    def _build_kpi_strip(self, parent: tk.Frame) -> None:
        """Build 4 top KPI summary cards."""
        strip = tk.Frame(parent, bg=BG_APP)
        strip.pack(fill="x")

        self.kpi_vars: dict[str, tk.StringVar] = {}
        cards = [
            ("rec_qty", "RECOMMENDED ORDER", ACCENT),
            ("emv", "EXPECTED PROFIT (EMV)", ACCENT_GREEN),
            ("regret", "MINIMAX MAX REGRET", "#D97706"),
            ("revenue", "24-MONTH CHAIN REVENUE", "#4F46E5"),
        ]
        for idx, (key, title, accent_color) in enumerate(cards):
            card = tk.Frame(strip, bg=BG_CARD, highlightbackground="#CBD5E1", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 8, 0))
            tk.Frame(card, bg=accent_color, height=4).pack(fill="x")
            tk.Label(
                card, text=title, font=("Segoe UI", 8, "bold"), bg=BG_CARD, fg=FG_MUTED, padx=12
            ).pack(anchor="w", pady=(8, 2))
            var = tk.StringVar(value="--")
            self.kpi_vars[key] = var
            tk.Label(
                card, textvariable=var, font=("Segoe UI", 14, "bold"), bg=BG_CARD, fg=FG_DARK, padx=12
            ).pack(anchor="w", pady=(0, 10))

    def _make_scrollable_text(self, parent: tk.Frame) -> tk.Text:
        """Create a read-only monospaced text area with vertical & horizontal scrollbars."""
        y_scroll = ttk.Scrollbar(parent, orient="vertical")
        x_scroll = ttk.Scrollbar(parent, orient="horizontal")
        box = tk.Text(
            parent,
            wrap="none",
            font=("Consolas", 10),
            bg=BG_TEXT,
            fg=FG_DARK,
            padx=14,
            pady=12,
            borderwidth=0,
            yscrollcommand=y_scroll.set,
            xscrollcommand=x_scroll.set,
        )
        y_scroll.config(command=box.yview)
        x_scroll.config(command=box.xview)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        box.pack(fill="both", expand=True)
        box.config(state="disabled")
        return box

    def _build_statusbar(self) -> None:
        """Create bottom status bar."""
        self.status_var = tk.StringVar(value="Ready.")
        bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=FG_DARK,
            anchor="w",
            padx=14,
            pady=5,
        )
        bar.pack(fill="x", side="bottom")

    def _set_text(self, tab_index: int, content: str) -> None:
        """Safely replace text inside a read-only tab text box."""
        box = self.text_boxes[tab_index]
        box.config(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", content)
        box.config(state="disabled")

    def _build_data_summary_text(self) -> tuple[str, float]:
        """Query summary metrics from SQLite and return formatted text + total revenue."""
        conn = sqlite3.connect(DB_PATH)
        try:
            counts = [
                (t, conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
                for t in ("products", "stores", "dates", "sales")
            ]
            d_min, d_max = conn.execute("SELECT MIN(date), MAX(date) FROM dates").fetchone()
            units, rev = conn.execute(
                "SELECT SUM(units_sold), ROUND(SUM(revenue), 2) FROM sales"
            ).fetchone()
            regions = [
                r[0] for r in conn.execute("SELECT DISTINCT region FROM stores ORDER BY region")
            ]
            cats = [
                r[0] for r in conn.execute("SELECT DISTINCT category FROM products ORDER BY category")
            ]
        finally:
            conn.close()

        text = "\n".join([
            "=" * 72,
            "DATA WAREHOUSE SUMMARY (database/dss_inventory.db)",
            "=" * 72,
            f"Date Coverage:   {d_min} to {d_max} (24 months)",
            f"Regions (3):     {', '.join(regions)}",
            f"Categories (3):  {', '.join(cats)}",
            f"Total Volume:    {units:,} units sold",
            f"Total Revenue:   ${rev:,.2f}",
            "",
            "Star-Schema Table Row Counts:",
            format_table(["table_name", "row_count"], counts),
            "",
            "Dataset CSVs Exported in dataset/:",
            "  - dataset/products.csv  (9 products)",
            "  - dataset/stores.csv    (6 stores)",
            "  - dataset/dates.csv     (24 monthly periods)",
            "  - dataset/sales.csv     (1,296 fact rows)",
        ])
        return text, float(rev)

    def refresh_decision_views(self) -> None:
        """Refresh KPI cards, Payoff/Criteria tab, and Recommendation tab."""
        res = run_decision_analysis(
            self.what_if["unit_price"],
            self.what_if["unit_cost"],
            self.what_if["salvage_value"],
            save_outputs=False,
        )
        # Parse key metrics for KPI cards directly from the structured result
        info = res["product_info"]
        p_val = self.what_if["unit_price"] if self.what_if["unit_price"] is not None else info["unit_price"]
        c_val = self.what_if["unit_cost"] if self.what_if["unit_cost"] is not None else info["unit_cost"]
        s_val = self.what_if["salvage_value"] if self.what_if["salvage_value"] is not None else info["salvage_value"]

        # Recompute structured KPI values cleanly using decision helpers
        from decision import (
            build_payoff_matrix,
            derive_parameters,
            load_focus_data,
            solve_emv,
            solve_minimax_regret,
        )

        _, demands = load_focus_data()
        params = derive_parameters(demands)
        matrix = build_payoff_matrix(params["quantities"], params["states"], p_val, c_val, s_val)
        emv = solve_emv(matrix, params["probabilities"], params["alt_labels"], params["quantities"])
        minimax = solve_minimax_regret(matrix, params["alt_labels"], params["quantities"])

        self.kpi_vars["rec_qty"].set(f"{emv['qty']} units")
        self.kpi_vars["emv"].set(f"${emv['metric']:,.2f}")
        self.kpi_vars["regret"].set(f"${minimax['metric']:,.2f}")

        is_custom = any(v is not None for v in self.what_if.values())
        self.mode_badge.config(
            text="WHAT-IF ACTIVE" if is_custom else "DB DEFAULTS",
            bg="#D97706" if is_custom else ACCENT_GREEN,
        )

        self._set_text(3, res["payoff_text"] + "\n" + res["criteria_text"])
        self._set_text(4, res["recommendation_text"])
        self.status_var.set(
            f"Decision updated (Price=${p_val:.2f}, Cost=${c_val:.2f}, Salvage=${s_val:.2f}) "
            f"-> Recommended: {emv['qty']} units (EMV ${emv['metric']:,.2f})"
        )

    def refresh_all_views(self) -> None:
        """Populate all 5 tabs and KPI cards from the database."""
        summary_text, total_rev = self._build_data_summary_text()
        self.kpi_vars["revenue"].set(f"${total_rev:,.2f}")
        self._set_text(0, summary_text)
        self._set_text(1, run_all_queries(save_outputs=False))
        self._set_text(2, run_all_olap(save_outputs=False))
        self.refresh_decision_views()

    def select_tab(self, index: int) -> None:
        """Switch notebook to the selected tab."""
        self.notebook.select(index)

    def apply_what_if(self) -> None:
        """Validate What-If inputs and update decision tabs and KPIs."""
        try:
            p = float(self.price_var.get())
            c = float(self.cost_var.get())
            s = float(self.salvage_var.get())
            if p < 0 or c < 0 or s < 0:
                raise ValueError("Values must be non-negative.")
        except ValueError:
            messagebox.showerror(
                "Invalid Input", "Please enter valid non-negative numbers for Price, Cost, and Salvage."
            )
            return

        self.what_if = {"unit_price": p, "unit_cost": c, "salvage_value": s}
        self.refresh_decision_views()
        self.select_tab(3)

    def reset_what_if(self) -> None:
        """Reset What-If inputs back to database defaults."""
        self.what_if = {"unit_price": None, "unit_cost": None, "salvage_value": None}
        info = run_decision_analysis(save_outputs=False)["product_info"]
        self.price_var.set(f"{info['unit_price']:.2f}")
        self.cost_var.set(f"{info['unit_cost']:.2f}")
        self.salvage_var.set(f"{info['salvage_value']:.2f}")
        self.refresh_decision_views()
        self.select_tab(3)

    def regenerate_db(self) -> None:
        """Rebuild database/dss_inventory.db and dataset CSVs, then refresh GUI."""
        generate_data.main()
        self.reset_what_if()
        self.refresh_all_views()
        self.status_var.set("Database & CSV datasets regenerated (RANDOM_SEED=42).")

    def export_reports(self) -> None:
        """Save SQL, OLAP, and baseline decision reports + CSVs to report/outputs/."""
        run_all_queries(save_outputs=True)
        run_all_olap(save_outputs=True)
        run_decision_analysis(save_outputs=True)
        out_path = BASE_DIR / "report" / "outputs"
        self.status_var.set(f"Saved all reports and CSVs to {out_path}")
        messagebox.showinfo("Reports Saved", f"All reports and CSV tables saved to:\n{out_path}")


def main() -> None:
    root = tk.Tk()
    DSSApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
