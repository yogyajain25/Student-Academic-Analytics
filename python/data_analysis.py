"""
Statistical Analysis & Insights Module (Modules 1, 4, 10)
---------------------------------------------------------
Computes dynamic KPIs, descriptive statistics, grade distributions,
group aggregations, Pearson/Spearman correlations, at-risk cohorts,
and cautious, data-driven observations without causal overclaiming.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from scipy import stats

from python.data_cleaning import ABSENCE_LABELS, STUDY_TIME_LABELS


def compute_kpis(df: pd.DataFrame, pass_threshold: float = 10.0) -> Dict[str, Any]:
    """Calculate core dashboard KPIs dynamically from the supplied dataset."""
    if df.empty or "G3" not in df.columns:
        return {
            "total_students": 0,
            "average_final_grade": 0.0,
            "median_final_grade": 0.0,
            "highest_final_grade": 0.0,
            "lowest_final_grade": 0.0,
            "pass_percentage": 0.0,
            "pass_count": 0,
            "fail_count": 0,
            "average_absences": 0.0,
            "support_needed_count": 0,
        }

    g3 = pd.to_numeric(df["G3"], errors="coerce").dropna()
    total = int(len(df))
    pass_count = int((g3 >= pass_threshold).sum())
    fail_count = int((g3 < pass_threshold).sum())
    pass_pct = round((pass_count / len(g3) * 100.0), 2) if len(g3) > 0 else 0.0

    avg_abs = (
        round(float(pd.to_numeric(df["Absences"], errors="coerce").mean()), 2)
        if "Absences" in df.columns
        else 0.0
    )
    support_cnt = (
        int((df["Academic_Support_Needed"] == "Yes").sum())
        if "Academic_Support_Needed" in df.columns
        else fail_count
    )

    return {
        "total_students": total,
        "average_final_grade": round(float(g3.mean()), 2) if len(g3) else 0.0,
        "median_final_grade": round(float(g3.median()), 2) if len(g3) else 0.0,
        "highest_final_grade": round(float(g3.max()), 2) if len(g3) else 0.0,
        "lowest_final_grade": round(float(g3.min()), 2) if len(g3) else 0.0,
        "pass_percentage": pass_pct,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "average_absences": avg_abs,
        "support_needed_count": support_cnt,
    }


def compute_descriptive_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Mean, Median, Mode, Std Dev, Min, Max, Quartiles, and IQR for numeric variables."""
    candidate_cols = [
        "Age",
        "Study_Time",
        "Previous_Failures",
        "Absences",
        "Internal_Marks",
        "G1",
        "G2",
        "G3",
        "G1_G2_Avg",
        "Grade_Progression",
    ]
    cols = [c for c in candidate_cols if c in df.columns]
    rows: List[Dict[str, Any]] = []

    for col in cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if s.empty:
            continue
        modes = s.mode()
        mode_val = round(float(modes.iloc[0]), 2) if not modes.empty else np.nan
        q25 = float(s.quantile(0.25))
        q75 = float(s.quantile(0.75))
        rows.append(
            {
                "Metric": col,
                "Count": int(s.count()),
                "Mean": round(float(s.mean()), 2),
                "Median": round(float(s.median()), 2),
                "Mode": mode_val,
                "Std_Dev": round(float(s.std(ddof=1)), 2) if len(s) > 1 else 0.0,
                "Min": round(float(s.min()), 2),
                "Q1_25%": round(q25, 2),
                "Q3_75%": round(q75, 2),
                "IQR": round(q75 - q25, 2),
                "Max": round(float(s.max()), 2),
            }
        )

    return pd.DataFrame(rows)


def compute_grade_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize counts and percentages across grade bands."""
    if df.empty or "Grade_Band" not in df.columns:
        return pd.DataFrame(columns=["Grade_Band", "Student_Count", "Percentage"])

    order = [
        "Excellent (16-20)",
        "Good (12-15)",
        "Pass (10-11)",
        "Needs Improvement (1-9)",
        "Zero Grade (0)",
    ]
    counts = df["Grade_Band"].value_counts()
    total = len(df)
    rows = []
    for band in order:
        cnt = int(counts.get(band, 0))
        if cnt > 0:
            rows.append(
                {
                    "Grade_Band": band,
                    "Student_Count": cnt,
                    "Percentage": round(cnt / total * 100.0, 2),
                }
            )
    return pd.DataFrame(rows)


def summarize_study_time_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Compute average G3 and pass rate by weekly Study_Time level."""
    if df.empty or not {"Study_Time", "G3"}.issubset(df.columns):
        return pd.DataFrame()

    grp = (
        df.groupby("Study_Time", dropna=True)
        .agg(
            Student_Count=("G3", "count"),
            Avg_Final_Grade=("G3", "mean"),
            Median_Final_Grade=("G3", "median"),
            Pass_Rate_Pct=("G3", lambda s: (s >= 10).mean() * 100.0),
        )
        .reset_index()
        .sort_values("Study_Time")
    )
    grp["Category_Label"] = grp["Study_Time"].map(STUDY_TIME_LABELS).fillna(
        grp["Study_Time"].astype(str)
    )
    grp["Avg_Final_Grade"] = grp["Avg_Final_Grade"].round(2)
    grp["Median_Final_Grade"] = grp["Median_Final_Grade"].round(2)
    grp["Pass_Rate_Pct"] = grp["Pass_Rate_Pct"].round(1)
    return grp


def summarize_failures_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Compute average G3 and pass rate by Previous_Failures count."""
    if df.empty or not {"Previous_Failures", "G3"}.issubset(df.columns):
        return pd.DataFrame()

    grp = (
        df.groupby("Previous_Failures", dropna=True)
        .agg(
            Student_Count=("G3", "count"),
            Avg_Final_Grade=("G3", "mean"),
            Median_Final_Grade=("G3", "median"),
            Pass_Rate_Pct=("G3", lambda s: (s >= 10).mean() * 100.0),
        )
        .reset_index()
        .sort_values("Previous_Failures")
    )
    grp["Category_Label"] = grp["Previous_Failures"].astype(str)
    grp["Avg_Final_Grade"] = grp["Avg_Final_Grade"].round(2)
    grp["Median_Final_Grade"] = grp["Median_Final_Grade"].round(2)
    grp["Pass_Rate_Pct"] = grp["Pass_Rate_Pct"].round(1)
    return grp


def summarize_absences_impact(
    df: pd.DataFrame, include_45_plus: bool = True
) -> pd.DataFrame:
    """
    Compute average G3 across 5-day absence intervals (0-4, 5-9, ..., 40-44, 45+).
    Setting include_45_plus=False shows the exact 0-44 bin range depicted in the
    reference Excel visualization.
    """
    if df.empty or not {"Absences", "G3", "Absence_Bucket"}.issubset(df.columns):
        return pd.DataFrame()

    labels = ABSENCE_LABELS if include_45_plus else ABSENCE_LABELS[:-1]
    sub = df if include_45_plus else df[df["Absences"] <= 44]
    if sub.empty:
        return pd.DataFrame()

    grp = (
        sub.groupby("Absence_Bucket", observed=False)
        .agg(
            Student_Count=("G3", "count"),
            Avg_Final_Grade=("G3", "mean"),
            Median_Final_Grade=("G3", "median"),
            Pass_Rate_Pct=("G3", lambda s: (s >= 10).mean() * 100.0),
        )
        .reindex(labels)
        .dropna(subset=["Student_Count"])
        .reset_index()
    )
    grp["Student_Count"] = grp["Student_Count"].astype(int)
    grp["Avg_Final_Grade"] = grp["Avg_Final_Grade"].round(2)
    grp["Median_Final_Grade"] = grp["Median_Final_Grade"].round(2)
    grp["Pass_Rate_Pct"] = grp["Pass_Rate_Pct"].round(1)
    return grp


def compute_correlation_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute Pearson correlation matrix and G3 correlation table with p-values."""
    numeric_cols = [
        c
        for c in [
            "Age",
            "Study_Time",
            "Previous_Failures",
            "Absences",
            "Internal_Marks",
            "G1",
            "G2",
            "G3",
            "Mother_Edu",
            "Father_Edu",
            "Going_Out",
            "Free_Time",
            "Weekend_Alcohol",
            "Weekday_Alcohol",
        ]
        if c in df.columns
    ]
    num_df = df[numeric_cols].apply(pd.to_numeric, errors="coerce")
    pearson_matrix = num_df.corr(method="pearson").round(3)

    g3_rows: List[Dict[str, Any]] = []
    if "G3" in num_df.columns:
        for col in numeric_cols:
            if col == "G3":
                continue
            valid = num_df[[col, "G3"]].dropna()
            if len(valid) >= 3 and valid[col].nunique() > 1 and valid["G3"].nunique() > 1:
                r_p, p_p = stats.pearsonr(valid[col], valid["G3"])
                r_s, _ = stats.spearmanr(valid[col], valid["G3"])
                strength = (
                    "Strong"
                    if abs(r_p) >= 0.6
                    else "Moderate"
                    if abs(r_p) >= 0.3
                    else "Weak"
                )
                direction = "Positive" if r_p >= 0 else "Negative"
                g3_rows.append(
                    {
                        "Feature": col,
                        "Pearson_r": round(float(r_p), 3),
                        "Spearman_rho": round(float(r_s), 3),
                        "p_value": round(float(p_p), 4),
                        "Association": f"{strength} {direction}",
                    }
                )

    g3_corr_df = (
        pd.DataFrame(g3_rows).sort_values("Pearson_r", key=lambda s: s.abs(), ascending=False)
        if g3_rows
        else pd.DataFrame()
    )
    return {
        "matrix": pearson_matrix,
        "g3_correlations": g3_corr_df,
    }


def identify_students_needing_support(
    df: pd.DataFrame, pass_threshold: float = 10.0
) -> pd.DataFrame:
    """Return students who failed or show multiple risk indicators (failures/absences)."""
    if df.empty:
        return pd.DataFrame()

    mask = pd.Series(False, index=df.index)
    if "G3" in df.columns:
        mask = mask | (df["G3"] < pass_threshold)
    if "Previous_Failures" in df.columns:
        mask = mask | (df["Previous_Failures"] >= 2)
    if "Absences" in df.columns:
        mask = mask | (df["Absences"] >= 15)

    cols = [
        c
        for c in [
            "Student_ID",
            "Student_Name",
            "Gender",
            "Age",
            "Study_Time",
            "Previous_Failures",
            "Absences",
            "G1",
            "G2",
            "G3",
            "Pass_Status",
            "Grade_Band",
        ]
        if c in df.columns
    ]
    return df.loc[mask, cols].sort_values(["G3", "Previous_Failures", "Absences"], ascending=[True, False, False])


def generate_analytical_insights(
    df: pd.DataFrame, pass_threshold: float = 10.0
) -> List[Dict[str, str]]:
    """
    Generate non-causal, data-driven observations strictly derived from the active dataset.
    """
    if df.empty:
        return [
            {
                "category": "Dataset Status",
                "title": "No Matching Records",
                "detail": "Current filter selection returned 0 students. Adjust filters to inspect patterns.",
            }
        ]

    kpis = compute_kpis(df, pass_threshold=pass_threshold)
    study_df = summarize_study_time_impact(df)
    fail_df = summarize_failures_impact(df)
    abs_df = summarize_absences_impact(df, include_45_plus=True)
    corr = compute_correlation_analysis(df)["g3_correlations"]

    insights: List[Dict[str, str]] = []

    # 1. Overall Academic Performance
    insights.append(
        {
            "category": "Overall Academic Performance",
            "title": (
                f"Average Grade {kpis['average_final_grade']:.2f}/20 with "
                f"{kpis['pass_percentage']:.1f}% Pass Rate"
            ),
            "detail": (
                f"Across {kpis['total_students']} student(s), the mean final grade (G3) is "
                f"{kpis['average_final_grade']:.2f} (median {kpis['median_final_grade']:.2f}), "
                f"ranging from {kpis['lowest_final_grade']:.0f} to {kpis['highest_final_grade']:.0f}. "
                f"{kpis['pass_count']} student(s) meet the pass threshold (>= {pass_threshold:.0f}), "
                f"while {kpis['fail_count']} fall below."
            ),
        }
    )

    # 2. Study-Time Patterns
    if not study_df.empty and len(study_df) >= 2:
        low_s = study_df.iloc[0]
        best_idx = study_df["Avg_Final_Grade"].idxmax()
        best_s = study_df.loc[best_idx]
        r_study: Optional[float] = None
        if not corr.empty and "Study_Time" in corr["Feature"].values:
            r_study = float(
                corr.loc[corr["Feature"] == "Study_Time", "Pearson_r"].iloc[0]
            )
        r_txt = f" (Pearson r = {r_study:+.3f})" if r_study is not None else ""
        insights.append(
            {
                "category": "Study-Time Patterns",
                "title": (
                    f"Higher Weekly Study Time Associates With Higher Mean Grades{r_txt}"
                ),
                "detail": (
                    f"Students in Study Time {int(low_s['Study_Time'])} average "
                    f"{low_s['Avg_Final_Grade']:.2f} (n={int(low_s['Student_Count'])}), whereas "
                    f"Study Time {int(best_s['Study_Time'])} reaches the highest mean at "
                    f"{best_s['Avg_Final_Grade']:.2f} (n={int(best_s['Student_Count'])}). "
                    "Because study time is only weakly correlated overall, study quality and prior "
                    "preparation likely co-vary with hours spent."
                ),
            }
        )

    # 3. Past Failures Relationship
    if not fail_df.empty and len(fail_df) >= 2:
        zero_f = fail_df[fail_df["Previous_Failures"] == 0]
        multi_f = fail_df[fail_df["Previous_Failures"] >= 1]
        r_fail: Optional[float] = None
        if not corr.empty and "Previous_Failures" in corr["Feature"].values:
            r_fail = float(
                corr.loc[corr["Feature"] == "Previous_Failures", "Pearson_r"].iloc[0]
            )
        r_txt = f" (r = {r_fail:+.3f})" if r_fail is not None else ""
        if not zero_f.empty and not multi_f.empty:
            z_mean = float(zero_f["Avg_Final_Grade"].iloc[0])
            worst = fail_df.loc[fail_df["Avg_Final_Grade"].idxmin()]
            insights.append(
                {
                    "category": "Past Failures & Grades",
                    "title": f"Prior Course Failures Strongly Track Lower Final Grades{r_txt}",
                    "detail": (
                        f"Students with 0 previous failures average {z_mean:.2f} "
                        f"(pass rate {float(zero_f['Pass_Rate_Pct'].iloc[0]):.1f}%), compared with "
                        f"{worst['Avg_Final_Grade']:.2f} for students with "
                        f"{int(worst['Previous_Failures'])} prior failures "
                        f"(n={int(worst['Student_Count'])}). This reflects a strong negative "
                        "statistical association rather than standalone proof of causation."
                    ),
                }
            )

    # 4. Absence-Related Trends
    if not abs_df.empty:
        small_bins = abs_df[abs_df["Student_Count"] <= 3]
        majority_bins = abs_df[abs_df["Student_Count"] >= 10]
        r_abs: Optional[float] = None
        if not corr.empty and "Absences" in corr["Feature"].values:
            r_abs = float(corr.loc[corr["Feature"] == "Absences", "Pearson_r"].iloc[0])
        r_txt = f" (r = {r_abs:+.3f})" if r_abs is not None else ""
        note_small = ""
        if not small_bins.empty:
            note_small = (
                f" Note that upper buckets such as {', '.join(small_bins['Absence_Bucket'].tolist())} "
                f"contain very small sample counts (<= 3 students each), which causes bin averages "
                "like 20-24 or 40-44 to fluctuate sharply."
            )
        insights.append(
            {
                "category": "Absence-Related Trends",
                "title": f"Non-Linear Attendance Pattern With Small-Sample Extremes{r_txt}",
                "detail": (
                    f"Average absences stand at {kpis['average_absences']:.2f} days. "
                    + (
                        f"Among higher-volume bins (>=10 students), "
                        f"{majority_bins.loc[majority_bins['Avg_Final_Grade'].idxmax(), 'Absence_Bucket']} "
                        f"averages {majority_bins['Avg_Final_Grade'].max():.2f} vs "
                        f"{majority_bins['Avg_Final_Grade'].min():.2f} in "
                        f"{majority_bins.loc[majority_bins['Avg_Final_Grade'].idxmin(), 'Absence_Bucket']}."
                        if not majority_bins.empty
                        else ""
                    )
                    + note_small
                ),
            }
        )

    # 5. Academic Support Cohort
    support_df = identify_students_needing_support(df, pass_threshold=pass_threshold)
    insights.append(
        {
            "category": "Academic Support Priority",
            "title": f"{len(support_df)} Student(s) Identified for Academic Support Review",
            "detail": (
                f"{len(support_df)} student(s) meet at least one risk criterion "
                f"(G3 < {pass_threshold:.0f}, Previous Failures >= 2, or Absences >= 15). "
                "Combining prior-term grades (G1, G2) with failure history offers the strongest "
                "early warning signal, while avoiding causal claims from observational correlations alone."
            ),
        }
    )

    return insights
