"""Automated verification tests for Student Academic Performance Analytics."""

from __future__ import annotations

import hashlib
import sqlite3
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from python.data_analysis import (
    compute_correlation_analysis,
    compute_descriptive_statistics,
    compute_kpis,
    generate_analytical_insights,
    summarize_absences_impact,
    summarize_failures_impact,
    summarize_study_time_impact,
)
from python.data_cleaning import clean_student_dataframe
from python.database_manager import (
    PRESET_SQL_QUERIES,
    crud_delete_student_sqlite,
    crud_insert_student_sqlite,
    crud_update_grade_sqlite,
    run_sqlite_query,
    sync_sqlite_database,
)
from python.dataset_loader import load_local_csv
from python.excel_report import generate_excel_workbook
from python.visualization import (
    plotly_absences_impact,
    plotly_attendance_vs_grade,
    plotly_correlation_heatmap,
    plotly_grade_distribution,
    plotly_pass_vs_fail,
    plotly_past_failures_impact,
    plotly_performance_distribution,
    plotly_study_time_distribution,
    plotly_study_time_impact,
    plotly_subject_or_term_performance,
)


def test_original_image_preserved():
    img_path = BASE_DIR / "assets" / "original_three_graphs.jpg"
    assert img_path.exists(), "assets/original_three_graphs.jpg must exist"
    sha = hashlib.sha256(img_path.read_bytes()).hexdigest().upper()
    assert sha == "22998B9CC99E4A8F7B4D538AFB4293DA48F60C41E049DDD57B9E61358750AF67"
    with Image.open(img_path) as im:
        assert im.size == (460, 1024)


def test_data_cleaning_on_dirty_synthetic_fixture():
    dirty_df = pd.DataFrame(
        [
            {"Student_ID": "S1", "Gender": "female", "Age": 17, "Study_Time": 2, "Previous_Failures": 0, "Absences": 4, "G1": 12, "G2": 13, "G3": 14},
            {"Student_ID": "S1", "Gender": "female", "Age": 17, "Study_Time": 2, "Previous_Failures": 0, "Absences": 4, "G1": 12, "G2": 13, "G3": 14},
            {"Student_ID": "S2", "Gender": "M", "Age": None, "Study_Time": "bad", "Previous_Failures": -1, "Absences": 5, "G1": 10, "G2": 11, "G3": 25},
        ]
    )
    cleaned, report = clean_student_dataframe(dirty_df)
    assert report.exact_duplicate_rows == 1
    assert report.dtype_issues.get("Study_Time") == 1
    assert report.invalid_values.get("G3") == 1
    assert len(cleaned) == 2
    assert cleaned["G3"].max() <= 20
    assert cleaned["Previous_Failures"].min() >= 0
    assert cleaned.isna().sum().sum() == 0


def test_uci_dataset_kpis_and_reference_aggregations():
    raw_df = load_local_csv(BASE_DIR / "dataset" / "raw_data.csv")
    cleaned_df, _ = clean_student_dataframe(raw_df)
    assert len(cleaned_df) == 395

    kpis = compute_kpis(cleaned_df)
    assert kpis["total_students"] == 395
    assert kpis["highest_final_grade"] == 20.0
    assert kpis["lowest_final_grade"] == 0.0
    assert 10.0 <= kpis["average_final_grade"] <= 11.0

    # Verify exact averages matching the student's reference Excel photograph
    study_df = summarize_study_time_impact(cleaned_df).set_index("Study_Time")
    assert study_df.loc[1, "Avg_Final_Grade"] == 10.05
    assert study_df.loc[2, "Avg_Final_Grade"] == 10.17
    assert study_df.loc[3, "Avg_Final_Grade"] == 11.40
    assert study_df.loc[4, "Avg_Final_Grade"] == 11.26

    fail_df = summarize_failures_impact(cleaned_df).set_index("Previous_Failures")
    assert fail_df.loc[0, "Avg_Final_Grade"] == 11.25
    assert fail_df.loc[1, "Avg_Final_Grade"] == 8.12
    assert fail_df.loc[2, "Avg_Final_Grade"] == 6.24
    assert fail_df.loc[3, "Avg_Final_Grade"] == 5.69

    abs_ref = summarize_absences_impact(cleaned_df, include_45_plus=False).set_index("Absence_Bucket")
    assert len(abs_ref) == 9
    assert abs_ref.loc["0-4", "Avg_Final_Grade"] == 10.14
    assert abs_ref.loc["20-24", "Avg_Final_Grade"] == 11.90
    assert abs_ref.loc["40-44", "Avg_Final_Grade"] == 11.00

    desc = compute_descriptive_statistics(cleaned_df)
    assert not desc.empty
    corr = compute_correlation_analysis(cleaned_df)
    assert "G3" in corr["matrix"].columns
    insights = generate_analytical_insights(cleaned_df)
    assert len(insights) >= 4


def test_plotly_charts_generate_without_error():
    cleaned_df = pd.read_csv(BASE_DIR / "dataset" / "cleaned_data.csv")
    for dark in (False, True):
        figs = [
            plotly_study_time_impact(cleaned_df, dark_mode=dark),
            plotly_past_failures_impact(cleaned_df, dark_mode=dark),
            plotly_absences_impact(cleaned_df, dark_mode=dark),
            plotly_subject_or_term_performance(cleaned_df, dark_mode=dark),
            plotly_grade_distribution(cleaned_df, dark_mode=dark),
            plotly_pass_vs_fail(cleaned_df, dark_mode=dark),
            plotly_attendance_vs_grade(cleaned_df, dark_mode=dark),
            plotly_study_time_distribution(cleaned_df, dark_mode=dark),
            plotly_correlation_heatmap(cleaned_df, dark_mode=dark),
            plotly_performance_distribution(cleaned_df, dark_mode=dark),
        ]
        for f in figs:
            assert len(f.data) >= 1


def test_sqlite_database_crud_and_queries(tmp_path):
    cleaned_df = pd.read_csv(BASE_DIR / "dataset" / "cleaned_data.csv")
    test_db = tmp_path / "test_analytics.db"
    counts = sync_sqlite_database(cleaned_df, test_db)
    assert counts == {"Students": 395, "Academic_Records": 395, "Attendance": 395}

    for name, sql in PRESET_SQL_QUERIES.items():
        res_df, _ = run_sqlite_query(test_db, sql)
        assert res_df is not None and not res_df.empty, f"Query failed: {name}"

    crud_insert_student_sqlite(test_db, "STU-TEST", "F", 18, 3, 0, 2, 15, 16, 16)
    res, _ = run_sqlite_query(test_db, "SELECT g3 FROM Academic_Records WHERE student_id = 'STU-TEST'")
    assert int(res["g3"].iloc[0]) == 16

    crud_update_grade_sqlite(test_db, "STU-TEST", 18, 1)
    res2, _ = run_sqlite_query(test_db, "SELECT g3 FROM Academic_Records WHERE student_id = 'STU-TEST'")
    assert int(res2["g3"].iloc[0]) == 18

    crud_delete_student_sqlite(test_db, "STU-TEST")
    res3, _ = run_sqlite_query(test_db, "SELECT * FROM Students WHERE student_id = 'STU-TEST'")
    assert res3.empty


def test_excel_workbook_formulas_and_charts(tmp_path):
    raw_df = load_local_csv(BASE_DIR / "dataset" / "raw_data.csv")
    cleaned_df = pd.read_csv(BASE_DIR / "dataset" / "cleaned_data.csv")
    xlsx = tmp_path / "test_report.xlsx"
    generate_excel_workbook(raw_df, cleaned_df, xlsx)
    assert xlsx.exists()

    wb = load_workbook(xlsx, data_only=False)
    expected_sheets = {
        "Academic_Summary",
        "Raw_Student_Data",
        "Cleaned_Dataset",
        "Statistical_Summary",
        "Pivot_Table_Ready",
        "Original_Reference_Note",
    }
    assert expected_sheets.issubset(set(wb.sheetnames))
    ws_sum = wb["Academic_Summary"]
    assert str(ws_sum["B7"].value).startswith("=AVERAGE(")
    assert str(ws_sum["B8"].value).startswith("=MAX(")
    assert str(ws_sum["B9"].value).startswith("=MIN(")
    assert str(ws_sum["B10"].value).startswith("=COUNTIF(")
    assert str(ws_sum["B11"].value).startswith("=IF(")
    assert len(ws_sum._charts) == 3
