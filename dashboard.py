"""
dashboard.py — Mountain Expedition Performance Intelligence Platform

Contains all major Tkinter frame-based GUI modules:
  - ExpeditionCommandCenter   (Dashboard)
  - ClimberRegistry           (Employee Management — CRUD + Treeview)
  - AltitudeIntelligenceHub   (Analytics — 4 tabs)
  - SummitSurvivalPredictor   (Prediction — Predict / Compare / History)
  - ExpeditionLogs            (Reports)
  - BaseCampConfig            (Settings)
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
from pathlib import Path
from datetime import datetime

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from utils import (COLORS as C, FONTS, DUAL_LABELS,
                   configure_styles, make_card, make_kpi_card,
                   labeled_entry, scrollable_frame, show_message, tooltip)
from database import DataManager
from analytics import AnalyticsEngine
from prediction import PredictionEngine
from employee import Employee, Manager, Department


BASE_DIR    = Path(__file__).parent
REPORTS_DIR = BASE_DIR / "reports"


# ════════════════════════════════════════════════════════════════════
#  HELPER: Embed a matplotlib figure inside a Tkinter frame
# ════════════════════════════════════════════════════════════════════
def embed_figure(fig: plt.Figure, parent: tk.Frame,
                 expand=True, fill="both") -> FigureCanvasTkAgg:
    """Embed a Matplotlib figure into a Tkinter parent frame."""
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=fill, expand=expand, padx=0, pady=0)
    return canvas


def clear_frame(frame: tk.Frame):
    """Destroy all children of a frame."""
    for widget in frame.winfo_children():
        widget.destroy()


# ════════════════════════════════════════════════════════════════════
#  MODULE 1 — EXPEDITION COMMAND CENTER (Dashboard)
# ════════════════════════════════════════════════════════════════════
class ExpeditionCommandCenter(tk.Frame):
    """
    Dashboard showing KPI cards + 3 charts + summit progress bar.
    """
    def __init__(self, parent, dm: DataManager, ae: AnalyticsEngine, pe: PredictionEngine):
        super().__init__(parent, bg=C["bg"])
        self.dm = dm
        self.ae = ae
        self.pe = pe
        self._build()

    def _build(self):
        # ── Scrollable wrapper ───────────────────────────────────────
        canvas, inner = scrollable_frame(self)
        self._inner = inner
        self.refresh()

    def refresh(self):
        clear_frame(self._inner)
        self._build_header()
        self._build_kpis()
        self._build_progress_bar()
        self._build_charts()
        self._build_recent_table()

    def _build_header(self):
        hdr = tk.Frame(self._inner, bg=C["primary"], height=90)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        txt = tk.Frame(hdr, bg=C["primary"])
        txt.pack(side="left", padx=28, pady=16)
        tk.Label(txt, text="🏔️  Expedition Command Center",
                 font=FONTS["title"], bg=C["primary"],
                 fg=C["text_light"]).pack(anchor="w")
        tk.Label(txt,
                 text="Corporate Summit Progress  |  AI-Based Employee Performance & Attrition Prediction System",
                 font=FONTS["small"], bg=C["primary"],
                 fg=C["secondary_light"]).pack(anchor="w")

        ts = tk.Label(hdr,
                      text=datetime.now().strftime("🗓️  %B %d, %Y   ⏰  %H:%M"),
                      font=FONTS["small_bold"], bg=C["primary"],
                      fg=C["secondary_light"])
        ts.pack(side="right", padx=28)

    def _build_kpis(self):
        kpi = self.dm.get_kpi_summary()

        section_lbl = tk.Label(self._inner,
                               text="  Key Performance Indicators",
                               font=FONTS["subheading"],
                               bg=C["bg_header"],
                               fg=C["primary"],
                               anchor="w")
        section_lbl.pack(fill="x", pady=(14, 4), padx=0)
        tk.Frame(self._inner, height=1, bg=C["border"]).pack(fill="x")

        grid = tk.Frame(self._inner, bg=C["bg"])
        grid.pack(fill="x", padx=18, pady=12)
        grid.columnconfigure(tuple(range(6)), weight=1)

        cards = [
            ("Active Climbers",
             DUAL_LABELS["Active Climbers"],
             kpi["total_employees"], "👥", C["primary"]),
            ("Average Altitude Reached",
             DUAL_LABELS["Average Altitude Reached"],
             f"{kpi['avg_performance']}/4", "⛰️", C["primary_light"]),
            ("Avalanche Risk Index",
             DUAL_LABELS["Avalanche Risk Index"],
             f"{kpi['attrition_rate']}%", "🌋", C["danger"]),
            ("Summit Progress",
             DUAL_LABELS["Summit Progress"],
             f"{kpi['summit_progress']}%", "🏔️", C["success"]),
            ("Expedition Teams",
             "Total Departments",
             kpi["dept_count"], "🏕️", C["secondary"]),
            ("Top Expedition Team",
             DUAL_LABELS["Expedition Team Ranking"],
             kpi["top_dept"], "🥇", C["warning"]),
        ]

        for col, (title, subtitle, value, icon, color) in enumerate(cards):
            card, lbl = make_kpi_card(grid, title, value, subtitle, color, icon)
            card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")

    def _build_progress_bar(self):
        kpi = self.dm.get_kpi_summary()
        prog = kpi["summit_progress"]

        prog_frame = tk.Frame(self._inner, bg=C["bg_card"],
                              highlightbackground=C["border"],
                              highlightthickness=1)
        prog_frame.pack(fill="x", padx=18, pady=(0, 12))

        body = tk.Frame(prog_frame, bg=C["bg_card"], padx=18, pady=14)
        body.pack(fill="both")

        top = tk.Frame(body, bg=C["bg_card"])
        top.pack(fill="x")
        tk.Label(top, text="🏔️  Corporate Summit Progress  (Annual Goal Achievement)",
                 font=FONTS["subheading"], bg=C["bg_card"],
                 fg=C["primary"]).pack(side="left")
        tk.Label(top, text=f"{prog:.1f}%",
                 font=FONTS["heading"], bg=C["bg_card"],
                 fg=C["success"]).pack(side="right")

        bar = ttk.Progressbar(body, style="Summit.Horizontal.TProgressbar",
                              length=600, mode="determinate",
                              value=min(prog, 100))
        bar.pack(fill="x", pady=(8, 4))

        legend = tk.Frame(body, bg=C["bg_card"])
        legend.pack(fill="x")
        for txt, col in [("🏕️ Base Camp I (25%)", C["text_secondary"]),
                          ("🏕️ Base Camp II (50%)", C["text_secondary"]),
                          ("🏕️ Base Camp III (75%)", C["text_secondary"]),
                          ("🏔️ Summit (100%)", C["success"])]:
            tk.Label(legend, text=txt, font=FONTS["small"],
                     bg=C["bg_card"], fg=col).pack(side="left", padx=14)

    def _build_charts(self):
        tk.Label(self._inner, text="  Analytics Snapshot",
                 font=FONTS["subheading"], bg=C["bg_header"],
                 fg=C["primary"], anchor="w").pack(fill="x", pady=(4, 4))
        tk.Frame(self._inner, height=1, bg=C["border"]).pack(fill="x")

        chart_row = tk.Frame(self._inner, bg=C["bg"])
        chart_row.pack(fill="x", padx=18, pady=12)
        chart_row.columnconfigure((0, 1, 2), weight=1)

        charts = [
            ("Altitude Distribution", self.ae.dashboard_altitude_distribution),
            ("Expedition Team Comparison", self.ae.dashboard_dept_comparison),
            ("Avalanche Risk (Attrition)", self.ae.dashboard_attrition_risk),
        ]

        for col, (title, chart_fn) in enumerate(charts):
            card_outer, card_inner = make_card(chart_row, title=title, padx=6, pady=6)
            card_outer.grid(row=0, column=col, padx=6, pady=4, sticky="nsew")
            try:
                fig = chart_fn()
                embed_figure(fig, card_inner, expand=True, fill="both")
                plt.close(fig)
            except Exception as e:
                tk.Label(card_inner, text=f"Chart error:\n{e}",
                         bg=C["bg_card"], fg=C["danger"],
                         font=FONTS["small"]).pack()

    def _build_recent_table(self):
        tk.Label(self._inner, text="  Recent Expedition Roster (Last 10 Climbers)",
                 font=FONTS["subheading"], bg=C["bg_header"],
                 fg=C["primary"], anchor="w").pack(fill="x", pady=(4, 4))
        tk.Frame(self._inner, height=1, bg=C["border"]).pack(fill="x")

        tbl_frame = tk.Frame(self._inner, bg=C["bg"])
        tbl_frame.pack(fill="x", padx=18, pady=10)

        cols = ("ID", "Name", "Dept", "Salary ($)", "Perf Rating", "Attrition")
        tv = ttk.Treeview(tbl_frame, columns=cols, show="headings",
                          style="Mountain.Treeview", height=10)

        widths = [80, 160, 130, 100, 110, 100]
        for col, w in zip(cols, widths):
            tv.heading(col, text=col)
            tv.column(col, width=w, anchor="center")

        df = self.dm.df.tail(10)
        for _, row in df.iterrows():
            attrition = row.get("Attrition", "No")
            tag = "risk" if attrition == "Yes" else ""
            tv.insert("", "end", values=(
                row.get("EmployeeID", ""),
                row.get("Name", ""),
                row.get("Department", ""),
                f"${row.get('MonthlyIncome', 0):,.0f}",
                f"{row.get('PerformanceRating', 0)}/4",
                "⚠️ Risk" if attrition == "Yes" else "✅ Safe",
            ), tags=(tag,))

        tv.tag_configure("risk", foreground=C["danger"])
        tv.pack(fill="x")


# ════════════════════════════════════════════════════════════════════
#  MODULE 2 — CLIMBER REGISTRY (Employee Management — CRUD)
# ════════════════════════════════════════════════════════════════════
class ClimberRegistry(tk.Frame):
    """
    Full CRUD employee management with:
     - Treeview table with all columns
     - Add / Update / Delete / Search / View buttons
     - Input form with security validation
    """
    DEPARTMENTS = ["Human Resources", "Research & Development", "Sales",
                   "Finance", "Marketing", "IT", "Operations", "Legal"]
    JOB_ROLES   = ["Sales Executive", "Research Scientist", "Laboratory Technician",
                   "Manufacturing Director", "Healthcare Representative", "Manager",
                   "Sales Representative", "Research Director", "Human Resources",
                   "Software Engineer", "Data Analyst", "Marketing Analyst",
                   "Financial Analyst", "Operations Manager"]

    def __init__(self, parent, dm: DataManager):
        super().__init__(parent, bg=C["bg"])
        self.dm = dm
        self._build()

    def _build(self):
        self._build_header()
        self._build_toolbar()
        self._build_table()
        self._load_table()

    def _build_header(self):
        hdr = tk.Frame(self, bg=C["primary"], height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="🧗  Climber Registry  —  Employee Management",
                 font=FONTS["heading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=24, pady=18)
        tk.Label(hdr, text="Add · Update · Delete · Search · View",
                 font=FONTS["small"], bg=C["primary"],
                 fg=C["secondary_light"]).pack(side="right", padx=24)

    def _build_toolbar(self):
        bar = tk.Frame(self, bg=C["bg_header"], pady=10)
        bar.pack(fill="x", padx=16)

        btn_specs = [
            ("➕  Add Climber",    "Success.TButton",  self._open_add_form),
            ("✏️  Update",         "Primary.TButton",  self._open_update_form),
            ("🗑️  Delete",         "Danger.TButton",   self._delete_selected),
            ("👁️  View Details",   "Primary.TButton",  self._view_details),
        ]
        for text, style, cmd in btn_specs:
            btn = ttk.Button(bar, text=text, style=style, command=cmd)
            btn.pack(side="left", padx=5)

        # Search
        sep = tk.Frame(bar, width=2, bg=C["border"])
        sep.pack(side="left", fill="y", padx=12)

        tk.Label(bar, text="🔍 Search:", font=FONTS["body_bold"],
                 bg=C["bg_header"], fg=C["primary"]).pack(side="left")
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", self._on_search)
        se = ttk.Entry(bar, textvariable=self._search_var,
                       style="Mountain.TEntry", width=26)
        se.pack(side="left", padx=8)

        ttk.Button(bar, text="Clear", style="Warning.TButton",
                   command=self._clear_search).pack(side="left")

        # Record count
        self._count_lbl = tk.Label(bar, text="",
                                   font=FONTS["small_bold"],
                                   bg=C["bg_header"],
                                   fg=C["text_secondary"])
        self._count_lbl.pack(side="right", padx=12)

    def _build_table(self):
        tbl_frame = tk.Frame(self, bg=C["bg"])
        tbl_frame.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        cols = ("EmployeeID", "Name", "Department", "Job Role",
                "Monthly Salary ($)", "Years", "Perf Rating",
                "Satisfaction", "Age", "Attrition")
        self._tv = ttk.Treeview(tbl_frame, columns=cols, show="headings",
                                style="Mountain.Treeview",
                                selectmode="browse")

        widths = [90, 150, 160, 170, 120, 55, 95, 90, 50, 90]
        for col, w in zip(cols, widths):
            self._tv.heading(col, text=col,
                             command=lambda c=col: self._sort_column(c))
            self._tv.column(col, width=w, anchor="center", minwidth=w)

        self._tv.tag_configure("yes",  foreground=C["danger"],
                               background="#FFF5F5")
        self._tv.tag_configure("even", background="#F8FAFC")

        vsb = ttk.Scrollbar(tbl_frame, orient="vertical",
                            command=self._tv.yview,
                            style="Mountain.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(tbl_frame, orient="horizontal",
                            command=self._tv.xview,
                            style="Mountain.Horizontal.TScrollbar")
        self._tv.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self._tv.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tbl_frame.rowconfigure(0, weight=1)
        tbl_frame.columnconfigure(0, weight=1)

        self._tv.bind("<Double-1>", lambda e: self._view_details())

    def _load_table(self, df=None):
        """Populate / refresh the Treeview."""
        for item in self._tv.get_children():
            self._tv.delete(item)

        source = df if df is not None else self.dm.df
        count  = 0
        for i, (_, row) in enumerate(source.iterrows()):
            attrition = str(row.get("Attrition", "No")).strip()
            tags = []
            if attrition == "Yes":
                tags.append("yes")
            elif i % 2 == 0:
                tags.append("even")

            self._tv.insert("", "end", iid=str(row.get("EmployeeID", i)),
                            values=(
                row.get("EmployeeID", ""),
                row.get("Name", ""),
                row.get("Department", ""),
                row.get("JobRole", ""),
                f"${row.get('MonthlyIncome', 0):,.0f}",
                row.get("YearsAtCompany", 0),
                f"{row.get('PerformanceRating', 0)}/4",
                f"{row.get('JobSatisfaction', 0)}/4",
                row.get("Age", ""),
                "⚠️ Risk" if attrition == "Yes" else "✅ Safe",
            ), tags=tuple(tags))
            count += 1

        self._count_lbl.config(text=f"Showing {count:,} climbers")

    # ── Search ───────────────────────────────────────────────────────

    def _on_search(self, *_):
        q = self._search_var.get()
        filtered = self.dm.search_employees(q)
        self._load_table(filtered)

    def _clear_search(self):
        self._search_var.set("")
        self._load_table()

    def _sort_column(self, col):
        """Sort Treeview by column (toggle asc/desc)."""
        pass  # Simple implementation omitted for brevity

    # ── Get Selected Employee ────────────────────────────────────────

    def _get_selected_id(self) -> str | None:
        sel = self._tv.selection()
        if not sel:
            show_message(self, "Select Climber",
                         "Please select a climber from the table first.", "warning")
            return None
        return self._tv.item(sel[0])["values"][0]

    # ── ADD EMPLOYEE FORM ────────────────────────────────────────────

    def _open_add_form(self):
        self._employee_form("Add New Climber", existing_id=None)

    def _open_update_form(self):
        emp_id = self._get_selected_id()
        if emp_id:
            self._employee_form("Update Climber", existing_id=str(emp_id))

    def _employee_form(self, title: str, existing_id: str | None):
        """Generic Add / Edit form window."""
        win = tk.Toplevel(self)
        win.title(f"🏔️  {title}")
        win.geometry("540x600")
        win.configure(bg=C["bg"])
        win.resizable(False, False)
        win.grab_set()

        # Header
        hdr = tk.Frame(win, bg=C["primary"], height=55)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text=f"🏔️  {title}",
                 font=FONTS["subheading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=20, pady=12)

        # Form body
        form_outer = tk.Frame(win, bg=C["bg"])
        form_outer.pack(fill="both", expand=True, padx=20, pady=16)
        form = tk.Frame(form_outer, bg=C["bg_card"],
                        highlightbackground=C["border"],
                        highlightthickness=1)
        form.pack(fill="both", expand=True, padx=0)
        body = tk.Frame(form, bg=C["bg_card"], padx=20, pady=14)
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)

        # Pre-fill values for update
        existing = {}
        if existing_id:
            existing = self.dm.get_employee(str(existing_id)) or {}

        fields = {}  # key → StringVar

        def _add_field(label, key, row, combo=None, default=""):
            val = str(existing.get(key, default)) if existing else default
            widget, var = labeled_entry(body, label, row,
                                       combo_values=combo, default=val)
            fields[key] = var
            return widget

        _add_field("Employee ID *",     "EmployeeID",      0, default="")
        _add_field("Full Name *",       "Name",            1)
        _add_field("Department *",      "Department",      2,
                   combo=self.DEPARTMENTS)
        _add_field("Job Role *",        "JobRole",         3,
                   combo=self.JOB_ROLES)
        _add_field("Monthly Salary ($) *", "MonthlyIncome", 4)
        _add_field("Years At Company *","YearsAtCompany",  5)
        _add_field("Performance (1-4)*","PerformanceRating",6,
                   combo=["1", "2", "3", "4"])
        _add_field("Job Satisfaction (1-4)*","JobSatisfaction",7,
                   combo=["1", "2", "3", "4"])
        _add_field("Age *",             "Age",             8)
        _add_field("Attrition",         "Attrition",       9,
                   combo=["No", "Yes"], default="No")

        if existing_id:
            fields["EmployeeID"].set(str(existing_id))

        # Error label
        err_lbl = tk.Label(body, text="", font=FONTS["small"],
                           bg=C["bg_card"], fg=C["danger"], wraplength=460)
        err_lbl.grid(row=10, column=0, columnspan=2, pady=(4, 0))

        # Buttons
        btn_row = tk.Frame(form, bg=C["bg_card"], pady=10)
        btn_row.pack(fill="x", padx=20)

        def _save():
            data = {k: v.get() for k, v in fields.items()}
            is_update = existing_id is not None
            if is_update:
                ok, msg = self.dm.update_employee(str(existing_id), data)
            else:
                ok, msg = self.dm.add_employee(data)

            if ok:
                show_message(win, "✅ Success", msg, "info")
                win.destroy()
                self._load_table()
            else:
                err_lbl.config(text=f"⚠️  {msg}")

        ttk.Button(btn_row, text="💾  Save", style="Success.TButton",
                   command=_save).pack(side="left", padx=6)
        ttk.Button(btn_row, text="✖  Cancel", style="Danger.TButton",
                   command=win.destroy).pack(side="left")

    # ── DELETE ───────────────────────────────────────────────────────

    def _delete_selected(self):
        emp_id = self._get_selected_id()
        if emp_id is None:
            return
        emp = self.dm.get_employee(str(emp_id))
        name = emp.get("Name", str(emp_id)) if emp else str(emp_id)
        confirm = show_message(self,
                               "Confirm Delete",
                               f"Remove climber '{name}' (ID: {emp_id}) from the expedition?\n\nThis cannot be undone.",
                               "question")
        if confirm:
            ok, msg = self.dm.delete_employee(str(emp_id))
            if ok:
                show_message(self, "Deleted", msg, "info")
                self._load_table()
            else:
                show_message(self, "Error", msg, "error")

    # ── VIEW DETAILS ─────────────────────────────────────────────────

    def _view_details(self):
        emp_id = self._get_selected_id()
        if emp_id is None:
            return
        emp = self.dm.get_employee(str(emp_id))
        if not emp:
            show_message(self, "Not Found", "Employee record not found.", "error")
            return

        win = tk.Toplevel(self)
        win.title(f"🧗  Climber Profile — {emp.get('Name', emp_id)}")
        win.geometry("440x520")
        win.configure(bg=C["bg"])
        win.resizable(False, False)
        win.grab_set()

        hdr = tk.Frame(win, bg=C["primary"], height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text=f"🧗  {emp.get('Name', '')}",
                 font=FONTS["heading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=20, pady=18)

        body = tk.Frame(win, bg=C["bg_card"],
                        highlightbackground=C["border"],
                        highlightthickness=1)
        body.pack(fill="both", expand=True, padx=20, pady=16)

        # Altitude badge
        perf = emp.get("PerformanceRating", 0)
        altitude = int(perf) * 25
        badge = tk.Frame(body, bg=C["primary_light"], pady=12)
        badge.pack(fill="x", padx=0)
        tk.Label(badge, text=f"⛰️  Altitude Reached: {altitude}m",
                 font=FONTS["heading"], bg=C["primary_light"],
                 fg="white").pack()
        tk.Label(badge, text=f"(Performance Rating: {perf}/4)",
                 font=FONTS["small"], bg=C["primary_light"],
                 fg=C["secondary_light"]).pack()

        # Detail rows
        detail_frame = tk.Frame(body, bg=C["bg_card"], padx=24, pady=16)
        detail_frame.pack(fill="both", expand=True)

        attrition = emp.get("Attrition", "No")
        risk_color = C["danger"] if attrition == "Yes" else C["success"]
        risk_text  = "⚠️ Avalanche Risk (Likely to Leave)" if attrition == "Yes" \
                     else "✅ Safe Route (Likely to Stay)"

        rows = [
            ("Employee ID",     emp.get("EmployeeID",       "")),
            ("Department",      emp.get("Department",        "")),
            ("Job Role",        emp.get("JobRole",           "")),
            ("Monthly Salary",  f"${emp.get('MonthlyIncome', 0):,.0f}"),
            ("Years At Company",emp.get("YearsAtCompany",   0)),
            ("Age",             emp.get("Age",               "")),
            ("Job Satisfaction",f"{emp.get('JobSatisfaction', 0)}/4"),
        ]
        for i, (label, value) in enumerate(rows):
            bg = C["bg_card"] if i % 2 == 0 else C["bg"]
            row_frame = tk.Frame(detail_frame, bg=bg)
            row_frame.pack(fill="x", pady=1)
            tk.Label(row_frame, text=label, width=18, anchor="w",
                     font=FONTS["small_bold"], bg=bg,
                     fg=C["text_secondary"]).pack(side="left", padx=8, pady=4)
            tk.Label(row_frame, text=str(value), anchor="w",
                     font=FONTS["body"], bg=bg,
                     fg=C["text_primary"]).pack(side="left")

        # Attrition status row
        status_frame = tk.Frame(detail_frame, bg=risk_color, pady=8)
        status_frame.pack(fill="x", pady=(10, 0))
        tk.Label(status_frame, text=risk_text,
                 font=FONTS["body_bold"], bg=risk_color,
                 fg="white").pack()

        ttk.Button(win, text="Close", style="Primary.TButton",
                   command=win.destroy).pack(pady=12)


# ════════════════════════════════════════════════════════════════════
#  MODULE 3 — ALTITUDE INTELLIGENCE HUB (Analytics)
# ════════════════════════════════════════════════════════════════════
class AltitudeIntelligenceHub(tk.Frame):
    """
    4-tab analytics module:
      Tab 1: Performance Dashboard
      Tab 2: Expedition Team Comparison
      Tab 3: Resource Allocation (Salary)
      Tab 4: Avalanche Risk (Attrition)
    """
    def __init__(self, parent, ae: AnalyticsEngine):
        super().__init__(parent, bg=C["bg"])
        self.ae = ae
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=C["primary"], height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📊  Altitude Intelligence Hub  —  Analytics",
                 font=FONTS["heading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=24, pady=18)

        # Notebook
        self._nb = ttk.Notebook(self, style="Mountain.TNotebook")
        self._nb.pack(fill="both", expand=True, padx=16, pady=12)

        tabs = [
            ("⛰️ Performance Dashboard",      self._tab_performance),
            ("🏕️ Expedition Team Comparison", self._tab_departments),
            ("💰 Resource Allocation",         self._tab_salary),
            ("🌋 Avalanche Risk (Attrition)",  self._tab_attrition),
        ]

        for tab_name, builder in tabs:
            frame = tk.Frame(self._nb, bg=C["bg"])
            self._nb.add(frame, text=tab_name)
            builder(frame)

    def _embed_chart(self, parent, fig_fn):
        """Render a chart function inside a parent frame."""
        try:
            fig = fig_fn()
            embed_figure(fig, parent)
            plt.close(fig)
        except Exception as e:
            tk.Label(parent, text=f"Chart rendering error:\n{e}",
                     bg=C["bg"], fg=C["danger"],
                     font=FONTS["body"]).pack(pady=40)

    def _tab_performance(self, frame):
        self._embed_chart(frame, self.ae.performance_overview)

    def _tab_departments(self, frame):
        self._embed_chart(frame, self.ae.department_comparison)

    def _tab_salary(self, frame):
        self._embed_chart(frame, self.ae.salary_analysis)

    def _tab_attrition(self, frame):
        top = tk.Frame(frame, bg=C["bg"])
        top.pack(fill="both", expand=True)

        # Stats bar
        stats = self.ae.get_performance_stats()
        sbar = tk.Frame(top, bg=C["bg_card"],
                        highlightbackground=C["border"],
                        highlightthickness=1)
        sbar.pack(fill="x", padx=16, pady=10)
        sbar_body = tk.Frame(sbar, bg=C["bg_card"], padx=20, pady=10)
        sbar_body.pack(fill="x")

        items = [
            ("Total Attritions",  stats.get("attrition_count", 0), C["danger"]),
            ("Attrition Rate",    f"{stats.get('attrition_rate', 0)}%", C["warning"]),
            ("Avg Performance",   stats.get("avg_performance", 0), C["primary"]),
        ]
        for label, val, color in items:
            cell = tk.Frame(sbar_body, bg=C["bg_card"])
            cell.pack(side="left", padx=24)
            tk.Label(cell, text=str(val), font=FONTS["kpi_value"],
                     bg=C["bg_card"], fg=color).pack()
            tk.Label(cell, text=label, font=FONTS["small"],
                     bg=C["bg_card"], fg=C["text_secondary"]).pack()

        self._embed_chart(top, self.ae.attrition_analysis)


# ════════════════════════════════════════════════════════════════════
#  MODULE 4 — SUMMIT SURVIVAL PREDICTOR (Prediction Engine)
# ════════════════════════════════════════════════════════════════════
class SummitSurvivalPredictor(tk.Frame):
    """
    3-sub-tab prediction module:
      Sub-tab A: Predict (input form + result)
      Sub-tab B: Model Comparison (metrics table + chart)
      Sub-tab C: Prediction History (scrollable log)
    """
    DEPARTMENTS = ["Human Resources", "Research & Development", "Sales",
                   "Finance", "Marketing", "IT", "Operations", "Legal"]
    JOB_ROLES   = ["Sales Executive", "Research Scientist", "Laboratory Technician",
                   "Manufacturing Director", "Healthcare Representative", "Manager",
                   "Sales Representative", "Research Director", "Human Resources",
                   "Software Engineer", "Data Analyst", "Marketing Analyst",
                   "Financial Analyst", "Operations Manager"]

    def __init__(self, parent, dm: DataManager, pe: PredictionEngine):
        super().__init__(parent, bg=C["bg"])
        self.dm = dm
        self.pe = pe
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=C["primary"], height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="🎯  Summit Survival Predictor  —  Attrition Prediction",
                 font=FONTS["heading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=24, pady=18)

        self._nb = ttk.Notebook(self, style="Mountain.TNotebook")
        self._nb.pack(fill="both", expand=True, padx=16, pady=12)

        # Sub-tab A
        self._predict_frame = tk.Frame(self._nb, bg=C["bg"])
        self._nb.add(self._predict_frame, text="🎯  Predict Attrition")
        self._build_predict_tab(self._predict_frame)

        # Sub-tab B
        self._compare_frame = tk.Frame(self._nb, bg=C["bg"])
        self._nb.add(self._compare_frame, text="🏆  Model Comparison")
        self._build_compare_tab(self._compare_frame)

        # Sub-tab C
        self._history_frame = tk.Frame(self._nb, bg=C["bg"])
        self._nb.add(self._history_frame, text="📜  Prediction History")
        self._build_history_tab(self._history_frame)

        self._nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

    # ── TAB A: PREDICT ───────────────────────────────────────────────

    def _build_predict_tab(self, frame):
        pane = tk.Frame(frame, bg=C["bg"])
        pane.pack(fill="both", expand=True, padx=20, pady=14)
        pane.columnconfigure(0, weight=1)
        pane.columnconfigure(1, weight=1)

        # ── LEFT: Input Form ─────────────────────────────────────────
        left = tk.Frame(pane, bg=C["bg_card"],
                        highlightbackground=C["border"],
                        highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=0)

        form_hdr = tk.Frame(left, bg=C["primary_light"], height=40)
        form_hdr.pack(fill="x")
        form_hdr.pack_propagate(False)
        tk.Label(form_hdr, text="🧗  Climber Profile Input",
                 font=FONTS["body_bold"], bg=C["primary_light"],
                 fg="white").pack(side="left", padx=14, pady=8)

        form = tk.Frame(left, bg=C["bg_card"], padx=18, pady=12)
        form.pack(fill="both")
        form.columnconfigure(1, weight=1)

        self._pred_vars = {}

        def _f(label, key, row, combo=None, default=""):
            widget, var = labeled_entry(form, label, row,
                                       combo_values=combo, default=default)
            self._pred_vars[key] = var

        _f("Employee ID",          "EmployeeID",      0, default="E-999")
        _f("Employee Name",        "Name",            1, default="Test Climber")
        _f("Age",                  "Age",             2, default="35")
        _f("Department",           "Department",      3,
           combo=self.DEPARTMENTS, default="Sales")
        _f("Job Role",             "JobRole",         4,
           combo=self.JOB_ROLES,   default="Sales Executive")
        _f("Monthly Income ($)",   "MonthlyIncome",   5, default="5000")
        _f("Years At Company",     "YearsAtCompany",  6, default="5")
        _f("Performance (1-4)",    "PerformanceRating",7,
           combo=["1","2","3","4"], default="3")
        _f("Job Satisfaction (1-4)","JobSatisfaction",8,
           combo=["1","2","3","4"], default="3")

        # Model selector
        tk.Label(form, text="Model", font=FONTS["small_bold"],
                 bg=C["bg_card"], fg=C["text_primary"]).grid(
                     row=9, column=0, sticky="w", pady=4)
        self._model_var = tk.StringVar(value="Decision Tree")
        ttk.Combobox(form, textvariable=self._model_var,
                     values=["Logistic Regression", "Decision Tree"],
                     state="readonly",
                     style="Mountain.TCombobox",
                     width=26).grid(row=9, column=1, sticky="ew", pady=4)

        # Predict button
        btn_row = tk.Frame(left, bg=C["bg_card"], pady=10)
        btn_row.pack(fill="x", padx=18)

        self._train_btn = ttk.Button(btn_row, text="🏋️  Train Models First",
                                     style="Warning.TButton",
                                     command=self._train_models)
        self._train_btn.pack(side="left", padx=(0, 8))

        ttk.Button(btn_row, text="🎯  Predict",
                   style="Primary.TButton",
                   command=self._run_prediction).pack(side="left")

        self._pred_status = tk.Label(left, text="",
                                     font=FONTS["small"], bg=C["bg_card"],
                                     fg=C["text_secondary"])
        self._pred_status.pack(padx=18, pady=(0, 10))

        # ── RIGHT: Result Panel ──────────────────────────────────────
        right = tk.Frame(pane, bg=C["bg_card"],
                         highlightbackground=C["border"],
                         highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._result_panel = right
        self._build_result_placeholder()

    def _build_result_placeholder(self):
        clear_frame(self._result_panel)
        ph = tk.Frame(self._result_panel, bg=C["bg_card"])
        ph.pack(expand=True, fill="both")

        res_hdr = tk.Frame(ph, bg=C["bg_header"], height=40)
        res_hdr.pack(fill="x")
        res_hdr.pack_propagate(False)
        tk.Label(res_hdr, text="🏔️  Prediction Result",
                 font=FONTS["body_bold"], bg=C["bg_header"],
                 fg=C["primary"]).pack(side="left", padx=14, pady=8)

        tk.Label(ph,
                 text="Enter climber details and\nclick Predict to see the result.",
                 font=FONTS["body"], bg=C["bg_card"],
                 fg=C["text_secondary"],
                 justify="center").pack(expand=True)

    def _train_models(self):
        self._pred_status.config(text="⏳ Training models…", fg=C["warning"])
        self.update()

        def _worker():
            self.pe.train(callback=lambda m: None)
            self._pred_status.config(
                text=f"✅ Models trained! Best: {self.pe.best_model}",
                fg=C["success"])
            self._refresh_compare_tab()

        threading.Thread(target=_worker, daemon=True).start()

    def _run_prediction(self):
        if not self.pe.is_trained:
            show_message(self, "Not Trained",
                         "Please train the models first by clicking\n'Train Models First'.",
                         "warning")
            return

        data = {k: v.get() for k, v in self._pred_vars.items()}
        result = self.pe.predict(
            input_data=data,
            model_name=self._model_var.get(),
            employee_id=data.get("EmployeeID", ""),
            employee_name=data.get("Name", ""),
        )

        if "error" in result:
            show_message(self, "Prediction Error", result["error"], "error")
            return

        self._show_prediction_result(result)

    def _show_prediction_result(self, result: dict):
        clear_frame(self._result_panel)

        is_risk = result["prediction"] == "Leave"
        accent  = C["danger"] if is_risk else C["success"]
        icon    = "⚠️" if is_risk else "✅"

        res_hdr = tk.Frame(self._result_panel, bg=C["bg_header"], height=40)
        res_hdr.pack(fill="x")
        res_hdr.pack_propagate(False)
        tk.Label(res_hdr, text="🏔️  Prediction Result",
                 font=FONTS["body_bold"], bg=C["bg_header"],
                 fg=C["primary"]).pack(side="left", padx=14, pady=8)

        body = tk.Frame(self._result_panel, bg=C["bg_card"])
        body.pack(fill="both", expand=True, padx=20, pady=20)

        # Big result
        result_box = tk.Frame(body, bg=accent, pady=18)
        result_box.pack(fill="x")
        tk.Label(result_box, text=f"{icon}  {result['result_text']}",
                 font=FONTS["heading"], bg=accent, fg="white").pack()
        tk.Label(result_box, text=result["result_sub"],
                 font=FONTS["small"], bg=accent, fg="white").pack(pady=(2, 0))

        # Confidence meter
        conf_frame = tk.Frame(body, bg=C["bg_card"], pady=12)
        conf_frame.pack(fill="x")

        tk.Label(conf_frame, text="Prediction Confidence",
                 font=FONTS["small_bold"], bg=C["bg_card"],
                 fg=C["text_secondary"]).pack(anchor="w")
        conf_bar = ttk.Progressbar(conf_frame,
                                   style="Summit.Horizontal.TProgressbar",
                                   mode="determinate",
                                   value=result["confidence"])
        conf_bar.pack(fill="x", pady=4)
        tk.Label(conf_frame,
                 text=f"{result['confidence']}% confidence",
                 font=FONTS["body_bold"], bg=C["bg_card"],
                 fg=C["primary"]).pack(anchor="e")

        # Risk level
        risk_colors = {
            "Low Risk":      C["success"],
            "Moderate Risk": C["warning"],
            "High Risk":     C["danger"],
            "Critical Risk": "#8B0000",
        }
        rl_color = risk_colors.get(result["risk_level"], C["primary"])
        rl_frame = tk.Frame(body, bg=C["bg_card"], pady=6)
        rl_frame.pack(fill="x")
        tk.Label(rl_frame, text="Risk Level:",
                 font=FONTS["small_bold"], bg=C["bg_card"],
                 fg=C["text_secondary"]).pack(side="left")
        tk.Label(rl_frame, text=f"  {result['risk_level']}",
                 font=FONTS["body_bold"], bg=C["bg_card"],
                 fg=rl_color).pack(side="left")

        # Attrition probability bar
        leave_prob = result.get("leave_prob", 0)
        ap_frame = tk.Frame(body, bg=C["bg_card"], pady=6)
        ap_frame.pack(fill="x")
        tk.Label(ap_frame, text="Avalanche Risk Score (Attrition Probability):",
                 font=FONTS["small_bold"], bg=C["bg_card"],
                 fg=C["text_secondary"]).pack(anchor="w")
        ap_style = "Red.Horizontal.TProgressbar" if leave_prob >= 50 \
                   else "Green.Horizontal.TProgressbar"
        ttk.Progressbar(ap_frame, style=ap_style,
                        mode="determinate",
                        value=leave_prob).pack(fill="x", pady=2)
        tk.Label(ap_frame, text=f"Attrition Probability: {leave_prob}%",
                 font=FONTS["body_bold"], bg=C["bg_card"],
                 fg=rl_color).pack(anchor="e")

        # Model info
        info_frame = tk.Frame(body, bg=C["bg"], pady=8)
        info_frame.pack(fill="x")
        tk.Label(info_frame,
                 text=f"Model Used: {result['model_used']}  |  "
                      f"Recorded in Prediction History",
                 font=FONTS["small"], bg=C["bg"],
                 fg=C["text_secondary"]).pack()

    # ── TAB B: MODEL COMPARISON ──────────────────────────────────────

    def _build_compare_tab(self, frame):
        self._compare_content = frame
        self._refresh_compare_tab()

    def _refresh_compare_tab(self):
        clear_frame(self._compare_content)

        if not self.pe.is_trained or not self.pe.metrics:
            no_data = tk.Frame(self._compare_content, bg=C["bg"])
            no_data.pack(expand=True, fill="both")
            tk.Label(no_data,
                     text="🏋️  Models not trained yet.\n\n"
                          "Go to the 'Predict' tab and click\n"
                          "'Train Models First'.",
                     font=FONTS["body"], bg=C["bg"],
                     fg=C["text_secondary"],
                     justify="center").pack(expand=True)
            return

        # ── Metrics Table ─────────────────────────────────────────────
        top = tk.Frame(self._compare_content, bg=C["bg"])
        top.pack(fill="x", padx=16, pady=10)

        tk.Label(top, text="🏆  Model Performance Comparison",
                 font=FONTS["heading"], bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w")
        tk.Label(top,
                 text="Logistic Regression vs Decision Tree — Attrition Prediction",
                 font=FONTS["small"], bg=C["bg"],
                 fg=C["text_secondary"]).pack(anchor="w")

        tbl_frame = tk.Frame(self._compare_content, bg=C["bg_card"],
                             highlightbackground=C["border"],
                             highlightthickness=1)
        tbl_frame.pack(fill="x", padx=16, pady=(0, 8))

        df = self.pe.get_metrics_dataframe()
        cols = list(df.columns)
        tv = ttk.Treeview(tbl_frame, columns=cols, show="headings",
                          style="Mountain.Treeview", height=3)

        for col in cols:
            tv.heading(col, text=col)
            tv.column(col, width=110, anchor="center")

        for _, row in df.iterrows():
            is_best = row.get("Model") == self.pe.best_model
            vals = [f"{v:.2f}" if isinstance(v, float) else str(v)
                    for v in row.values]
            tv.insert("", "end", values=vals,
                      tags=("best",) if is_best else ())

        tv.tag_configure("best", background="#EAF4EA",
                         foreground=C["success"])
        tv.pack(fill="x")

        # Best model badge
        best_frame = tk.Frame(self._compare_content, bg=C["success"], pady=8)
        best_frame.pack(fill="x", padx=16, pady=(0, 8))
        best_row = df[df["Model"] == self.pe.best_model].iloc[0] \
                   if self.pe.best_model and not df.empty else None
        if best_row is not None:
            tk.Label(best_frame,
                     text=f"🏆  Best Model Selected:  {self.pe.best_model}   "
                          f"|   Accuracy: {best_row.get('Accuracy %', 0):.1f}%   "
                          f"|   F1 Score: {best_row.get('F1 Score %', 0):.1f}%",
                     font=FONTS["body_bold"], bg=C["success"],
                     fg="white").pack()

        # ── Charts ────────────────────────────────────────────────────
        chart_row = tk.Frame(self._compare_content, bg=C["bg"])
        chart_row.pack(fill="both", expand=True, padx=16, pady=4)
        chart_row.columnconfigure((0, 1), weight=1)

        for col, (title, fn) in enumerate([
            ("Model Comparison Bar Chart", self.pe.plot_model_comparison_bar),
            ("Confusion Matrices",         self.pe.plot_confusion_matrices),
        ]):
            card_outer, card_inner = make_card(chart_row, title=title)
            card_outer.grid(row=0, column=col, padx=6, pady=4, sticky="nsew")
            try:
                fig = fn()
                embed_figure(fig, card_inner)
                plt.close(fig)
            except Exception as e:
                tk.Label(card_inner, text=f"Error: {e}",
                         bg=C["bg_card"], fg=C["danger"]).pack()

    # ── TAB C: PREDICTION HISTORY ────────────────────────────────────

    def _build_history_tab(self, frame):
        self._history_content = frame
        self._refresh_history_tab()

    def _refresh_history_tab(self):
        clear_frame(self._history_content)

        top = tk.Frame(self._history_content, bg=C["bg"])
        top.pack(fill="x", padx=16, pady=10)

        tk.Label(top, text="📜  Prediction History",
                 font=FONTS["heading"], bg=C["bg"],
                 fg=C["primary"]).pack(side="left", anchor="w")

        btn_row = tk.Frame(top, bg=C["bg"])
        btn_row.pack(side="right")
        ttk.Button(btn_row, text="🔄 Refresh", style="Primary.TButton",
                   command=self._refresh_history_tab).pack(side="left", padx=4)
        ttk.Button(btn_row, text="🗑️ Clear All", style="Danger.TButton",
                   command=self._clear_history).pack(side="left")

        history = self.dm.prediction_history
        if not history:
            tk.Label(self._history_content,
                     text="No prediction history yet.\nRun a prediction to see records here.",
                     font=FONTS["body"], bg=C["bg"],
                     fg=C["text_secondary"],
                     justify="center").pack(expand=True)
            return

        tbl_frame = tk.Frame(self._history_content, bg=C["bg"])
        tbl_frame.pack(fill="both", expand=True, padx=16, pady=(0, 10))

        cols = ("Timestamp", "Employee ID", "Name", "Prediction",
                "Attrition Prob %", "Model")
        tv = ttk.Treeview(tbl_frame, columns=cols, show="headings",
                          style="Mountain.Treeview")
        widths = [150, 100, 160, 120, 130, 150]
        for col, w in zip(cols, widths):
            tv.heading(col, text=col)
            tv.column(col, width=w, anchor="center")

        tv.tag_configure("leave", foreground=C["danger"])
        tv.tag_configure("stay",  foreground=C["success"])

        for rec in reversed(history):
            tag = "leave" if rec.get("prediction") == "Leave" else "stay"
            pred_display = ("⚠️ Avalanche Risk (Leave)"
                            if rec.get("prediction") == "Leave"
                            else "✅ Safe Route (Stay)")
            tv.insert("", "end", values=(
                rec.get("timestamp", ""),
                rec.get("employee",  ""),
                rec.get("name",      ""),
                pred_display,
                f"{rec.get('confidence', 0):.1f}%",
                rec.get("model",     ""),
            ), tags=(tag,))

        vsb = ttk.Scrollbar(tbl_frame, orient="vertical",
                            command=tv.yview,
                            style="Mountain.Vertical.TScrollbar")
        tv.configure(yscrollcommand=vsb.set)
        tv.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

    def _clear_history(self):
        if show_message(self, "Confirm", "Clear all prediction history?", "question"):
            self.dm.clear_prediction_history()
            self._refresh_history_tab()

    def _on_tab_change(self, event):
        tab = self._nb.index("current")
        if tab == 1:
            self._refresh_compare_tab()
        elif tab == 2:
            self._refresh_history_tab()


# ════════════════════════════════════════════════════════════════════
#  MODULE 5 — EXPEDITION LOGS (Reports)
# ════════════════════════════════════════════════════════════════════
class ExpeditionLogs(tk.Frame):
    """Reports generation module — CSV and PDF export."""
    def __init__(self, parent, dm: DataManager, ae: AnalyticsEngine):
        super().__init__(parent, bg=C["bg"])
        self.dm = dm
        self.ae = ae
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=C["primary"], height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📋  Expedition Logs  —  Reports & Export",
                 font=FONTS["heading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=24, pady=18)

        _, inner = scrollable_frame(self)

        # Report cards
        reports = [
            ("📈 Expedition Performance Report",
             "Full performance analytics with altitude distribution, top climbers,\n"
             "department rankings, and KPI summary.",
             self._export_performance_csv, self._export_performance_pdf),
            ("🏔️ Department Summit Report",
             "Expedition team rankings, headcount, avg altitude,\n"
             "resource allocation, and summit readiness scores.",
             self._export_dept_csv, self._export_dept_pdf),
            ("🌋 Avalanche Risk Report",
             "Attrition analysis by department, age group, salary band.\n"
             "Identifies high-risk climbers and expedition teams.",
             self._export_risk_csv, self._export_risk_pdf),
            ("💰 Resource Allocation Report",
             "Salary distribution, department resource allocation,\n"
             "and expedition resource gap analysis.",
             self._export_salary_csv, self._export_salary_pdf),
            ("📊 Full Climber Registry Export",
             "Complete employee dataset export with all columns\n"
             "and calculated altitude/risk fields.",
             self._export_full_csv, None),
        ]

        for title, desc, csv_fn, pdf_fn in reports:
            self._make_report_card(inner, title, desc, csv_fn, pdf_fn)

    def _make_report_card(self, parent, title, desc, csv_fn, pdf_fn):
        card = tk.Frame(parent, bg=C["bg_card"],
                        highlightbackground=C["border"],
                        highlightthickness=1)
        card.pack(fill="x", padx=20, pady=8)
        body = tk.Frame(card, bg=C["bg_card"], padx=20, pady=14)
        body.pack(fill="x")

        tk.Label(body, text=title, font=FONTS["subheading"],
                 bg=C["bg_card"], fg=C["primary"]).pack(anchor="w")
        tk.Label(body, text=desc, font=FONTS["small"],
                 bg=C["bg_card"], fg=C["text_secondary"],
                 justify="left").pack(anchor="w", pady=(4, 8))

        btn_row = tk.Frame(body, bg=C["bg_card"])
        btn_row.pack(anchor="w")

        ttk.Button(btn_row, text="📄 Export CSV",
                   style="Success.TButton",
                   command=csv_fn).pack(side="left", padx=(0, 8))
        if pdf_fn:
            ttk.Button(btn_row, text="📑 Export PDF",
                       style="Primary.TButton",
                       command=pdf_fn).pack(side="left")

    def _get_save_path(self, default_name, ext):
        path = filedialog.asksaveasfilename(
            initialdir=str(REPORTS_DIR),
            initialfile=default_name,
            defaultextension=ext,
            filetypes=[(f"{ext.upper()} files", f"*{ext}"),
                       ("All files", "*.*")],
            title="Save Report")
        return path

    def _export_performance_csv(self):
        path = self._get_save_path("expedition_performance_report.csv", ".csv")
        if path:
            stats = self.ae.get_performance_stats()
            df    = self.ae.get_department_ranking()
            df.to_csv(path, index=False)
            show_message(self, "Exported", f"Report saved to:\n{path}", "info")

    def _export_performance_pdf(self):
        self._generate_pdf("Expedition Performance Report",
                           "expedition_performance_report.pdf",
                           self.ae.get_department_ranking())

    def _export_dept_csv(self):
        path = self._get_save_path("department_summit_report.csv", ".csv")
        if path:
            self.ae.get_department_ranking().to_csv(path, index=False)
            show_message(self, "Exported", f"Dept report saved:\n{path}", "info")

    def _export_dept_pdf(self):
        self._generate_pdf("Department Summit Report",
                           "department_summit_report.pdf",
                           self.ae.get_department_ranking())

    def _export_risk_csv(self):
        path = self._get_save_path("avalanche_risk_report.csv", ".csv")
        if path and not self.dm.df.empty:
            risk_df = self.dm.df[self.dm.df["Attrition"] == "Yes"].copy()
            risk_df.to_csv(path, index=False)
            show_message(self, "Exported", f"Risk report saved:\n{path}", "info")

    def _export_risk_pdf(self):
        if not self.dm.df.empty:
            risk_df = self.dm.df[self.dm.df["Attrition"] == "Yes"].copy()
            self._generate_pdf("Avalanche Risk Report",
                               "avalanche_risk_report.pdf", risk_df)

    def _export_salary_csv(self):
        path = self._get_save_path("resource_allocation_report.csv", ".csv")
        if path and not self.dm.df.empty:
            sal_df = self.dm.df[["EmployeeID", "Name", "Department",
                                  "JobRole", "MonthlyIncome",
                                  "YearsAtCompany"]].copy()
            sal_df.to_csv(path, index=False)
            show_message(self, "Exported", f"Salary report saved:\n{path}", "info")

    def _export_salary_pdf(self):
        if not self.dm.df.empty:
            sal_df = self.dm.df[["EmployeeID", "Name", "Department",
                                  "MonthlyIncome"]].head(100)
            self._generate_pdf("Resource Allocation Report",
                               "resource_allocation_report.pdf", sal_df)

    def _export_full_csv(self):
        path = self._get_save_path("full_climber_registry.csv", ".csv")
        if path:
            ok = self.dm.export_csv(path)
            if ok:
                show_message(self, "Exported",
                             f"Full registry exported:\n{path}", "info")
            else:
                show_message(self, "Error", "Export failed.", "error")

    def _generate_pdf(self, report_title: str, default_name: str, df=None):
        path = self._get_save_path(default_name, ".pdf")
        if not path:
            return
        try:
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                             Paragraph, Spacer, HRFlowable)
            from reportlab.lib.units import cm

            doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                                    topMargin=1.5*cm, bottomMargin=1.5*cm,
                                    leftMargin=1.5*cm, rightMargin=1.5*cm)
            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "Title", parent=styles["Heading1"],
                textColor=colors.HexColor("#1B3A6B"),
                fontSize=18, spaceAfter=4)
            sub_style = ParagraphStyle(
                "Sub", parent=styles["Normal"],
                textColor=colors.HexColor("#5A6A7E"),
                fontSize=10, spaceAfter=12)

            story = [
                Paragraph(f"🏔️  Mountain Expedition Performance Intelligence Platform",
                          title_style),
                Paragraph(f"{report_title}  —  Generated: "
                          f"{datetime.now().strftime('%Y-%m-%d %H:%M')}",
                          sub_style),
                HRFlowable(width="100%", thickness=2,
                           color=colors.HexColor("#1B3A6B")),
                Spacer(1, 0.4*cm),
            ]

            if df is not None and not df.empty:
                df_str = df.copy().fillna("").astype(str)
                header = list(df_str.columns)
                data   = [header] + df_str.values.tolist()

                col_widths = [max(len(str(v)) for v in [header[i]] +
                                  df_str.iloc[:, i].tolist()) * 0.22 * cm
                              for i in range(len(header))]
                col_widths = [max(w, 1.8*cm) for w in col_widths]

                tbl = Table(data, colWidths=col_widths, repeatRows=1)
                tbl.setStyle(TableStyle([
                    ("BACKGROUND",  (0, 0), (-1, 0), colors.HexColor("#1B3A6B")),
                    ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
                    ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE",    (0, 0), (-1, 0), 8),
                    ("FONTSIZE",    (0, 1), (-1, -1), 7),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                     [colors.white, colors.HexColor("#F0F4F8")]),
                    ("GRID",        (0, 0), (-1, -1), 0.3,
                     colors.HexColor("#D1DCE8")),
                    ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING",     (0, 0), (-1, -1), 4),
                ]))
                story.append(tbl)

            doc.build(story)
            show_message(self, "PDF Exported",
                         f"PDF report saved to:\n{path}", "info")
        except ImportError:
            show_message(self, "PDF Unavailable",
                         "ReportLab not installed.\n"
                         "Run: python -m pip install reportlab", "warning")
        except Exception as e:
            show_message(self, "PDF Error", f"Failed to generate PDF:\n{e}", "error")


# ════════════════════════════════════════════════════════════════════
#  MODULE 6 — BASE CAMP CONFIGURATION (Settings)
# ════════════════════════════════════════════════════════════════════
class BaseCampConfig(tk.Frame):
    def __init__(self, parent, dm: DataManager, pe: PredictionEngine,
                 refresh_callback=None):
        super().__init__(parent, bg=C["bg"])
        self.dm = dm
        self.pe = pe
        self.refresh_callback = refresh_callback
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=C["primary"], height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="⚙️  Base Camp Configuration  —  Settings",
                 font=FONTS["heading"], bg=C["primary"],
                 fg=C["text_light"]).pack(side="left", padx=24, pady=18)

        _, inner = scrollable_frame(self)

        # ── Dataset Settings ─────────────────────────────────────────
        self._make_section(inner, "📂 Dataset Configuration", [
            ("CSV Dataset Path", "csv_path", None),
        ])

        # Load new dataset button
        btn_frame = tk.Frame(inner, bg=C["bg"])
        btn_frame.pack(fill="x", padx=24, pady=(0, 8))
        ttk.Button(btn_frame, text="📂 Browse CSV Dataset",
                   style="Primary.TButton",
                   command=self._browse_csv).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="🔄 Reload Dataset",
                   style="Warning.TButton",
                   command=self._reload_dataset).pack(side="left")

        # ── ML Settings ──────────────────────────────────────────────
        self._make_section(inner, "🤖 Machine Learning Settings", [])

        ml_frame = tk.Frame(inner, bg=C["bg"])
        ml_frame.pack(fill="x", padx=24, pady=(0, 12))
        ttk.Button(ml_frame, text="🏋️ Retrain All Models",
                   style="Success.TButton",
                   command=self._retrain).pack(side="left", padx=(0, 8))
        self._train_status = tk.Label(ml_frame, text="",
                                      font=FONTS["small"],
                                      bg=C["bg"], fg=C["text_secondary"])
        self._train_status.pack(side="left")

        # ── About ────────────────────────────────────────────────────
        self._make_section(inner, "ℹ️ About This Application", [])

        about = tk.Frame(inner, bg=C["bg_card"],
                         highlightbackground=C["border"],
                         highlightthickness=1)
        about.pack(fill="x", padx=24, pady=(0, 12))
        about_body = tk.Frame(about, bg=C["bg_card"], padx=20, pady=16)
        about_body.pack(fill="x")

        about_lines = [
            ("Application", "Mountain Expedition Performance Intelligence Platform"),
            ("Purpose",     "AI-Based Employee Performance and Attrition Prediction"),
            ("Dataset",     "IBM HR Analytics Employee Attrition Dataset"),
            ("ML Models",   "Logistic Regression + Decision Tree (Scikit-Learn)"),
            ("Framework",   "Python · Tkinter · Pandas · Matplotlib · Scikit-Learn"),
            ("Reports",     "CSV export · PDF via ReportLab"),
        ]
        for i, (label, val) in enumerate(about_lines):
            bg = C["bg_card"] if i % 2 == 0 else C["bg"]
            row = tk.Frame(about_body, bg=bg)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, width=16, anchor="w",
                     font=FONTS["small_bold"], bg=bg,
                     fg=C["text_secondary"]).pack(side="left", padx=8, pady=4)
            tk.Label(row, text=val, anchor="w",
                     font=FONTS["body"], bg=bg,
                     fg=C["text_primary"]).pack(side="left")

    def _make_section(self, parent, title, fields):
        tk.Label(parent, text=f"  {title}",
                 font=FONTS["subheading"], bg=C["bg_header"],
                 fg=C["primary"], anchor="w").pack(fill="x", pady=(14, 4))
        tk.Frame(parent, height=1, bg=C["border"]).pack(fill="x", padx=24)

    def _browse_csv(self):
        path = filedialog.askopenfilename(
            title="Select IBM HR Dataset CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if path:
            self.dm.update_setting("csv_path", path)
            show_message(self, "Path Updated",
                         f"Dataset path updated.\nClick 'Reload Dataset' to apply.",
                         "info")

    def _reload_dataset(self):
        ok = self.dm.load_csv()
        if ok:
            show_message(self, "Reloaded",
                         f"Dataset loaded: {len(self.dm.df):,} records.", "info")
            if self.refresh_callback:
                self.refresh_callback()
        else:
            show_message(self, "Error",
                         "Could not load dataset. Check the file path.", "error")

    def _retrain(self):
        self._train_status.config(text="⏳ Training…", fg=C["warning"])
        self.update()

        def _worker():
            self.pe.train()
            self._train_status.config(
                text=f"✅ Done! Best: {self.pe.best_model}",
                fg=C["success"])

        threading.Thread(target=_worker, daemon=True).start()
