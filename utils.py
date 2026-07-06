"""
utils.py — Mountain Expedition Performance Intelligence Platform
Theme constants, dual-label dictionary, and reusable Tkinter widget helpers.
"""

import tkinter as tk
from tkinter import ttk, font as tkfont

# ─────────────────────────────────────────────
#  COLOR PALETTE — Mountain Expedition Theme
# ─────────────────────────────────────────────
COLORS = {
    # Primary palette
    "primary":        "#1B3A6B",   # Deep Mountain Blue
    "primary_light":  "#2D5AA0",   # Mid Mountain Blue
    "primary_dark":   "#0F2240",   # Dark Summit Blue

    # Secondary
    "secondary":      "#5BA4CF",   # Ice Blue
    "secondary_light":"#A8D4F0",   # Glacier Blue
    "secondary_dark": "#3080B0",   # Deep Ice

    # Semantic
    "success":        "#2D6A4F",   # Forest Green
    "success_light":  "#40916C",   # Meadow Green
    "warning":        "#E9A219",   # Amber
    "warning_light":  "#F4C64D",   # Sunlit Amber
    "danger":         "#C0392B",   # Avalanche Red
    "danger_light":   "#E74C3C",   # Alert Red

    # Backgrounds
    "bg":             "#F5F7FA",   # Snow White
    "bg_card":        "#FFFFFF",   # Pure White card
    "bg_sidebar":     "#1B3A6B",   # Sidebar Deep Blue
    "bg_header":      "#F0F4F8",   # Light header

    # Text
    "text_primary":   "#1A2B4A",   # Dark navy text
    "text_secondary": "#5A6A7E",   # Muted slate
    "text_light":     "#FFFFFF",   # White text on dark bg
    "text_accent":    "#2D5AA0",   # Blue accent text

    # Borders & dividers
    "border":         "#D1DCE8",   # Light blue-gray border
    "divider":        "#E8EEF4",   # Very light divider

    # Sidebar active item
    "sidebar_active": "#2D5AA0",
    "sidebar_hover":  "#243F70",
    "sidebar_text":   "#B8D0E8",
}

# ─────────────────────────────────────────────
#  FONTS
# ─────────────────────────────────────────────
FONTS = {
    "title":       ("Segoe UI", 22, "bold"),
    "heading":     ("Segoe UI", 14, "bold"),
    "subheading":  ("Segoe UI", 12, "bold"),
    "body":        ("Segoe UI", 10),
    "body_bold":   ("Segoe UI", 10, "bold"),
    "small":       ("Segoe UI", 9),
    "small_bold":  ("Segoe UI", 9, "bold"),
    "kpi_value":   ("Segoe UI", 24, "bold"),
    "kpi_label":   ("Segoe UI", 9),
    "nav":         ("Segoe UI", 11),
    "nav_bold":    ("Segoe UI", 11, "bold"),
    "mono":        ("Consolas", 10),
}

# ─────────────────────────────────────────────
#  DUAL LABEL SYSTEM
#  Mountain term → HR term
# ─────────────────────────────────────────────
DUAL_LABELS = {
    "Active Climbers":            "Active Climbers (Total Employees)",
    "Average Altitude Reached":   "Avg Altitude (Performance Score)",
    "Gear Acquisition Rate":      "Gear Rate (Training Completion %)",
    "Avalanche Risk Index":       "Avalanche Risk (Attrition Risk %)",
    "Summit Progress":            "Summit Progress (Annual Goal %)",
    "Expedition Team Ranking":    "Expedition Team Ranking (Dept. Rank)",
    "Avalanche Risk Detected":    "Avalanche Risk Detected (Likely to Leave)",
    "Safe Route Identified":      "Safe Route Identified (Likely to Stay)",
    "Altitude Distribution":      "Altitude Distribution (Performance)",
    "Expedition Resources":       "Expedition Resources (Salary)",
    "Climber Registry":           "Climber Registry (Employee Management)",
    "Altitude Intelligence Hub":  "Altitude Intelligence (Analytics)",
    "Summit Survival Predictor":  "Summit Predictor (Attrition Prediction)",
}

# ─────────────────────────────────────────────
#  NAV ITEMS
# ─────────────────────────────────────────────
NAV_ITEMS = [
    ("🏔️",  "Dashboard",         "Expedition Command Center"),
    ("🧗",  "Employees",         "Climber Registry"),
    ("📊",  "Analytics",         "Altitude Intelligence Hub"),
    ("🎯",  "Prediction",        "Summit Survival Predictor"),
    ("📋",  "Reports",           "Expedition Logs"),
    ("⚙️",  "Settings",          "Base Camp Configuration"),
]

# ─────────────────────────────────────────────
#  CONFIGURE TTK STYLE
# ─────────────────────────────────────────────
def configure_styles(root: tk.Tk):
    style = ttk.Style(root)
    style.theme_use("clam")

    # ── Treeview ──────────────────────────────
    style.configure("Mountain.Treeview",
                    background=COLORS["bg_card"],
                    foreground=COLORS["text_primary"],
                    rowheight=28,
                    fieldbackground=COLORS["bg_card"],
                    borderwidth=0,
                    font=FONTS["body"])
    style.configure("Mountain.Treeview.Heading",
                    background=COLORS["primary"],
                    foreground=COLORS["text_light"],
                    font=FONTS["body_bold"],
                    relief="flat")
    style.map("Mountain.Treeview",
              background=[("selected", COLORS["secondary"])],
              foreground=[("selected", COLORS["text_light"])])
    style.map("Mountain.Treeview.Heading",
              background=[("active", COLORS["primary_light"])])

    # ── Buttons ───────────────────────────────
    style.configure("Primary.TButton",
                    background=COLORS["primary"],
                    foreground=COLORS["text_light"],
                    font=FONTS["body_bold"],
                    borderwidth=0,
                    focuscolor="none",
                    padding=(12, 7))
    style.map("Primary.TButton",
              background=[("active", COLORS["primary_light"]),
                          ("pressed", COLORS["primary_dark"])])

    style.configure("Success.TButton",
                    background=COLORS["success"],
                    foreground=COLORS["text_light"],
                    font=FONTS["body_bold"],
                    borderwidth=0,
                    focuscolor="none",
                    padding=(12, 7))
    style.map("Success.TButton",
              background=[("active", COLORS["success_light"])])

    style.configure("Danger.TButton",
                    background=COLORS["danger"],
                    foreground=COLORS["text_light"],
                    font=FONTS["body_bold"],
                    borderwidth=0,
                    focuscolor="none",
                    padding=(12, 7))
    style.map("Danger.TButton",
              background=[("active", COLORS["danger_light"])])

    style.configure("Warning.TButton",
                    background=COLORS["warning"],
                    foreground=COLORS["text_light"],
                    font=FONTS["body_bold"],
                    borderwidth=0,
                    focuscolor="none",
                    padding=(12, 7))
    style.map("Warning.TButton",
              background=[("active", COLORS["warning_light"])])

    # ── Entry ─────────────────────────────────
    style.configure("Mountain.TEntry",
                    fieldbackground=COLORS["bg_card"],
                    foreground=COLORS["text_primary"],
                    bordercolor=COLORS["border"],
                    lightcolor=COLORS["border"],
                    darkcolor=COLORS["border"],
                    insertcolor=COLORS["primary"],
                    font=FONTS["body"],
                    padding=(6, 5))

    # ── Combobox ──────────────────────────────
    style.configure("Mountain.TCombobox",
                    fieldbackground=COLORS["bg_card"],
                    foreground=COLORS["text_primary"],
                    background=COLORS["bg_card"],
                    arrowcolor=COLORS["primary"],
                    font=FONTS["body"],
                    padding=(6, 5))
    style.map("Mountain.TCombobox",
              fieldbackground=[("readonly", COLORS["bg_card"])],
              selectbackground=[("readonly", COLORS["secondary_light"])],
              selectforeground=[("readonly", COLORS["text_primary"])])

    # ── Notebook / Tabs ───────────────────────
    style.configure("Mountain.TNotebook",
                    background=COLORS["bg"],
                    borderwidth=0)
    style.configure("Mountain.TNotebook.Tab",
                    background=COLORS["bg_header"],
                    foreground=COLORS["text_secondary"],
                    font=FONTS["body_bold"],
                    padding=(14, 8),
                    borderwidth=0)
    style.map("Mountain.TNotebook.Tab",
              background=[("selected", COLORS["primary"]),
                          ("active", COLORS["secondary_light"])],
              foreground=[("selected", COLORS["text_light"]),
                          ("active", COLORS["text_primary"])])

    # ── Scrollbar ─────────────────────────────
    style.configure("Mountain.Vertical.TScrollbar",
                    background=COLORS["bg_header"],
                    troughcolor=COLORS["divider"],
                    arrowcolor=COLORS["primary"],
                    borderwidth=0,
                    width=10)
    style.configure("Mountain.Horizontal.TScrollbar",
                    background=COLORS["bg_header"],
                    troughcolor=COLORS["divider"],
                    arrowcolor=COLORS["primary"],
                    borderwidth=0,
                    width=10)

    # ── Label Frame ───────────────────────────
    style.configure("Card.TLabelframe",
                    background=COLORS["bg_card"],
                    bordercolor=COLORS["border"],
                    relief="solid",
                    borderwidth=1)
    style.configure("Card.TLabelframe.Label",
                    background=COLORS["bg_card"],
                    foreground=COLORS["primary"],
                    font=FONTS["subheading"])

    # ── Progressbar ───────────────────────────
    style.configure("Summit.Horizontal.TProgressbar",
                    troughcolor=COLORS["divider"],
                    background=COLORS["primary"],
                    borderwidth=0,
                    thickness=12)
    style.configure("Green.Horizontal.TProgressbar",
                    troughcolor=COLORS["divider"],
                    background=COLORS["success"],
                    borderwidth=0,
                    thickness=8)
    style.configure("Red.Horizontal.TProgressbar",
                    troughcolor=COLORS["divider"],
                    background=COLORS["danger"],
                    borderwidth=0,
                    thickness=8)


# ─────────────────────────────────────────────
#  WIDGET FACTORY HELPERS
# ─────────────────────────────────────────────
def section_title(parent, text, pady=(18, 6)):
    """Renders a section heading with a bottom divider line."""
    frame = tk.Frame(parent, bg=COLORS["bg"])
    frame.pack(fill="x", padx=24, pady=pady)
    tk.Label(frame, text=text,
             font=FONTS["heading"],
             bg=COLORS["bg"],
             fg=COLORS["primary"]).pack(anchor="w")
    tk.Frame(frame, height=2, bg=COLORS["primary_light"]).pack(fill="x", pady=(4, 0))
    return frame


def make_card(parent, title=None, width=None, height=None, padx=8, pady=8):
    """Returns a white card frame with optional title."""
    outer = tk.Frame(parent,
                     bg=COLORS["bg_card"],
                     highlightbackground=COLORS["border"],
                     highlightthickness=1,
                     bd=0)
    if title:
        header = tk.Frame(outer, bg=COLORS["bg_card"])
        header.pack(fill="x", padx=padx, pady=(padx, 0))
        tk.Label(header, text=title,
                 font=FONTS["subheading"],
                 bg=COLORS["bg_card"],
                 fg=COLORS["primary"]).pack(anchor="w")
        tk.Frame(outer, height=1, bg=COLORS["border"]).pack(fill="x", padx=padx)

    inner = tk.Frame(outer, bg=COLORS["bg_card"])
    inner.pack(fill="both", expand=True, padx=padx, pady=pady)
    return outer, inner


def make_kpi_card(parent, title, value, subtitle="", color=None, icon=""):
    """Creates a KPI metric card widget and returns the frame."""
    c = color or COLORS["primary"]
    frame = tk.Frame(parent,
                     bg=COLORS["bg_card"],
                     highlightbackground=COLORS["border"],
                     highlightthickness=1,
                     bd=0)

    # Top accent bar
    accent = tk.Frame(frame, bg=c, height=4)
    accent.pack(fill="x")

    body = tk.Frame(frame, bg=COLORS["bg_card"], padx=14, pady=12)
    body.pack(fill="both", expand=True)

    # Icon + value row
    top_row = tk.Frame(body, bg=COLORS["bg_card"])
    top_row.pack(fill="x")
    tk.Label(top_row, text=icon, font=("Segoe UI Emoji", 18),
             bg=COLORS["bg_card"], fg=c).pack(side="left")
    val_lbl = tk.Label(top_row, text=str(value),
                       font=FONTS["kpi_value"],
                       bg=COLORS["bg_card"],
                       fg=c)
    val_lbl.pack(side="right")

    # Title
    tk.Label(body, text=title,
             font=FONTS["small_bold"],
             bg=COLORS["bg_card"],
             fg=COLORS["text_primary"],
             wraplength=160,
             justify="left").pack(anchor="w", pady=(4, 0))

    # Subtitle
    if subtitle:
        tk.Label(body, text=subtitle,
                 font=FONTS["small"],
                 bg=COLORS["bg_card"],
                 fg=COLORS["text_secondary"],
                 wraplength=160,
                 justify="left").pack(anchor="w")

    return frame, val_lbl


def labeled_entry(parent, label_text, row, col=0, width=28,
                  combo_values=None, default=None):
    """Renders a label + Entry or Combobox pair inside a grid parent."""
    tk.Label(parent, text=label_text,
             font=FONTS["small_bold"],
             bg=COLORS["bg_card"],
             fg=COLORS["text_primary"]).grid(row=row, column=col,
                                             sticky="w", padx=(0, 8), pady=4)
    if combo_values:
        var = tk.StringVar(value=default or "")
        widget = ttk.Combobox(parent, textvariable=var,
                              values=combo_values,
                              state="readonly",
                              style="Mountain.TCombobox",
                              width=width - 2)
        if default:
            widget.set(default)
    else:
        var = tk.StringVar(value=default or "")
        widget = ttk.Entry(parent, textvariable=var,
                           style="Mountain.TEntry",
                           width=width)
    widget.grid(row=row, column=col + 1, sticky="ew", padx=(0, 12), pady=4)
    return widget, var


def scrollable_frame(parent, bg=None):
    """Creates a scrollable frame and returns (canvas, inner_frame)."""
    bg = bg or COLORS["bg"]
    canvas = tk.Canvas(parent, bg=bg, bd=0, highlightthickness=0)
    scrollbar = ttk.Scrollbar(parent, orient="vertical",
                              command=canvas.yview,
                              style="Mountain.Vertical.TScrollbar")
    inner = tk.Frame(canvas, bg=bg)
    inner_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def _on_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(inner_id, width=canvas.winfo_width())

    inner.bind("<Configure>", _on_configure)
    canvas.bind("<Configure>",
                lambda e: canvas.itemconfig(inner_id, width=canvas.winfo_width()))
    canvas.configure(yscrollcommand=scrollbar.set)

    # Mouse wheel
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", _on_mousewheel)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return canvas, inner


def tooltip(widget, text):
    """Attach a simple tooltip to a widget."""
    tip_window = []

    def show(_):
        x = widget.winfo_rootx() + 20
        y = widget.winfo_rooty() + widget.winfo_height() + 4
        tw = tk.Toplevel(widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tk.Label(tw, text=text,
                 background="#FFFBE6",
                 foreground=COLORS["text_primary"],
                 relief="solid",
                 borderwidth=1,
                 font=FONTS["small"],
                 padx=6, pady=4).pack()
        tip_window.append(tw)

    def hide(_):
        if tip_window:
            tip_window[0].destroy()
            tip_window.clear()

    widget.bind("<Enter>", show)
    widget.bind("<Leave>", hide)


def show_message(parent, title, message, kind="info"):
    """Display a styled message dialog."""
    from tkinter import messagebox
    if kind == "info":
        messagebox.showinfo(title, message, parent=parent)
    elif kind == "warning":
        messagebox.showwarning(title, message, parent=parent)
    elif kind == "error":
        messagebox.showerror(title, message, parent=parent)
    elif kind == "question":
        return messagebox.askyesno(title, message, parent=parent)
