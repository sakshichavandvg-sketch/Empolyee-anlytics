"""
analytics.py — Mountain Expedition Performance Intelligence Platform

AnalyticsEngine: generates all Matplotlib figures embedded in the Tkinter GUI.
All chart functions return a matplotlib.figure.Figure object.

Modules:
  - Performance Dashboard  (Altitude Intelligence)
  - Department Comparison  (Expedition Team Comparison)
  - Salary Analysis        (Resource Allocation Dashboard)
  - Attrition Analysis     (Avalanche Risk Analysis)
  - Dashboard summary charts
"""

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import MaxNLocator

matplotlib.use("TkAgg")

# ── Color palette mirrored from utils.py (no circular import) ──────
C = {
    "primary":       "#1B3A6B",
    "primary_light": "#2D5AA0",
    "secondary":     "#5BA4CF",
    "success":       "#2D6A4F",
    "success_light": "#40916C",
    "warning":       "#E9A219",
    "danger":        "#C0392B",
    "bg":            "#F5F7FA",
    "card":          "#FFFFFF",
    "text":          "#1A2B4A",
    "muted":         "#5A6A7E",
    "border":        "#D1DCE8",
}

DEPT_COLORS = [
    "#1B3A6B", "#2D5AA0", "#5BA4CF", "#A8D4F0",
    "#2D6A4F", "#40916C", "#E9A219", "#C0392B",
    "#8E44AD", "#16A085",
]


def _base_style(fig, ax_list=None):
    """Apply the mountain theme to a figure."""
    fig.patch.set_facecolor(C["bg"])
    if ax_list is None:
        ax_list = fig.get_axes()
    for ax in ax_list:
        ax.set_facecolor(C["card"])
        ax.tick_params(colors=C["muted"], labelsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(C["border"])
        ax.spines["bottom"].set_color(C["border"])
        ax.title.set_color(C["primary"])
        ax.title.set_fontsize(10)
        ax.title.set_fontweight("bold")
        if ax.get_xlabel():
            ax.xaxis.label.set_color(C["muted"])
            ax.xaxis.label.set_fontsize(8)
        if ax.get_ylabel():
            ax.yaxis.label.set_color(C["muted"])
            ax.yaxis.label.set_fontsize(8)
    return fig


# ════════════════════════════════════════════════════════════════════
#  CLASS: AnalyticsEngine
# ════════════════════════════════════════════════════════════════════
class AnalyticsEngine:

    def __init__(self, data_manager):
        self.dm = data_manager

    @property
    def df(self) -> pd.DataFrame:
        return self.dm.df

    def _empty_fig(self, message="No data available.") -> plt.Figure:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.text(0.5, 0.5, message, ha="center", va="center",
                fontsize=12, color=C["muted"])
        ax.axis("off")
        fig.patch.set_facecolor(C["bg"])
        return fig

    # ════════════════════════════════════════════════════════════════
    #  DASHBOARD SUMMARY CHARTS (3 mini charts for dashboard page)
    # ════════════════════════════════════════════════════════════════

    def dashboard_altitude_distribution(self) -> plt.Figure:
        """Histogram of performance scores (altitude distribution)."""
        if self.df.empty or "PerformanceRating" not in self.df.columns:
            return self._empty_fig("No performance data.")

        fig, ax = plt.subplots(figsize=(5, 3), tight_layout=True)
        data = self.df["PerformanceRating"].dropna()
        counts = data.value_counts().sort_index()
        bars = ax.bar(counts.index.astype(str), counts.values,
                      color=[C["primary"], C["primary_light"],
                             C["secondary"], C["success"]],
                      edgecolor="white", linewidth=0.8, width=0.6)

        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1,
                    str(int(h)), ha="center", va="bottom",
                    fontsize=8, color=C["primary"], fontweight="bold")

        ax.set_title("Altitude Distribution\n(Performance Scores)", pad=8)
        ax.set_xlabel("Performance Rating (Altitude Level)")
        ax.set_ylabel("Number of Climbers")
        ax.set_xticks([0, 1, 2, 3])
        ax.set_xticklabels(["1\nBase", "2\nMid", "3\nHigh", "4\nSummit"])
        return _base_style(fig)

    def dashboard_dept_comparison(self) -> plt.Figure:
        """Bar chart: avg performance by department."""
        if self.df.empty or "Department" not in self.df.columns:
            return self._empty_fig("No department data.")

        dept_perf = (self.df.groupby("Department")["PerformanceRating"]
                     .mean().sort_values(ascending=True))

        fig, ax = plt.subplots(figsize=(5, 3), tight_layout=True)
        colors = [DEPT_COLORS[i % len(DEPT_COLORS)]
                  for i in range(len(dept_perf))]
        bars = ax.barh(dept_perf.index, dept_perf.values,
                       color=colors, edgecolor="white", linewidth=0.5)

        for bar, val in zip(bars, dept_perf.values):
            ax.text(val + 0.01, bar.get_y() + bar.get_height() / 2,
                    f"{val:.2f}", va="center", fontsize=8,
                    color=C["primary"], fontweight="bold")

        ax.set_title("Expedition Team Comparison\n(Avg Altitude by Dept)", pad=8)
        ax.set_xlabel("Average Performance Rating")
        ax.set_xlim(0, 4.5)
        return _base_style(fig)

    def dashboard_attrition_risk(self) -> plt.Figure:
        """Pie chart: attrition (avalanche risk) distribution."""
        if self.df.empty or "Attrition" not in self.df.columns:
            return self._empty_fig("No attrition data.")

        counts = self.df["Attrition"].value_counts()
        labels = []
        sizes  = []
        colors = []
        for val, color, label in [
            ("No",  C["success"],  "Safe Route\n(Staying)"),
            ("Yes", C["danger"],   "Avalanche Risk\n(Leaving)"),
        ]:
            if val in counts:
                labels.append(label)
                sizes.append(counts[val])
                colors.append(color)

        fig, ax = plt.subplots(figsize=(5, 3), tight_layout=True)
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, colors=colors,
            autopct="%1.1f%%", startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 2},
            textprops={"fontsize": 8, "color": C["text"]})
        for at in autotexts:
            at.set_fontsize(9)
            at.set_fontweight("bold")
            at.set_color("white")

        ax.set_title("Avalanche Risk Distribution\n(Attrition Analysis)", pad=8)
        fig.patch.set_facecolor(C["bg"])
        return fig

    # ════════════════════════════════════════════════════════════════
    #  TAB 1 — ALTITUDE PERFORMANCE DASHBOARD
    # ════════════════════════════════════════════════════════════════

    def performance_overview(self) -> plt.Figure:
        """4-panel performance overview figure."""
        if self.df.empty:
            return self._empty_fig()

        fig = plt.figure(figsize=(12, 8), tight_layout=True)
        gs  = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)
        fig.patch.set_facecolor(C["bg"])

        # ── Panel 1: Performance Distribution Bar ───────────────────
        ax1 = fig.add_subplot(gs[0, 0])
        data = self.df["PerformanceRating"].dropna()
        counts = data.value_counts().sort_index()
        bars = ax1.bar(counts.index.astype(str), counts.values,
                       color=[C["secondary"], C["primary_light"],
                               C["primary"], C["success"]],
                       edgecolor="white", linewidth=1)
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2, h + 0.5,
                     str(int(h)), ha="center", va="bottom",
                     fontsize=8, fontweight="bold", color=C["primary"])
        ax1.set_title("🏔️ Altitude Distribution\n(Performance Score)")
        ax1.set_xlabel("Performance Level")
        ax1.set_ylabel("Number of Climbers")
        altitude_labels = {1:"Base\n(1)", 2:"Mid\n(2)", 3:"High\n(3)", 4:"Summit\n(4)"}
        ax1.set_xticks(list(altitude_labels.keys()))
        ax1.set_xticklabels(list(altitude_labels.values()))

        # ── Panel 2: Top Departments by Avg Performance ─────────────
        ax2 = fig.add_subplot(gs[0, 1])
        if "Department" in self.df.columns:
            dept = (self.df.groupby("Department")["PerformanceRating"]
                    .mean().sort_values(ascending=False).head(6))
            colors = DEPT_COLORS[:len(dept)]
            bars2 = ax2.bar(range(len(dept)), dept.values,
                            color=colors, edgecolor="white")
            ax2.set_xticks(range(len(dept)))
            ax2.set_xticklabels(dept.index, rotation=30, ha="right", fontsize=7)
            for bar in bars2:
                h = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2, h + 0.01,
                         f"{h:.2f}", ha="center", va="bottom",
                         fontsize=7, fontweight="bold", color=C["primary"])
        ax2.set_title("🏔️ Expedition Teams\n(Avg Performance by Dept)")
        ax2.set_ylabel("Avg Performance Rating")
        ax2.set_ylim(0, 4.5)

        # ── Panel 3: Performance by Years at Company ─────────────────
        ax3 = fig.add_subplot(gs[1, 0])
        if "YearsAtCompany" in self.df.columns:
            bins = [0, 2, 5, 10, 15, 20, 50]
            labels = ["<2", "2-5", "5-10", "10-15", "15-20", "20+"]
            df2 = self.df.copy()
            df2["YearsBin"] = pd.cut(df2["YearsAtCompany"], bins=bins, labels=labels)
            grouped = df2.groupby("YearsBin", observed=True)["PerformanceRating"].mean()
            ax3.plot(grouped.index.astype(str), grouped.values,
                     marker="^", color=C["primary"], linewidth=2.5,
                     markersize=8, markerfacecolor=C["warning"])
            ax3.fill_between(range(len(grouped)), grouped.values,
                             alpha=0.15, color=C["primary"])
            ax3.set_xticks(range(len(grouped)))
            ax3.set_xticklabels(grouped.index.astype(str))
        ax3.set_title("⛰️ Altitude Progress\n(Performance vs Experience)")
        ax3.set_xlabel("Years At Company")
        ax3.set_ylabel("Avg Performance Rating")
        ax3.set_ylim(0, 4.5)

        # ── Panel 4: Job Satisfaction Distribution ───────────────────
        ax4 = fig.add_subplot(gs[1, 1])
        if "JobSatisfaction" in self.df.columns:
            sat = self.df["JobSatisfaction"].value_counts().sort_index()
            sat_colors = [C["danger"], C["warning"], C["secondary"], C["success"]]
            bars4 = ax4.bar(sat.index.astype(str), sat.values,
                            color=sat_colors[:len(sat)], edgecolor="white")
            for bar in bars4:
                h = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2, h + 0.3,
                         str(int(h)), ha="center", va="bottom",
                         fontsize=8, fontweight="bold", color=C["primary"])
            sat_labels = {1:"Low\n(1)", 2:"Med\n(2)", 3:"High\n(3)", 4:"Very High\n(4)"}
            ax4.set_xticks(list(sat_labels.keys()))
            ax4.set_xticklabels(list(sat_labels.values()))
        ax4.set_title("😊 Climber Morale\n(Job Satisfaction)")
        ax4.set_ylabel("Count")

        return _base_style(fig, fig.get_axes())

    # ════════════════════════════════════════════════════════════════
    #  TAB 2 — DEPARTMENT COMPARISON
    # ════════════════════════════════════════════════════════════════

    def department_comparison(self) -> plt.Figure:
        """Multi-panel department comparison."""
        if self.df.empty or "Department" not in self.df.columns:
            return self._empty_fig()

        fig = plt.figure(figsize=(12, 8), tight_layout=True)
        gs  = GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.4)
        fig.patch.set_facecolor(C["bg"])

        depts = self.df["Department"].dropna().unique()
        dept_colors = {d: DEPT_COLORS[i % len(DEPT_COLORS)]
                       for i, d in enumerate(sorted(depts))}

        # ── Panel 1: Headcount ───────────────────────────────────────
        ax1 = fig.add_subplot(gs[0, 0])
        hc = self.df["Department"].value_counts().sort_values(ascending=False)
        ax1.bar(range(len(hc)), hc.values,
                color=[dept_colors.get(d, C["primary"]) for d in hc.index],
                edgecolor="white")
        ax1.set_xticks(range(len(hc)))
        ax1.set_xticklabels(hc.index, rotation=35, ha="right", fontsize=7)
        ax1.set_title("👥 Team Headcount")
        ax1.set_ylabel("Active Climbers")

        # ── Panel 2: Avg Performance ─────────────────────────────────
        ax2 = fig.add_subplot(gs[0, 1])
        if "PerformanceRating" in self.df.columns:
            dp = (self.df.groupby("Department")["PerformanceRating"]
                  .mean().sort_values(ascending=False))
            bars = ax2.bar(range(len(dp)), dp.values,
                           color=[dept_colors.get(d, C["primary"]) for d in dp.index],
                           edgecolor="white")
            ax2.set_xticks(range(len(dp)))
            ax2.set_xticklabels(dp.index, rotation=35, ha="right", fontsize=7)
            for bar in bars:
                h = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2, h + 0.01,
                         f"{h:.2f}", ha="center", va="bottom",
                         fontsize=7, fontweight="bold")
            ax2.set_ylim(0, 4.5)
        ax2.set_title("⛰️ Avg Altitude (Performance)")
        ax2.set_ylabel("Avg Rating")

        # ── Panel 3: Attrition Rate ──────────────────────────────────
        ax3 = fig.add_subplot(gs[0, 2])
        if "Attrition" in self.df.columns:
            attr = (self.df[self.df["Attrition"] == "Yes"]
                    .groupby("Department").size() /
                    self.df.groupby("Department").size() * 100).fillna(0)
            colors_attr = [C["danger"] if v >= 20 else
                           C["warning"] if v >= 10 else
                           C["success"] for v in attr.values]
            bars3 = ax3.bar(range(len(attr)), attr.values,
                            color=colors_attr, edgecolor="white")
            ax3.set_xticks(range(len(attr)))
            ax3.set_xticklabels(attr.index, rotation=35, ha="right", fontsize=7)
            ax3.axhline(y=attr.mean(), color=C["warning"], linestyle="--",
                        linewidth=1.5, alpha=0.7, label=f"Avg {attr.mean():.1f}%")
            ax3.legend(fontsize=7)
        ax3.set_title("🌋 Avalanche Risk % (Attrition)")
        ax3.set_ylabel("Attrition Rate %")

        # ── Panel 4: Avg Salary ──────────────────────────────────────
        ax4 = fig.add_subplot(gs[1, 0])
        if "MonthlyIncome" in self.df.columns:
            ds = (self.df.groupby("Department")["MonthlyIncome"]
                  .mean().sort_values(ascending=False))
            ax4.bar(range(len(ds)), ds.values / 1000,
                    color=[dept_colors.get(d, C["primary"]) for d in ds.index],
                    edgecolor="white")
            ax4.set_xticks(range(len(ds)))
            ax4.set_xticklabels(ds.index, rotation=35, ha="right", fontsize=7)
        ax4.set_title("💰 Expedition Resources (Avg Salary)")
        ax4.set_ylabel("Avg Monthly Income (K)")

        # ── Panel 5: Summit Readiness Radar ─────────────────────────
        ax5 = fig.add_subplot(gs[1, 1:], polar=True)
        if len(depts) >= 2:
            # Radar chart: top 5 departments on multiple metrics
            top5 = (self.df.groupby("Department")["PerformanceRating"]
                    .mean().nlargest(5).index.tolist())
            metrics = ["PerformanceRating", "JobSatisfaction"]
            available = [m for m in metrics if m in self.df.columns]

            if available:
                n = len(available)
                angles = [k / n * 2 * np.pi for k in range(n)]
                angles += angles[:1]

                ax5.set_facecolor(C["bg"])
                for i, dept in enumerate(top5[:5]):
                    ddf = self.df[self.df["Department"] == dept]
                    vals = [ddf[m].mean() / ddf[m].max()
                            if ddf[m].max() > 0 else 0
                            for m in available]
                    vals += vals[:1]
                    color = DEPT_COLORS[i % len(DEPT_COLORS)]
                    ax5.plot(angles, vals, linewidth=2, color=color,
                             label=dept, marker="o", markersize=4)
                    ax5.fill(angles, vals, alpha=0.05, color=color)

                ax5.set_xticks(angles[:-1])
                ax5.set_xticklabels(["Performance\n(Altitude)",
                                     "Satisfaction\n(Morale)"],
                                    fontsize=8, color=C["text"])
                ax5.set_ylim(0, 1)
                ax5.legend(loc="lower right", fontsize=7,
                           bbox_to_anchor=(1.3, -0.1))
        ax5.set_title("🎯 Summit Readiness Radar", pad=15, color=C["primary"],
                      fontsize=10, fontweight="bold")

        return _base_style(fig, [ax1, ax2, ax3, ax4])

    # ════════════════════════════════════════════════════════════════
    #  TAB 3 — SALARY / RESOURCE ALLOCATION
    # ════════════════════════════════════════════════════════════════

    def salary_analysis(self) -> plt.Figure:
        """4-panel salary analysis."""
        if self.df.empty or "MonthlyIncome" not in self.df.columns:
            return self._empty_fig("No salary data available.")

        fig = plt.figure(figsize=(12, 8), tight_layout=True)
        gs  = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)
        fig.patch.set_facecolor(C["bg"])

        salary = self.df["MonthlyIncome"].dropna()

        # ── Histogram ────────────────────────────────────────────────
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.hist(salary, bins=30, color=C["primary"], edgecolor="white",
                 linewidth=0.5, alpha=0.85)
        ax1.axvline(salary.mean(), color=C["warning"], linestyle="--",
                    linewidth=2, label=f"Mean: ${salary.mean():,.0f}")
        ax1.axvline(salary.median(), color=C["success"], linestyle="--",
                    linewidth=2, label=f"Median: ${salary.median():,.0f}")
        ax1.legend(fontsize=8)
        ax1.set_title("💰 Resource Distribution\n(Salary Histogram)")
        ax1.set_xlabel("Monthly Income ($)")
        ax1.set_ylabel("Count")

        # ── Box Plot by Department ───────────────────────────────────
        ax2 = fig.add_subplot(gs[0, 1])
        if "Department" in self.df.columns:
            dept_data = [self.df[self.df["Department"] == d]["MonthlyIncome"].dropna().values
                         for d in sorted(self.df["Department"].dropna().unique())]
            dept_names = sorted(self.df["Department"].dropna().unique())
            bp = ax2.boxplot(dept_data, patch_artist=True,
                             medianprops={"color": C["warning"], "linewidth": 2})
            for patch, color in zip(bp["boxes"], DEPT_COLORS):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
            ax2.set_xticks(range(1, len(dept_names) + 1))
            ax2.set_xticklabels(dept_names, rotation=35, ha="right", fontsize=7)
        ax2.set_title("📦 Resource Box Plot\n(Salary by Dept)")
        ax2.set_ylabel("Monthly Income ($)")

        # ── Salary vs Performance ────────────────────────────────────
        ax3 = fig.add_subplot(gs[1, 0])
        if "PerformanceRating" in self.df.columns:
            for pr, color in zip([1, 2, 3, 4],
                                 [C["danger"], C["warning"],
                                  C["secondary"], C["success"]]):
                subset = self.df[self.df["PerformanceRating"] == pr]["MonthlyIncome"].dropna()
                if not subset.empty:
                    ax3.scatter([pr] * len(subset), subset, color=color,
                                alpha=0.3, s=15, label=f"Level {pr}")
            perf_avg = self.df.groupby("PerformanceRating")["MonthlyIncome"].mean()
            ax3.plot(perf_avg.index, perf_avg.values, "k--o",
                     linewidth=2, markersize=8, label="Avg Salary")
            ax3.legend(fontsize=8)
        ax3.set_title("⛰️ Altitude vs Resources\n(Perf vs Salary)")
        ax3.set_xlabel("Performance Rating")
        ax3.set_ylabel("Monthly Income ($)")

        # ── Salary by Years ──────────────────────────────────────────
        ax4 = fig.add_subplot(gs[1, 1])
        if "YearsAtCompany" in self.df.columns:
            bins = [0, 2, 5, 10, 15, 20, 50]
            labels = ["<2", "2-5", "5-10", "10-15", "15-20", "20+"]
            df2 = self.df.copy()
            df2["YearsBin"] = pd.cut(df2["YearsAtCompany"], bins=bins, labels=labels)
            grouped = df2.groupby("YearsBin", observed=True)["MonthlyIncome"].mean()
            ax4.bar(grouped.index.astype(str), grouped.values / 1000,
                    color=DEPT_COLORS[:len(grouped)], edgecolor="white")
        ax4.set_title("📈 Resource Growth\n(Avg Salary vs Experience)")
        ax4.set_xlabel("Years At Company")
        ax4.set_ylabel("Avg Monthly Income (K)")

        return _base_style(fig, fig.get_axes())

    # ════════════════════════════════════════════════════════════════
    #  TAB 4 — AVALANCHE RISK (ATTRITION) ANALYSIS
    # ════════════════════════════════════════════════════════════════

    def attrition_analysis(self) -> plt.Figure:
        """4-panel attrition / avalanche risk analysis."""
        if self.df.empty or "Attrition" not in self.df.columns:
            return self._empty_fig("No attrition data available.")

        fig = plt.figure(figsize=(12, 8), tight_layout=True)
        gs  = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)
        fig.patch.set_facecolor(C["bg"])

        yes = self.df[self.df["Attrition"] == "Yes"]
        no  = self.df[self.df["Attrition"] == "No"]

        # ── Pie Chart ────────────────────────────────────────────────
        ax1 = fig.add_subplot(gs[0, 0])
        counts = self.df["Attrition"].value_counts()
        labels = [f"Safe Route (Staying)\n{counts.get('No',0)}",
                  f"Avalanche Risk (Leaving)\n{counts.get('Yes',0)}"]
        pie_colors = [C["success"], C["danger"]]
        sizes = [counts.get("No", 0), counts.get("Yes", 0)]
        wedges, texts, auto = ax1.pie(
            sizes, labels=labels, colors=pie_colors,
            autopct="%1.1f%%", startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 2},
            textprops={"fontsize": 7})
        for at in auto:
            at.set_fontsize(9)
            at.set_fontweight("bold")
            at.set_color("white")
        ax1.set_title("🌋 Avalanche Risk Overview\n(Attrition by Count)")

        # ── Attrition by Department ──────────────────────────────────
        ax2 = fig.add_subplot(gs[0, 1])
        if "Department" in self.df.columns:
            dept_attr = (yes.groupby("Department").size() /
                         self.df.groupby("Department").size() * 100).fillna(0).sort_values(ascending=True)
            risk_colors = [C["danger"] if v >= 20 else
                           C["warning"] if v >= 12 else
                           C["success"] for v in dept_attr.values]
            ax2.barh(dept_attr.index, dept_attr.values,
                     color=risk_colors, edgecolor="white")
            ax2.axvline(x=dept_attr.mean(), color=C["primary"],
                        linestyle="--", linewidth=1.5,
                        label=f"Avg: {dept_attr.mean():.1f}%")
            ax2.legend(fontsize=8)
            for i, v in enumerate(dept_attr.values):
                ax2.text(v + 0.3, i, f"{v:.1f}%", va="center",
                         fontsize=8, fontweight="bold", color=C["text"])
        ax2.set_title("🏔️ Risk by Expedition Team\n(Attrition Rate by Dept)")
        ax2.set_xlabel("Attrition Rate %")

        # ── Salary: Stayed vs Left ───────────────────────────────────
        ax3 = fig.add_subplot(gs[1, 0])
        if "MonthlyIncome" in self.df.columns:
            categories = ["Safe Route\n(Staying)", "Avalanche Risk\n(Leaving)"]
            avgs = [no["MonthlyIncome"].mean(), yes["MonthlyIncome"].mean()]
            ax3.bar(categories, avgs,
                    color=[C["success"], C["danger"]],
                    edgecolor="white", width=0.5)
            for i, v in enumerate(avgs):
                ax3.text(i, v + 50, f"${v:,.0f}", ha="center",
                         fontsize=9, fontweight="bold", color=C["primary"])
        ax3.set_title("💰 Resource Gap Analysis\n(Avg Salary: Stay vs Leave)")
        ax3.set_ylabel("Avg Monthly Income ($)")

        # ── Risk by Age Group ────────────────────────────────────────
        ax4 = fig.add_subplot(gs[1, 1])
        if "Age" in self.df.columns:
            bins = [18, 25, 35, 45, 55, 70]
            labels = ["18-25", "26-35", "36-45", "46-55", "56-70"]
            df2 = self.df.copy()
            df2["AgeBin"] = pd.cut(df2["Age"], bins=bins, labels=labels)
            age_attr = (df2[df2["Attrition"] == "Yes"].groupby("AgeBin", observed=True).size() /
                        df2.groupby("AgeBin", observed=True).size() * 100).fillna(0)
            risk_c = [C["danger"] if v >= 20 else
                      C["warning"] if v >= 12 else
                      C["success"] for v in age_attr.values]
            ax4.bar(age_attr.index.astype(str), age_attr.values,
                    color=risk_c, edgecolor="white")
            for i, v in enumerate(age_attr.values):
                ax4.text(i, v + 0.3, f"{v:.1f}%", ha="center",
                         fontsize=8, fontweight="bold", color=C["primary"])
        ax4.set_title("👤 Risk by Climber Age\n(Attrition Rate by Age Group)")
        ax4.set_xlabel("Age Group")
        ax4.set_ylabel("Attrition Rate %")

        return _base_style(fig, [ax2, ax3, ax4])

    # ════════════════════════════════════════════════════════════════
    #  STATS SUMMARY
    # ════════════════════════════════════════════════════════════════

    def get_performance_stats(self) -> dict:
        if self.df.empty or "PerformanceRating" not in self.df.columns:
            return {}
        pr = self.df["PerformanceRating"].dropna()
        yes = self.df[self.df["Attrition"] == "Yes"] if "Attrition" in self.df else pd.DataFrame()
        return {
            "avg_performance":   round(pr.mean(), 2),
            "max_performance":   int(pr.max()),
            "min_performance":   int(pr.min()),
            "top_climbers":      (self.df.nlargest(5, "PerformanceRating")
                                  [["Name", "Department", "PerformanceRating"]]
                                  .to_dict("records") if "Name" in self.df.columns else []),
            "low_climbers":      (self.df.nsmallest(5, "PerformanceRating")
                                  [["Name", "Department", "PerformanceRating"]]
                                  .to_dict("records") if "Name" in self.df.columns else []),
            "attrition_count":   len(yes),
            "attrition_rate":    round(len(yes) / len(self.df) * 100, 1) if len(self.df) > 0 else 0,
        }

    def get_department_ranking(self) -> pd.DataFrame:
        """Return department ranking DataFrame."""
        if self.df.empty or "Department" not in self.df.columns:
            return pd.DataFrame()

        ranking = self.df.groupby("Department").agg(
            Headcount=("EmployeeID", "count"),
            Avg_Performance=("PerformanceRating", "mean"),
            Avg_Salary=("MonthlyIncome", "mean"),
            Attrition_Count=("Attrition", lambda x: (x == "Yes").sum()),
        ).reset_index()

        ranking["Attrition_Rate_%"] = (
            ranking["Attrition_Count"] / ranking["Headcount"] * 100
        ).round(1)
        ranking["Avg_Performance"] = ranking["Avg_Performance"].round(2)
        ranking["Avg_Salary"]      = ranking["Avg_Salary"].round(0).astype(int)
        ranking["Summit_Readiness_%"] = (
            ranking["Avg_Performance"] / 4 * 100
        ).round(1)
        ranking = ranking.sort_values("Avg_Performance", ascending=False)
        ranking.insert(0, "Rank", range(1, len(ranking) + 1))
        return ranking
