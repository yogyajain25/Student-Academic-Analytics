"""
End-to-End Artifact Generation Script
-------------------------------------
Downloads the documented UCI Student Performance dataset, executes cleaning,
statistical analysis, SQLite database population, static chart export,
Excel report generation, and analytical summary report generation.
"""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from python.data_analysis import (
    compute_correlation_analysis,
    compute_descriptive_statistics,
    compute_grade_distribution,
    compute_kpis,
    generate_analytical_insights,
    summarize_absences_impact,
    summarize_failures_impact,
    summarize_study_time_impact,
)
from python.data_cleaning import (
    clean_student_dataframe,
    export_cleaned_and_tableau_datasets,
)
from python.database_manager import sync_sqlite_database
from python.dataset_loader import (
    DATASET_SOURCE_METADATA,
    download_uci_datasets,
    load_local_csv,
)
from python.excel_report import generate_excel_workbook
from python.visualization import save_mandatory_charts_png


def generate_markdown_summary(cleaned_df, report, output_path: Path) -> None:
    """Write reports/analytical_summary.md dynamically from actual computed results."""
    kpis = compute_kpis(cleaned_df)
    desc_df = compute_descriptive_statistics(cleaned_df)
    grade_dist = compute_grade_distribution(cleaned_df)
    study_df = summarize_study_time_impact(cleaned_df)
    fail_df = summarize_failures_impact(cleaned_df)
    abs_df = summarize_absences_impact(cleaned_df, include_45_plus=True)
    corr_df = compute_correlation_analysis(cleaned_df)["g3_correlations"]
    insights = generate_analytical_insights(cleaned_df)

    def _df_to_md(df_in):
        if df_in.empty:
            return "_No data available._"
        headers = [str(c) for c in df_in.columns]
        lines = [
            "| " + " | ".join(headers) + " |",
            "| " + " | ".join(["---"] * len(headers)) + " |",
        ]
        for row in df_in.itertuples(index=False, name=None):
            lines.append("| " + " | ".join(str(v) for v in row) + " |")
        return "\n".join(lines)

    insight_md = "\n".join(
        f"### {i+1}. {item['category']}: {item['title']}\n{item['detail']}\n"
        for i, item in enumerate(insights)
    )

    content = f"""# Student Academic Performance Analysis & Visualization System
## Analytical Summary & Industrial Training Technical Report

---

## 1. Executive Summary & Dataset Provenance

- **Dataset Source:** {DATASET_SOURCE_METADATA['name']} ({DATASET_SOURCE_METADATA['authors']})
- **Source File:** `{DATASET_SOURCE_METADATA['file']}` (publicly documented academic sample dataset; anonymized — `Student_Name` and separate `Internal_Marks` are not fabricated)
- **Grading Scale:** {DATASET_SOURCE_METADATA['grade_scale']}
- **Records Analyzed:** {kpis['total_students']} students

### Dynamic Key Performance Indicators (KPIs)
| Metric | Value |
| --- | --- |
| Total Students | {kpis['total_students']} |
| Average Final Grade (G3) | {kpis['average_final_grade']:.2f} / 20 |
| Median Final Grade (G3) | {kpis['median_final_grade']:.2f} / 20 |
| Highest Final Grade (G3) | {kpis['highest_final_grade']:.0f} / 20 |
| Lowest Final Grade (G3) | {kpis['lowest_final_grade']:.0f} / 20 |
| Pass Percentage (>= 10) | {kpis['pass_percentage']:.2f}% ({kpis['pass_count']} Pass / {kpis['fail_count']} Fail) |
| Average Student Absences | {kpis['average_absences']:.2f} days |
| Students Flagged for Academic Support | {kpis['support_needed_count']} |

---

## 2. Data Cleaning & Preprocessing Audit (Python / Pandas / NumPy)

- **Raw Shape:** {report.raw_rows} rows x {report.raw_cols} columns
- **Cleaned & Enriched Shape:** {report.cleaned_rows} rows x {report.cleaned_cols} columns
- **Missing Values Found:** {report.total_missing_cells}
- **Exact Duplicate Rows Found:** {report.exact_duplicate_rows}
- **IQR Absence Outliers Flagged:** {report.outliers_detected.get('Absences', 0)} (preserved with `Absence_Outlier_Flag`)
- **Valid Zero Final Grades (G3 = 0):** {report.zero_final_grades}

**Cleaning Actions Executed:**
""" + "\n".join(f"- {a}" for a in report.actions_taken) + f"""

---

## 3. Statistical Data Analysis

### 3.1 Descriptive Statistics
{_df_to_md(desc_df)}

### 3.2 Grade Band Distribution
{_df_to_md(grade_dist)}

### 3.3 Correlation With Final Grade (G3)
{_df_to_md(corr_df)}

> **Methodological Note:** Correlation measures statistical co-variation and does **not** prove causal relationships.

---

## 4. Data Visualization Chapter

### 4.1 Original Student Performance Visualizations (Mandatory Artifact)

![Original Student Performance Visualizations](../assets/original_three_graphs.jpg)

*Caption: Original student-prepared Excel dashboard photograph created during data analytics training, preserved unmodified at `assets/original_three_graphs.jpg`. It displays (1) Impact of Study Time on Final Grade (Blue), (2) Impact of Past Failures on Final Grade (Orange), and (3) Average Final Grade by Student Absences (Green).*

### 4.2 Reproduced Analytical Charts (Generated Dynamically via Python)

![Reproduced Three Analytical Charts](../screenshots/reproduced_three_charts.png)

#### Study Time vs Final Grade
{_df_to_md(study_df)}

#### Past Failures vs Final Grade
{_df_to_md(fail_df)}

#### Absences Intervals vs Final Grade
{_df_to_md(abs_df)}

### 4.3 Additional Visual Analytics
![Grade Distribution and Pass vs Fail](../screenshots/grade_distribution_and_pass_fail.png)

![Correlation Heatmap](../screenshots/correlation_heatmap.png)

---

## 5. Key Data-Driven Analytical Insights

{insight_md}

---

## 6. SQL & Excel Deliverables

- **SQL Script:** `database/student_database.sql` defines `student_academic_analytics` with normalized tables `Students`, `Academic_Records`, and `Attendance`, plus `INSERT`, `UPDATE`, `DELETE`, `WHERE`, `GROUP BY`, `ORDER BY`, `JOIN`, and aggregate queries.
- **Local Relational Mirror:** `database/student_academic_analytics.db` (SQLite) supports interactive SQL execution and CRUD operations in the application when MySQL Server is unavailable locally.
- **Excel Workbook:** `excel/student_analysis.xlsx` includes dynamic formulas (`AVERAGE`, `COUNTIF`, `SUMIF`, `IF`, `MAX`, `MIN`, `MEDIAN`, `STDEV.S`), Conditional Formatting, a PivotTable-ready Excel Table, and native editable Excel BarCharts.
- **Tableau Export:** `dashboard/tableau_data.csv` provides clean dimensions and numeric flags ready for Tableau Public/Desktop ingestion.
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def main() -> None:
    dataset_dir = BASE_DIR / "dataset"
    raw_csv = dataset_dir / "raw_data.csv"
    if not raw_csv.exists():
        download_uci_datasets(dataset_dir)

    raw_df = load_local_csv(raw_csv)
    cleaned_df, report = clean_student_dataframe(raw_df)
    export_cleaned_and_tableau_datasets(
        cleaned_df,
        dataset_dir / "cleaned_data.csv",
        BASE_DIR / "dashboard" / "tableau_data.csv",
    )
    db_counts = sync_sqlite_database(
        cleaned_df, BASE_DIR / "database" / "student_academic_analytics.db"
    )
    chart_paths = save_mandatory_charts_png(
        cleaned_df, BASE_DIR / "screenshots", include_45_plus=True
    )
    excel_path = generate_excel_workbook(
        raw_df, cleaned_df, BASE_DIR / "excel" / "student_analysis.xlsx"
    )
    summary_path = BASE_DIR / "reports" / "analytical_summary.md"
    generate_markdown_summary(cleaned_df, report, summary_path)

    print("Artifacts generated successfully:")
    print("  Cleaned rows:", len(cleaned_df), "cols:", len(cleaned_df.columns))
    print("  SQLite table counts:", db_counts)
    print("  PNG charts:", {k: str(v.name) for k, v in chart_paths.items()})
    print("  Excel workbook:", excel_path)
    print("  Summary report:", summary_path)


if __name__ == "__main__":
    main()
