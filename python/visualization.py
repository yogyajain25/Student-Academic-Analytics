"""
Data Visualization Module (Modules 5 & 6)
-----------------------------------------
Generates both interactive Plotly figures (for the Streamlit BI dashboard) and
publication-ready Matplotlib/Seaborn charts (for reports and downloads) using a
cohesive Navy + Blue/Orange/Green academic analytics theme.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns

from python.data_analysis import (
    compute_correlation_analysis,
    compute_grade_distribution,
    summarize_absences_impact,
    summarize_failures_impact,
    summarize_study_time_impact,
)

# Project BI color palette
NAVY = "#1B365D"
SLATE = "#4A5568"
GRID_COLOR = "#E2E8F0"
COLOR_STUDY_BLUE = "#2B6CB0"
COLOR_FAILURES_ORANGE = "#D97706"
COLOR_ABSENCES_GREEN = "#4C8C3A"
COLOR_PASS = "#2F855A"
COLOR_FAIL = "#C53030"

sns.set_theme(style="whitegrid", font_scale=1.0)


def _apply_plotly_theme(
    fig: go.Figure, title: str, height: int = 380, dark_mode: bool = False
) -> go.Figure:
    """Apply uniform academic BI styling to any Plotly figure for bright or dark mode."""
    bg = "#1E293B" if dark_mode else "#FFFFFF"
    title_color = "#93C5FD" if dark_mode else NAVY
    text_color = "#E2E8F0" if dark_mode else "#1A202C"
    grid = "#334155" if dark_mode else GRID_COLOR
    zero_col = "#475569" if dark_mode else "#CBD5E0"
    hover_bg = "#0F172A" if dark_mode else "#FFFFFF"
    hover_border = "#60A5FA" if dark_mode else NAVY

    fig.update_layout(
        template="plotly_dark" if dark_mode else "plotly_white",
        title=dict(text=f"<b>{title}</b>", font=dict(size=13, color=title_color), x=0.02),
        paper_bgcolor=bg,
        plot_bgcolor=bg,
        font=dict(family="Segoe UI, Arial, sans-serif", color=text_color, size=11),
        legend=dict(font=dict(color=text_color), title=dict(font=dict(color=text_color))),
        height=height,
        margin=dict(l=16, r=36, t=50, b=30),
        hoverlabel=dict(
            bgcolor=hover_bg,
            font_size=12,
            font_color=text_color,
            bordercolor=hover_border,
        ),
    )
    fig.update_xaxes(
        gridcolor=grid,
        zerolinecolor=zero_col,
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
    )
    fig.update_yaxes(
        gridcolor=grid,
        zerolinecolor=zero_col,
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
    )
    fig.update_annotations(font=dict(color=text_color))
    return fig


def _horizontal_bar_plotly(
    y_labels: list,
    x_values: list,
    counts: list,
    title: str,
    x_title: str,
    y_title: str,
    color: str,
    x_range: Optional[Tuple[float, float]] = None,
    height: int = 360,
    dark_mode: bool = False,
) -> go.Figure:
    """Build a standardized horizontal bar chart matching the reference orientation."""
    text_color = "#E2E8F0" if dark_mode else "#1A202C"
    fig = go.Figure(
        go.Bar(
            x=x_values,
            y=[str(v) for v in y_labels],
            orientation="h",
            marker=dict(color=color, line=dict(color=color, width=1)),
            text=[f"{v:.2f}" for v in x_values],
            textposition="outside",
            textfont=dict(color=text_color),
            cliponaxis=False,
            customdata=counts,
            hovertemplate=(
                f"<b>{y_title}: %{{y}}</b><br>"
                f"Average G3: %{{x:.2f}}<br>"
                "Students (n): %{customdata}<extra></extra>"
            ),
        )
    )
    fig.update_yaxes(
        title=y_title,
        type="category",
        categoryorder="array",
        categoryarray=[str(v) for v in y_labels],
        showgrid=False,
    )
    max_x = max(x_values) * 1.30 if x_values else 20
    fig.update_xaxes(
        title=x_title,
        range=list(x_range) if x_range else [0, max(15.0, max_x)],
    )
    _apply_plotly_theme(fig, title, height=height, dark_mode=dark_mode)
    return fig


# ---------------------------------------------------------------------------
# Module 5: Mandatory Three Analytical Visualizations (Plotly)
# ---------------------------------------------------------------------------


def plotly_study_time_impact(
    df: pd.DataFrame, use_reference_zoom: bool = False, dark_mode: bool = False
) -> go.Figure:
    """Chart 1: Impact of Study Time on Final Grade (Blue horizontal bars)."""
    grp = summarize_study_time_impact(df)
    if grp.empty:
        return _apply_plotly_theme(go.Figure(), "Impact of Study Time on Final Grade", dark_mode=dark_mode)
    x_range = (9.0, 12.6) if use_reference_zoom else (0, max(14.0, grp["Avg_Final_Grade"].max() * 1.25))
    return _horizontal_bar_plotly(
        y_labels=grp["Study_Time"].tolist(),
        x_values=grp["Avg_Final_Grade"].tolist(),
        counts=grp["Student_Count"].tolist(),
        title="Impact of Study Time on Final Grade",
        x_title="Average Final Grade (G3)",
        y_title="Study Time Level",
        color="#3B82F6" if dark_mode else COLOR_STUDY_BLUE,
        x_range=x_range,
        dark_mode=dark_mode,
    )


def plotly_past_failures_impact(
    df: pd.DataFrame, dark_mode: bool = False
) -> go.Figure:
    """Chart 2: Impact of Past Failures on Final Grade (Orange horizontal bars)."""
    grp = summarize_failures_impact(df)
    if grp.empty:
        return _apply_plotly_theme(go.Figure(), "Impact of Past Failures on Final Grade", dark_mode=dark_mode)
    return _horizontal_bar_plotly(
        y_labels=grp["Previous_Failures"].tolist(),
        x_values=grp["Avg_Final_Grade"].tolist(),
        counts=grp["Student_Count"].tolist(),
        title="Impact of Past Failures on Final Grade",
        x_title="Average Final Grade (G3)",
        y_title="Previous Failures",
        color="#F59E0B" if dark_mode else COLOR_FAILURES_ORANGE,
        x_range=(0, max(14.0, grp["Avg_Final_Grade"].max() * 1.25)),
        dark_mode=dark_mode,
    )


def plotly_absences_impact(
    df: pd.DataFrame, include_45_plus: bool = True, dark_mode: bool = False
) -> go.Figure:
    """Chart 3: Average Final Grade by Student Absences (Green horizontal bars)."""
    grp = summarize_absences_impact(df, include_45_plus=include_45_plus)
    if grp.empty:
        return _apply_plotly_theme(go.Figure(), "Average Final Grade by Student Absences", dark_mode=dark_mode)
    return _horizontal_bar_plotly(
        y_labels=grp["Absence_Bucket"].tolist(),
        x_values=grp["Avg_Final_Grade"].tolist(),
        counts=grp["Student_Count"].tolist(),
        title="Average Final Grade by Absences",
        x_title="Average Final Grade (G3)",
        y_title="Absence Interval",
        color="#22C55E" if dark_mode else COLOR_ABSENCES_GREEN,
        x_range=(0, max(16.0, grp["Avg_Final_Grade"].max() * 1.32)),
        height=400,
        dark_mode=dark_mode,
    )


# ---------------------------------------------------------------------------
# Module 6: Additional Dynamic Visualizations (Plotly)
# ---------------------------------------------------------------------------


def plotly_subject_or_term_performance(
    df: pd.DataFrame, dark_mode: bool = False
) -> go.Figure:
    """
    Subject-wise Performance Analysis when >= 2 subjects exist;
    otherwise displays term-wise grade progression (G1, G2, G3) for the active subject.
    """
    if "Subject" in df.columns and df["Subject"].nunique() >= 2:
        grp = (
            df.groupby("Subject")
            .agg(
                Avg_G1=("G1", "mean"),
                Avg_G2=("G2", "mean"),
                Avg_G3=("G3", "mean"),
                Students=("G3", "count"),
            )
            .reset_index()
        )
        melted = grp.melt(
            id_vars=["Subject", "Students"],
            value_vars=["Avg_G1", "Avg_G2", "Avg_G3"],
            var_name="Term",
            value_name="Average Grade",
        )
        melted["Term"] = melted["Term"].str.replace("Avg_", "", regex=False)
        fig = px.bar(
            melted,
            x="Subject",
            y="Average Grade",
            color="Term",
            barmode="group",
            text_auto=".2f",
            color_discrete_sequence=[COLOR_STUDY_BLUE, COLOR_FAILURES_ORANGE, COLOR_ABSENCES_GREEN],
        )
        return _apply_plotly_theme(fig, "Subject-wise Performance Analysis (G1, G2, G3)", dark_mode=dark_mode)

    subject_label = (
        str(df["Subject"].iloc[0])
        if "Subject" in df.columns and not df.empty
        else "Active Subject"
    )
    terms = [c for c in ["G1", "G2", "G3"] if c in df.columns]
    avgs = [round(float(df[t].mean()), 2) if not df.empty else 0.0 for t in terms]
    fig = go.Figure(
        go.Bar(
            x=["Period 1 (G1)", "Period 2 (G2)", "Final Grade (G3)"][: len(terms)],
            y=avgs,
            text=[f"{v:.2f}" for v in avgs],
            textposition="outside",
            marker_color=[COLOR_STUDY_BLUE, COLOR_FAILURES_ORANGE, COLOR_ABSENCES_GREEN][: len(terms)],
        )
    )
    fig.update_yaxes(title="Average Grade (0-20)", range=[0, max(16, (max(avgs) if avgs else 12) * 1.2)])
    return _apply_plotly_theme(fig, f"Term-wise Progression ({subject_label} — Single Subject Dataset)", dark_mode=dark_mode)


def plotly_grade_distribution(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Grade Distribution Histogram & Performance Bands."""
    if df.empty or "G3" not in df.columns:
        return _apply_plotly_theme(go.Figure(), "Final Grade (G3) Distribution", dark_mode=dark_mode)
    fig = px.histogram(
        df,
        x="G3",
        nbins=21,
        color="Pass_Status" if "Pass_Status" in df.columns else None,
        color_discrete_map={"Pass": COLOR_PASS, "Fail": COLOR_FAIL},
        opacity=0.88,
    )
    line_col = "#93C5FD" if dark_mode else NAVY
    fig.add_vline(x=10, line_dash="dash", line_color=line_col, annotation_text="Pass Threshold (10)")
    fig.update_xaxes(title="Final Grade (G3)", dtick=2)
    fig.update_yaxes(title="Number of Students")
    return _apply_plotly_theme(fig, "Final Grade (G3) Distribution", dark_mode=dark_mode)


def plotly_pass_vs_fail(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Pass vs Fail Proportion Donut Chart."""
    if df.empty or "Pass_Status" not in df.columns:
        return _apply_plotly_theme(go.Figure(), "Pass vs Fail Breakdown", dark_mode=dark_mode)
    counts = df["Pass_Status"].value_counts().reindex(["Pass", "Fail"]).fillna(0)
    fig = go.Figure(
        go.Pie(
            labels=counts.index.tolist(),
            values=counts.values.tolist(),
            hole=0.52,
            marker=dict(colors=[COLOR_PASS, COLOR_FAIL]),
            textinfo="label+percent+value",
        )
    )
    return _apply_plotly_theme(fig, "Pass vs Fail Breakdown (Pass >= 10)", dark_mode=dark_mode)


def plotly_attendance_vs_grade(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Scatter plot of Absences vs Final Grade (G3) with trendline."""
    if df.empty or not {"Absences", "G3"}.issubset(df.columns):
        return _apply_plotly_theme(go.Figure(), "Attendance (Absences) vs Final Grade", dark_mode=dark_mode)
    fig = px.scatter(
        df,
        x="Absences",
        y="G3",
        color="Pass_Status" if "Pass_Status" in df.columns else None,
        color_discrete_map={"Pass": COLOR_PASS, "Fail": COLOR_FAIL},
        hover_data=[c for c in ["Student_ID", "Study_Time", "Previous_Failures", "G1", "G2"] if c in df.columns],
        opacity=0.78,
    )
    # Add global OLS trendline manually using numpy so no statsmodels dependency is required
    valid = df[["Absences", "G3"]].dropna()
    if len(valid) >= 2 and valid["Absences"].nunique() > 1:
        slope, intercept = np.polyfit(valid["Absences"], valid["G3"], 1)
        x_line = np.linspace(valid["Absences"].min(), valid["Absences"].max(), 50)
        fig.add_trace(
            go.Scatter(
                x=x_line,
                y=slope * x_line + intercept,
                mode="lines",
                name=f"Linear Trend (slope={slope:.3f})",
                line=dict(color="#93C5FD" if dark_mode else NAVY, width=2, dash="dash"),
            )
        )
    fig.update_xaxes(title="Number of Absences")
    fig.update_yaxes(title="Final Grade (G3)")
    return _apply_plotly_theme(fig, "Absences vs Final Grade (G3)", dark_mode=dark_mode)


def plotly_study_time_distribution(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Bar chart of student counts across Study_Time tiers."""
    grp = summarize_study_time_impact(df)
    if grp.empty:
        return _apply_plotly_theme(go.Figure(), "Study Time Distribution", dark_mode=dark_mode)
    fig = go.Figure(
        go.Bar(
            x=grp["Category_Label"],
            y=grp["Student_Count"],
            text=grp["Student_Count"],
            textposition="outside",
            marker_color="#3B82F6" if dark_mode else COLOR_STUDY_BLUE,
            customdata=grp["Avg_Final_Grade"],
            hovertemplate="<b>%{x}</b><br>Students: %{y}<br>Avg G3: %{customdata:.2f}<extra></extra>",
        )
    )
    fig.update_xaxes(title="Weekly Study Time")
    fig.update_yaxes(title="Student Count", range=[0, grp["Student_Count"].max() * 1.2])
    return _apply_plotly_theme(fig, "Student Distribution by Weekly Study Time", dark_mode=dark_mode)


def plotly_correlation_heatmap(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Annotated Pearson correlation heatmap across numeric academic attributes."""
    corr_mat = compute_correlation_analysis(df)["matrix"]
    if corr_mat.empty:
        return _apply_plotly_theme(go.Figure(), "Correlation Heatmap", dark_mode=dark_mode)
    # Focus on top core columns for readability if many exist
    priority = [
        c
        for c in [
            "G3",
            "G2",
            "G1",
            "Previous_Failures",
            "Study_Time",
            "Absences",
            "Age",
            "Mother_Edu",
            "Father_Edu",
            "Going_Out",
            "Weekend_Alcohol",
        ]
        if c in corr_mat.columns
    ]
    sub = corr_mat.loc[priority, priority] if priority else corr_mat
    fig = px.imshow(
        sub,
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    return _apply_plotly_theme(fig, "Correlation Heatmap (Academic & Behavioral Features)", height=460, dark_mode=dark_mode)


def plotly_performance_distribution(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Box plot of Final Grade (G3) spread by Past Failures and Grade Band summary."""
    if df.empty or not {"Previous_Failures", "G3"}.issubset(df.columns):
        return _apply_plotly_theme(go.Figure(), "Student Performance Distribution", dark_mode=dark_mode)
    plot_df = df.copy()
    plot_df["Failures_Group"] = plot_df["Previous_Failures"].astype(str) + " Failure(s)"
    fig = px.box(
        plot_df.sort_values("Previous_Failures"),
        x="Failures_Group",
        y="G3",
        color="Failures_Group",
        points="all",
        color_discrete_sequence=[COLOR_STUDY_BLUE, COLOR_ABSENCES_GREEN, COLOR_FAILURES_ORANGE, COLOR_FAIL],
    )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="Previous Failures")
    fig.update_yaxes(title="Final Grade (G3)")
    return _apply_plotly_theme(fig, "Student Performance Distribution by Previous Failures", dark_mode=dark_mode)


def plotly_grade_band_summary(df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Horizontal bar breakdown of students across Grade Bands."""
    dist = compute_grade_distribution(df)
    if dist.empty:
        return _apply_plotly_theme(go.Figure(), "Grade Band Distribution", dark_mode=dark_mode)
    fig = px.bar(
        dist,
        x="Student_Count",
        y="Grade_Band",
        orientation="h",
        text=dist.apply(lambda r: f"{int(r['Student_Count'])} ({r['Percentage']:.1f}%)", axis=1),
        color="Grade_Band",
        color_discrete_map={
            "Excellent (16-20)": COLOR_PASS,
            "Good (12-15)": COLOR_STUDY_BLUE,
            "Pass (10-11)": COLOR_ABSENCES_GREEN,
            "Needs Improvement (1-9)": COLOR_FAILURES_ORANGE,
            "Zero Grade (0)": COLOR_FAIL,
        },
    )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="Number of Students", range=[0, dist["Student_Count"].max() * 1.28])
    fig.update_yaxes(title="")
    return _apply_plotly_theme(fig, "Grade Band Breakdown", height=340, dark_mode=dark_mode)


# ---------------------------------------------------------------------------
# High-DPI Matplotlib / Seaborn Static Charts (Exports & Report Screenshots)
# ---------------------------------------------------------------------------


def save_mandatory_charts_png(
    df: pd.DataFrame, output_dir: Path, include_45_plus: bool = True
) -> Dict[str, Path]:
    """Generate clean Matplotlib horizontal bar charts matching the project color palette."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: Dict[str, Path] = {}

    study_grp = summarize_study_time_impact(df)
    fail_grp = summarize_failures_impact(df)
    abs_grp = summarize_absences_impact(df, include_45_plus=include_45_plus)

    # Combined 3-panel summary figure (distinct from original photograph)
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")

    if not study_grp.empty:
        ax = axes[0]
        bars = ax.barh(
            study_grp["Study_Time"].astype(str),
            study_grp["Avg_Final_Grade"],
            color=COLOR_STUDY_BLUE,
            height=0.52,
        )
        ax.set_title("Impact of Study Time on Final Grade", fontweight="bold", color=NAVY, pad=10)
        ax.set_xlabel("Average Final Grade (G3)")
        ax.set_ylabel("Study Time Level")
        ax.set_xlim(0, max(13.5, study_grp["Avg_Final_Grade"].max() * 1.18))
        ax.grid(axis="x", linestyle="--", alpha=0.45)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, fmt="%.2f", padding=4, fontsize=9)

    if not fail_grp.empty:
        ax = axes[1]
        bars = ax.barh(
            fail_grp["Previous_Failures"].astype(str),
            fail_grp["Avg_Final_Grade"],
            color=COLOR_FAILURES_ORANGE,
            height=0.52,
        )
        ax.set_title("Impact of Past Failures on Final Grade", fontweight="bold", color=NAVY, pad=10)
        ax.set_xlabel("Average Final Grade (G3)")
        ax.set_ylabel("Previous Failures")
        ax.set_xlim(0, max(13.5, fail_grp["Avg_Final_Grade"].max() * 1.18))
        ax.grid(axis="x", linestyle="--", alpha=0.45)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, fmt="%.2f", padding=4, fontsize=9)

    if not abs_grp.empty:
        ax = axes[2]
        bars = ax.barh(
            abs_grp["Absence_Bucket"].astype(str),
            abs_grp["Avg_Final_Grade"],
            color=COLOR_ABSENCES_GREEN,
            height=0.58,
        )
        ax.set_title("Average Final Grade by Student Absences", fontweight="bold", color=NAVY, pad=10)
        ax.set_xlabel("Average Final Grade (G3)")
        ax.set_ylabel("Absence Interval")
        ax.set_xlim(0, max(14.0, abs_grp["Avg_Final_Grade"].max() * 1.18))
        ax.grid(axis="x", linestyle="--", alpha=0.45)
        ax.grid(axis="y", visible=False)
        ax.bar_label(bars, fmt="%.2f", padding=4, fontsize=8)

    fig.suptitle(
        "Reproduced Analytical Charts — Student Academic Performance (UCI Mathematics Dataset)",
        fontsize=13,
        fontweight="bold",
        color=NAVY,
        y=1.01,
    )
    fig.tight_layout()
    combined_path = output_dir / "reproduced_three_charts.png"
    fig.savefig(combined_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    paths["combined_three_charts"] = combined_path

    # Correlation Heatmap PNG
    corr_mat = compute_correlation_analysis(df)["matrix"]
    if not corr_mat.empty:
        cols = [
            c
            for c in ["G3", "G2", "G1", "Previous_Failures", "Study_Time", "Absences", "Age", "Mother_Edu", "Father_Edu"]
            if c in corr_mat.columns
        ]
        sub = corr_mat.loc[cols, cols] if cols else corr_mat
        fig_hm, ax_hm = plt.subplots(figsize=(8.5, 6.5), dpi=160)
        sns.heatmap(sub, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, linewidths=0.5, ax=ax_hm)
        ax_hm.set_title("Correlation Heatmap — Academic & Behavioral Variables", fontweight="bold", color=NAVY, pad=12)
        fig_hm.tight_layout()
        hm_path = output_dir / "correlation_heatmap.png"
        fig_hm.savefig(hm_path, dpi=160, bbox_inches="tight")
        plt.close(fig_hm)
        paths["correlation_heatmap"] = hm_path

    # Grade Distribution & Pass/Fail PNG
    if not df.empty and "G3" in df.columns:
        fig_gd, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.6), dpi=160)
        sns.histplot(data=df, x="G3", hue="Pass_Status" if "Pass_Status" in df.columns else None,
                     palette={"Pass": COLOR_PASS, "Fail": COLOR_FAIL}, bins=21, ax=ax1, alpha=0.85)
        ax1.axvline(10, color=NAVY, linestyle="--", linewidth=1.5, label="Pass (10)")
        ax1.set_title("Final Grade (G3) Distribution", fontweight="bold", color=NAVY)
        ax1.set_xlabel("Final Grade (G3)")

        if "Pass_Status" in df.columns:
            counts = df["Pass_Status"].value_counts().reindex(["Pass", "Fail"]).fillna(0)
            ax2.pie(
                counts.values,
                labels=[f"{k} ({int(v)})" for k, v in counts.items()],
                autopct="%1.1f%%",
                pctdistance=0.77,
                colors=[COLOR_PASS, COLOR_FAIL],
                startangle=90,
                wedgeprops={"width": 0.45},
            )
            ax2.set_title("Pass vs Fail Share", fontweight="bold", color=NAVY)

        fig_gd.tight_layout()
        gd_path = output_dir / "grade_distribution_and_pass_fail.png"
        fig_gd.savefig(gd_path, dpi=160, bbox_inches="tight")
        plt.close(fig_gd)
        paths["grade_distribution"] = gd_path

    return paths
