"""
main.py — Mountain Expedition Performance Intelligence Platform

Root Tkinter application entry point.
  - MountainExpeditionApp : root window + sidebar navigation
  - Sidebar with 6 modules, animated active-state highlighting
  - Module frames swap in/out on sidebar click
  - Global theme applied via utils.configure_styles()

Run:
    python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
from pathlib import Path

# ── Internal modules ───────────────────────────────────────────────
from utils import (COLORS as C, FONTS, NAV_ITEMS, configure_styles,
                   show_message)
from database import DataManager
from analytics import AnalyticsEngine
from prediction import PredictionEngine
from dashboard import (ExpeditionCommandCenter, ClimberRegistry,
                       AltitudeIntelligenceHub, SummitSurvivalPredictor,
                       ExpeditionLogs, BaseCampConfig)


# ════════════════════════════════════════════════════════════════════
#  SPLASH SCREEN
# ════════════════════════════════════════════════════════════════════
class SplashScreen(tk.Toplevel):
    """
    Startup splash screen shown while DataManager loads the IBM dataset.
    """
    def __init__(self, root: tk.Tk):
        super().__init__(root)
        self.root = root
        w, h = 520, 320
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - w) // 2
        y  = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.overrideredirect(True)
        self.configure(bg=C["primary"])
        self.lift()
        self._build()

    def _build(self):
        # Top accent
        tk.Frame(self, bg=C["warning"], height=5).pack(fill="x")

        body = tk.Frame(self, bg=C["primary"])
        body.pack(fill="both", expand=True, padx=50, pady=30)

        tk.Label(body, text="🏔️", font=("Segoe UI Emoji", 52),
                 bg=C["primary"]).pack()
        tk.Label(body,
                 text="Mountain Expedition",
                 font=("Segoe UI", 20, "bold"),
                 bg=C["primary"], fg=C["text_light"]).pack()
        tk.Label(body,
                 text="Performance Intelligence Platform",
                 font=("Segoe UI", 11),
                 bg=C["primary"], fg=C["secondary_light"]).pack()
        tk.Label(body,
                 text="AI-Based Employee Performance\nand Attrition Prediction System",
                 font=("Segoe UI", 9),
                 bg=C["primary"], fg=C["secondary"],
                 justify="center").pack(pady=(6, 20))

        self._status = tk.Label(body, text="⛰️  Loading expedition data...",
                                font=FONTS["small"],
                                bg=C["primary"], fg=C["secondary_light"])
        self._status.pack()

        self._bar = ttk.Progressbar(body, mode="indeterminate", length=360)
        self._bar.pack(pady=8)
        self._bar.start(12)

        tk.Label(body, text="Python · Tkinter · Pandas · Scikit-Learn · Matplotlib",
                 font=("Segoe UI", 8),
                 bg=C["primary"], fg=C["secondary"]).pack(pady=(10, 0))

    def set_status(self, text: str):
        self._status.config(text=text)
        self.update()

    def close(self):
        self._bar.stop()
        self.destroy()


# ════════════════════════════════════════════════════════════════════
#  SIDEBAR BUTTON
# ════════════════════════════════════════════════════════════════════
class SidebarButton(tk.Frame):
    """
    A single sidebar navigation item with icon, label, and
    active/hover state highlights.
    """
    def __init__(self, parent, icon: str, label: str, subtitle: str,
                 command, is_active: bool = False):
        super().__init__(parent, bg=C["bg_sidebar"], cursor="hand2")
        self._command  = command
        self._active   = is_active
        self._icon     = icon
        self._label    = label
        self._subtitle = subtitle
        self._build()
        self._set_state(is_active)
        self.bind("<Enter>", self._on_hover)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        for child in self.winfo_children():
            child.bind("<Button-1>", self._on_click)

    def _build(self):
        self._bar = tk.Frame(self, width=4, bg=C["bg_sidebar"])
        self._bar.pack(side="left", fill="y")

        body = tk.Frame(self, bg=C["bg_sidebar"], padx=8, pady=10)
        body.pack(side="left", fill="both", expand=True)
        body.bind("<Button-1>", self._on_click)
        body.bind("<Enter>", self._on_hover)
        body.bind("<Leave>", self._on_leave)

        self._icon_lbl = tk.Label(body, text=self._icon,
                                   font=("Segoe UI Emoji", 16),
                                   bg=C["bg_sidebar"], fg=C["sidebar_text"])
        self._icon_lbl.pack(anchor="w")
        self._icon_lbl.bind("<Button-1>", self._on_click)

        self._name_lbl = tk.Label(body, text=self._label,
                                   font=FONTS["nav_bold"],
                                   bg=C["bg_sidebar"], fg=C["sidebar_text"])
        self._name_lbl.pack(anchor="w")
        self._name_lbl.bind("<Button-1>", self._on_click)

        self._sub_lbl  = tk.Label(body, text=self._subtitle,
                                   font=FONTS["small"],
                                   bg=C["bg_sidebar"],
                                   fg="#6A88A8",
                                   wraplength=160, justify="left")
        self._sub_lbl.pack(anchor="w")
        self._sub_lbl.bind("<Button-1>", self._on_click)

    def _set_state(self, active: bool):
        self._active = active
        if active:
            bg      = C["sidebar_active"]
            fg      = C["text_light"]
            bar_bg  = C["warning"]
        else:
            bg      = C["bg_sidebar"]
            fg      = C["sidebar_text"]
            bar_bg  = C["bg_sidebar"]

        self.configure(bg=bg)
        self._bar.configure(bg=bar_bg)
        for widget in [self._icon_lbl, self._name_lbl, self._sub_lbl]:
            try:
                widget.configure(bg=bg, fg=fg if widget != self._sub_lbl
                                 else ("#B8D0E8" if not active else "#A8D4F0"))
            except Exception:
                pass

    def set_active(self, active: bool):
        self._set_state(active)

    def _on_hover(self, _=None):
        if not self._active:
            self.configure(bg=C["sidebar_hover"])
            for child in self.winfo_children():
                try:
                    child.configure(bg=C["sidebar_hover"])
                except Exception:
                    pass

    def _on_leave(self, _=None):
        if not self._active:
            self.configure(bg=C["bg_sidebar"])
            for child in self.winfo_children():
                try:
                    child.configure(bg=C["bg_sidebar"])
                except Exception:
                    pass

    def _on_click(self, _=None):
        self._command()


# ════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ════════════════════════════════════════════════════════════════════
class MountainExpeditionApp(tk.Tk):
    """
    Root Tkinter window.

    Layout:
        ┌─────────────┬──────────────────────────────┐
        │   SIDEBAR   │        CONTENT AREA          │
        │  (200 px)   │    (module frames swap)      │
        └─────────────┴──────────────────────────────┘

    Modules (6):
        0  Dashboard         → ExpeditionCommandCenter
        1  Employees         → ClimberRegistry
        2  Analytics         → AltitudeIntelligenceHub
        3  Prediction        → SummitSurvivalPredictor
        4  Reports           → ExpeditionLogs
        5  Settings          → BaseCampConfig
    """

    MODULE_NAMES = [
        "Dashboard", "Employees", "Analytics",
        "Prediction", "Reports", "Settings"
    ]

    def __init__(self):
        super().__init__()
        self._active_module = 0
        self._sidebar_btns  = []
        self._module_frames = {}   # Dict: index → Frame
        self._current_frame = None

        self._configure_window()
        configure_styles(self)
        self._show_splash()

    # ── Window Setup ─────────────────────────────────────────────────

    def _configure_window(self):
        self.title("🏔️  Mountain Expedition Performance Intelligence Platform")
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        w, h = min(1400, sw - 60), min(860, sh - 60)
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.minsize(1100, 700)
        self.configure(bg=C["bg"])
        self.withdraw()  # Hidden until splash done

    # ── Splash → Init ────────────────────────────────────────────────

    def _show_splash(self):
        self.splash = SplashScreen(self)
        self.after(200, self._init_app)

    def _init_app(self):
        """Load data in a background thread so splash can animate."""
        def _load():
            self.splash.set_status("⛰️  Loading IBM HR dataset...")
            self.dm = DataManager()

            self.splash.set_status("📊  Initialising analytics engine...")
            self.ae = AnalyticsEngine(self.dm)

            self.splash.set_status("🤖  Preparing ML prediction engine...")
            self.pe = PredictionEngine(self.dm)

            self.splash.set_status("🎨  Building expedition interface...")
            self.after(0, self._build_ui)

        threading.Thread(target=_load, daemon=True).start()

    def _build_ui(self):
        self._build_layout()
        self._build_sidebar()
        self._build_status_bar()
        self._init_modules()
        self._navigate_to(0)

        self.splash.close()
        self.deiconify()
        self.lift()
        self.focus_force()

    # ── Layout ───────────────────────────────────────────────────────

    def _build_layout(self):
        self._sidebar_frame = tk.Frame(self, bg=C["bg_sidebar"], width=210)
        self._sidebar_frame.pack(side="left", fill="y")
        self._sidebar_frame.pack_propagate(False)

        self._content_frame = tk.Frame(self, bg=C["bg"])
        self._content_frame.pack(side="left", fill="both", expand=True)

    # ── Sidebar ──────────────────────────────────────────────────────

    def _build_sidebar(self):
        # ── Brand block ──────────────────────────────────────────────
        brand = tk.Frame(self._sidebar_frame, bg=C["primary_dark"],
                         height=100)
        brand.pack(fill="x")
        brand.pack_propagate(False)

        tk.Label(brand, text="🏔️",
                 font=("Segoe UI Emoji", 28),
                 bg=C["primary_dark"]).pack(pady=(14, 0))
        tk.Label(brand, text="MEPIP",
                 font=("Segoe UI", 10, "bold"),
                 bg=C["primary_dark"], fg=C["text_light"]).pack()
        tk.Label(brand, text="Expedition Platform",
                 font=("Segoe UI", 7),
                 bg=C["primary_dark"], fg=C["secondary"]).pack()

        # Thin accent line
        tk.Frame(self._sidebar_frame, bg=C["warning"], height=2).pack(fill="x")

        # ── Nav Buttons ──────────────────────────────────────────────
        nav_container = tk.Frame(self._sidebar_frame, bg=C["bg_sidebar"])
        nav_container.pack(fill="both", expand=True, pady=8)

        for i, (icon, label, subtitle) in enumerate(NAV_ITEMS):
            btn = SidebarButton(
                nav_container,
                icon=icon, label=label, subtitle=subtitle,
                command=lambda idx=i: self._navigate_to(idx),
                is_active=(i == 0),
            )
            btn.pack(fill="x", padx=4, pady=2)
            self._sidebar_btns.append(btn)

        # ── Footer ───────────────────────────────────────────────────
        tk.Frame(self._sidebar_frame, bg=C["primary_dark"], height=1).pack(fill="x")
        footer = tk.Frame(self._sidebar_frame, bg=C["primary_dark"])
        footer.pack(fill="x", pady=8)
        tk.Label(footer, text="IBM HR Analytics Dataset",
                 font=("Segoe UI", 7),
                 bg=C["primary_dark"], fg=C["secondary"]).pack()
        tk.Label(footer, text="Scikit-Learn · Matplotlib",
                 font=("Segoe UI", 7),
                 bg=C["primary_dark"], fg=C["secondary"]).pack()

    # ── Status Bar ───────────────────────────────────────────────────

    def _build_status_bar(self):
        from datetime import datetime
        bar = tk.Frame(self._content_frame, bg=C["primary_dark"], height=22)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)

        kpi = self.dm.get_kpi_summary()

        status_items = [
            f"🧗 {kpi['total_employees']:,} Climbers",
            f"⛰️ Avg Altitude: {kpi['avg_performance']}/4",
            f"🌋 Avalanche Risk: {kpi['attrition_rate']}%",
            f"🏔️ Summit: {kpi['summit_progress']}%",
            f"📅 {datetime.now().strftime('%Y-%m-%d  %H:%M')}",
        ]
        for item in status_items:
            tk.Label(bar, text=item,
                     font=("Segoe UI", 7),
                     bg=C["primary_dark"],
                     fg=C["secondary_light"]).pack(side="left", padx=14)

        tk.Label(bar,
                 text="Mountain Expedition Performance Intelligence Platform",
                 font=("Segoe UI", 7),
                 bg=C["primary_dark"],
                 fg=C["secondary"]).pack(side="right", padx=14)

    # ── Module Initialization ────────────────────────────────────────

    def _init_modules(self):
        """
        Instantiate all 6 module frames and add to content area.
        All frames are created once and shown/hidden on navigation.
        """
        def _refresh_dashboard():
            if 0 in self._module_frames:
                frame = self._module_frames[0]
                frame.refresh()

        # 0 — Dashboard
        self._module_frames[0] = ExpeditionCommandCenter(
            self._content_frame, self.dm, self.ae, self.pe)

        # 1 — Employee Management
        self._module_frames[1] = ClimberRegistry(
            self._content_frame, self.dm)

        # 2 — Analytics
        self._module_frames[2] = AltitudeIntelligenceHub(
            self._content_frame, self.ae)

        # 3 — Prediction
        self._module_frames[3] = SummitSurvivalPredictor(
            self._content_frame, self.dm, self.pe)

        # 4 — Reports
        self._module_frames[4] = ExpeditionLogs(
            self._content_frame, self.dm, self.ae)

        # 5 — Settings
        self._module_frames[5] = BaseCampConfig(
            self._content_frame, self.dm, self.pe,
            refresh_callback=_refresh_dashboard)

        # Hide all initially
        for frame in self._module_frames.values():
            frame.pack_forget()

    # ── Navigation ───────────────────────────────────────────────────

    def _navigate_to(self, module_idx: int):
        """Switch visible module and update sidebar active state."""
        # Hide current frame
        if self._current_frame is not None:
            self._current_frame.pack_forget()

        # Show target frame
        target = self._module_frames.get(module_idx)
        if target:
            target.pack(fill="both", expand=True)
            self._current_frame = target

        # Update sidebar button states
        for i, btn in enumerate(self._sidebar_btns):
            btn.set_active(i == module_idx)

        self._active_module = module_idx

        # Update window title with module name
        module_label = NAV_ITEMS[module_idx][1]
        module_sub   = NAV_ITEMS[module_idx][2]
        self.title(f"🏔️  {module_sub}  —  Mountain Expedition Platform")


# ════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import sys

    # ── Check Python version ─────────────────────────────────────────
    if sys.version_info < (3, 9):
        print("ERROR: Python 3.9 or higher is required.")
        sys.exit(1)

    # ── Check required packages ──────────────────────────────────────
    missing = []
    for pkg, import_name in [
        ("pandas",      "pandas"),
        ("matplotlib",  "matplotlib"),
        ("sklearn",     "sklearn"),
        ("numpy",       "numpy"),
        ("joblib",      "joblib"),
    ]:
        try:
            __import__(import_name)
        except ImportError:
            missing.append(pkg)

    if missing:
        print(f"Missing packages: {', '.join(missing)}")
        print("Run: python -m pip install " + " ".join(missing))
        sys.exit(1)

    # ── Check IBM dataset ────────────────────────────────────────────
    data_path = Path(__file__).parent / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
    if not data_path.exists():
        print("\n" + "="*60)
        print("⚠️  IBM HR Dataset Not Found!")
        print("="*60)
        print(f"\nExpected file:\n  {data_path}\n")
        print("Please download the IBM HR Analytics dataset from:")
        print("  https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset")
        print("\nRename it to:  WA_Fn-UseC_-HR-Employee-Attrition.csv")
        print(f"Place it in:   {data_path.parent}")
        print("\nThe app will launch with empty data.")
        print("="*60 + "\n")

    # ── Launch ───────────────────────────────────────────────────────
    app = MountainExpeditionApp()
    app.mainloop()
