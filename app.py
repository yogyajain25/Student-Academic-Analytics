"""
Student Academic Performance Analysis & Visualization System
============================================================
End-to-end interactive Business Intelligence application built with
Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, SQLite/MySQL,
OpenPyXL, and Streamlit.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from python.data_analysis import (
    compute_correlation_analysis,
    compute_descriptive_statistics,
    compute_grade_distribution,
    compute_kpis,
    generate_analytical_insights,
    identify_students_needing_support,
    summarize_absences_impact,
    summarize_failures_impact,
    summarize_study_time_impact,
)
from python.data_cleaning import (
    clean_student_dataframe,
    export_cleaned_and_tableau_datasets,
)
from python.database_manager import (
    PRESET_SQL_QUERIES,
    crud_delete_student_sqlite,
    crud_insert_student_sqlite,
    crud_update_grade_sqlite,
    deploy_and_sync_mysql,
    run_mysql_query,
    run_sqlite_query,
    sync_sqlite_database,
    test_mysql_connection,
)
from python.dataset_loader import (
    DATASET_SOURCE_METADATA,
    download_uci_datasets,
    load_local_csv,
    load_uploaded_file,
)
from python.excel_report import generate_excel_workbook
from python.visualization import (
    plotly_absences_impact,
    plotly_attendance_vs_grade,
    plotly_correlation_heatmap,
    plotly_grade_band_summary,
    plotly_grade_distribution,
    plotly_pass_vs_fail,
    plotly_past_failures_impact,
    plotly_performance_distribution,
    plotly_study_time_distribution,
    plotly_study_time_impact,
    plotly_subject_or_term_performance,
    save_mandatory_charts_png,
)

# ---------------------------------------------------------------------------
# Project Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DATASET_DIR = BASE_DIR / "dataset"
DATABASE_DIR = BASE_DIR / "database"
EXCEL_DIR = BASE_DIR / "excel"
DASHBOARD_DIR = BASE_DIR / "dashboard"
REPORTS_DIR = BASE_DIR / "reports"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"

RAW_CSV_PATH = DATASET_DIR / "raw_data.csv"
POR_CSV_PATH = DATASET_DIR / "uci_student_por_reference.csv"
CLEANED_CSV_PATH = DATASET_DIR / "cleaned_data.csv"
TABLEAU_CSV_PATH = DASHBOARD_DIR / "tableau_data.csv"
SQL_SCRIPT_PATH = DATABASE_DIR / "student_database.sql"
SQLITE_DB_PATH = DATABASE_DIR / "student_academic_analytics.db"
EXCEL_PATH = EXCEL_DIR / "student_analysis.xlsx"
SUMMARY_MD_PATH = REPORTS_DIR / "analytical_summary.md"


# ---------------------------------------------------------------------------
# Page Config & BI Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Student Academic Performance Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _inject_theme_css(dark_mode: bool) -> None:
    """Inject complete Bright/Dark theme CSS plus circular top-right toggle styling."""
    if dark_mode:
        app_bg = "#0F172A"
        sidebar_bg = "#1E293B"
        card_bg = "#1E293B"
        card_border = "#334155"
        text_primary = "#F1F5F9"
        text_muted = "#94A3B8"
        heading_col = "#93C5FD"
        banner_bg = "linear-gradient(90deg, #1E3A5F 0%, #2563EB 100%)"
        input_bg = "#0F172A"
        toggle_bg = "#F8FAFC"
        toggle_fg = "#0F172A"
        toggle_border = "#F59E0B"
    else:
        app_bg = "#F8FAFC"
        sidebar_bg = "#FFFFFF"
        card_bg = "#FFFFFF"
        card_border = "#E2E8F0"
        text_primary = "#1A202C"
        text_muted = "#4A5568"
        heading_col = "#1B365D"
        banner_bg = "linear-gradient(90deg, #1B365D 0%, #2B548F 100%)"
        input_bg = "#FFFFFF"
        toggle_bg = "#1B365D"
        toggle_fg = "#FFFFFF"
        toggle_border = "#CBD5E0"

    dark_overrides = ""
    if dark_mode:
        dark_overrides = f"""
        [data-testid="stAppViewContainer"] .stMarkdown,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stMetricLabel"] *,
        [data-testid="stMetricValue"] *,
        [data-testid="stCaptionContainer"] * {{
            color: {text_primary} !important;
        }}
        [data-testid="stAppViewContainer"] input,
        [data-testid="stAppViewContainer"] textarea,
        [data-testid="stSidebar"] input,
        [data-baseweb="base-input"],
        [data-baseweb="select"],
        [data-baseweb="select"] > div,
        [data-baseweb="select"] > div > div,
        [data-baseweb="select"] > div > div > div,
        [data-baseweb="input"],
        [data-baseweb="input"] > div {{
            background-color: {input_bg} !important;
            color: {text_primary} !important;
            border-color: {card_border} !important;
        }}
        [data-baseweb="select"] svg {{
            fill: {text_primary} !important;
            color: {text_primary} !important;
        }}
        [data-baseweb="tag"] {{
            background-color: #1D4ED8 !important;
            color: #FFFFFF !important;
        }}
        [data-baseweb="tag"] span,
        [data-baseweb="tag"] svg {{
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }}
        input::placeholder, textarea::placeholder {{
            color: {text_muted} !important;
            opacity: 1 !important;
        }}
        [data-testid="stAlert"] {{
            background-color: {card_bg} !important;
            border: 1px solid {card_border} !important;
            color: {text_primary} !important;
        }}
        .stButton > button:not(.st-key-theme_toggle_btn button),
        .stDownloadButton > button {{
            background-color: #1E3A5F !important;
            color: #F8FAFC !important;
            border: 1px solid #3B82F6 !important;
        }}
        [data-testid="stExpander"] {{
            background-color: {card_bg} !important;
            border-color: {card_border} !important;
        }}
        table, thead, tbody, tr, th, td {{
            background-color: {card_bg} !important;
            color: {text_primary} !important;
            border-color: {card_border} !important;
        }}
        """

    st.markdown(
        f"""
        <style>
            [data-testid="stAppViewContainer"], .stApp {{
                background-color: {app_bg} !important;
                color: {text_primary} !important;
            }}
            [data-testid="stHeader"] {{
                background: transparent !important;
            }}
            [data-testid="stSidebar"] {{
                background-color: {sidebar_bg} !important;
                border-right: 1px solid {card_border};
            }}
            .block-container {{
                padding-top: 2.35rem !important;
            }}
            .main-header {{
                background: {banner_bg};
                color: #FFFFFF;
                padding: 1.05rem 1.45rem;
                border-radius: 10px;
                margin-bottom: 1rem;
            }}
            .main-header h1 {{
                color: #FFFFFF !important;
                margin: 0;
                font-size: 1.5rem;
                font-weight: 700;
            }}
            .main-header p {{
                color: #E2E8F0 !important;
                margin: 0.25rem 0 0 0;
                font-size: 0.9rem;
            }}
            .st-key-theme_toggle_btn {{
                display: flex !important;
                justify-content: flex-end !important;
                align-items: center !important;
                width: 100% !important;
            }}
            .st-key-theme_toggle_btn button {{
                width: 46px !important;
                height: 46px !important;
                min-width: 46px !important;
                max-width: 46px !important;
                min-height: 46px !important;
                max-height: 46px !important;
                border-radius: 50% !important;
                padding: 0 !important;
                margin-left: auto !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                background-color: {toggle_bg} !important;
                color: {toggle_fg} !important;
                border: 2px solid {toggle_border} !important;
                box-shadow: 0 3px 10px rgba(15, 23, 42, 0.22) !important;
                font-size: 1.25rem !important;
                line-height: 1 !important;
                transition: transform 0.15s ease;
            }}
            .st-key-theme_toggle_btn button:hover {{
                transform: scale(1.06);
            }}
            .st-key-theme_toggle_btn button p {{
                margin: 0 !important;
                font-size: 1.2rem !important;
                line-height: 1 !important;
                color: {toggle_fg} !important;
            }}
            .kpi-card {{
                background: {card_bg};
                border: 1px solid {card_border};
                border-top: 4px solid {heading_col};
                border-radius: 8px;
                padding: 0.85rem 1rem;
                box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
            }}
            .kpi-label {{
                font-size: 0.78rem;
                font-weight: 600;
                color: {text_muted};
                text-transform: uppercase;
                letter-spacing: 0.03em;
            }}
            .kpi-value {{
                font-size: 1.6rem;
                font-weight: 700;
                color: {heading_col};
                margin-top: 0.2rem;
            }}
            .kpi-sub {{
                font-size: 0.76rem;
                color: {text_muted};
                margin-top: 0.15rem;
            }}
            .insight-card {{
                background: {card_bg};
                border-left: 4px solid #2B6CB0;
                border-top: 1px solid {card_border};
                border-right: 1px solid {card_border};
                border-bottom: 1px solid {card_border};
                border-radius: 6px;
                padding: 0.85rem 1rem;
                margin-bottom: 0.65rem;
            }}
            .insight-cat {{
                font-size: 0.75rem;
                font-weight: 700;
                color: #3B82F6;
                text-transform: uppercase;
            }}
            .insight-title {{
                font-size: 0.98rem;
                font-weight: 700;
                color: {heading_col};
                margin: 0.15rem 0;
            }}
            .insight-detail {{
                font-size: 0.88rem;
                color: {text_primary};
                line-height: 1.45;
            }}
            .section-banner {{
                font-size: 1.12rem;
                font-weight: 700;
                color: {heading_col};
                border-bottom: 2px solid {card_border};
                padding-bottom: 0.3rem;
                margin: 1rem 0 0.75rem 0;
            }}
            {dark_overrides}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Data Initialization & State Helpers
# ---------------------------------------------------------------------------
def _bootstrap_initial_state() -> None:
    """Ensure datasets, SQLite database, and state DataFrames are loaded once."""
    if not RAW_CSV_PATH.exists():
        download_uci_datasets(DATASET_DIR)

    if "raw_df" not in st.session_state:
        raw_df = load_local_csv(RAW_CSV_PATH)
        cleaned_df, report = clean_student_dataframe(raw_df)
        export_cleaned_and_tableau_datasets(cleaned_df, CLEANED_CSV_PATH, TABLEAU_CSV_PATH)
        if not SQLITE_DB_PATH.exists():
            sync_sqlite_database(cleaned_df, SQLITE_DB_PATH)
        if not EXCEL_PATH.exists():
            generate_excel_workbook(raw_df, cleaned_df, EXCEL_PATH)
        st.session_state["raw_df"] = raw_df
        st.session_state["cleaned_df"] = cleaned_df
        st.session_state["cleaning_report"] = report
        st.session_state["dataset_label"] = "UCI Student Performance — Mathematics (student-mat.csv, n=395)"


def _set_active_dataset(raw_df: pd.DataFrame, label: str, sync_artifacts: bool = True) -> None:
    """Run cleaning pipeline on a newly loaded dataset and update session state."""
    cleaned_df, report = clean_student_dataframe(raw_df)
    st.session_state["raw_df"] = raw_df
    st.session_state["cleaned_df"] = cleaned_df
    st.session_state["cleaning_report"] = report
    st.session_state["dataset_label"] = label
    if sync_artifacts:
        export_cleaned_and_tableau_datasets(cleaned_df, CLEANED_CSV_PATH, TABLEAU_CSV_PATH)
        sync_sqlite_database(cleaned_df, SQLITE_DB_PATH)


def _render_kpi_cards(kpis: dict, dark_mode: bool = False) -> None:
    """Render 6 clean BI KPI cards using dynamically computed statistics."""
    cols = st.columns(6)
    cards = [
        ("Total Students", f"{kpis['total_students']:,}", "Filtered active records", "#60A5FA" if dark_mode else "#1B365D"),
        ("Average Final Grade", f"{kpis['average_final_grade']:.2f}", f"Median: {kpis['median_final_grade']:.2f} / 20", "#3B82F6" if dark_mode else "#2B6CB0"),
        ("Highest Final Grade", f"{kpis['highest_final_grade']:.0f}", "Max G3 on 0-20 scale", "#22C55E" if dark_mode else "#2F855A"),
        ("Lowest Final Grade", f"{kpis['lowest_final_grade']:.0f}", "Min G3 on 0-20 scale", "#F87171" if dark_mode else "#C53030"),
        ("Pass Percentage", f"{kpis['pass_percentage']:.1f}%", f"{kpis['pass_count']} Pass / {kpis['fail_count']} Fail", "#4ADE80" if dark_mode else "#4C8C3A"),
        ("Average Absences", f"{kpis['average_absences']:.2f}", f"{kpis['support_needed_count']} need support", "#F59E0B" if dark_mode else "#D97706"),
    ]
    for col, (label, val, sub, accent) in zip(cols, cards):
        col.markdown(
            f"""
            <div class="kpi-card" style="border-top-color:{accent};">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _apply_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render global interactive filters (Module 9) and return filtered DataFrame."""
    st.sidebar.markdown("### Interactive Data Filters")
    filtered = df.copy()

    # Student ID search / quick filter
    id_query = st.sidebar.text_input("Filter Student ID (contains)", value="", placeholder="e.g. STU-01")
    if id_query.strip() and "Student_ID" in filtered.columns:
        filtered = filtered[
            filtered["Student_ID"].astype(str).str.contains(id_query.strip(), case=False, na=False)
        ]

    # Gender filter if present
    if "Gender" in df.columns and df["Gender"].dropna().nunique() > 1:
        genders = sorted(df["Gender"].dropna().unique().tolist())
        sel_genders = st.sidebar.multiselect("Gender", options=genders, default=genders)
        if sel_genders:
            filtered = filtered[filtered["Gender"].isin(sel_genders)]

    # Study Time filter
    if "Study_Time" in df.columns:
        st_opts = sorted(df["Study_Time"].dropna().unique().tolist())
        sel_study = st.sidebar.multiselect("Study Time Level (1-4)", options=st_opts, default=st_opts)
        if sel_study:
            filtered = filtered[filtered["Study_Time"].isin(sel_study)]

    # Previous Failures filter
    if "Previous_Failures" in df.columns:
        fail_opts = sorted(df["Previous_Failures"].dropna().unique().tolist())
        sel_fail = st.sidebar.multiselect("Previous Failures", options=fail_opts, default=fail_opts)
        if sel_fail:
            filtered = filtered[filtered["Previous_Failures"].isin(sel_fail)]

    # Absences slider
    if "Absences" in df.columns and not df["Absences"].dropna().empty:
        min_abs = int(df["Absences"].min())
        max_abs = int(df["Absences"].max())
        if min_abs < max_abs:
            abs_range = st.sidebar.slider("Absences Range", min_abs, max_abs, (min_abs, max_abs))
            filtered = filtered[filtered["Absences"].between(abs_range[0], abs_range[1])]

    # Final Grade (G3) slider
    if "G3" in df.columns and not df["G3"].dropna().empty:
        min_g3 = int(df["G3"].min())
        max_g3 = int(df["G3"].max())
        if min_g3 < max_g3:
            g3_range = st.sidebar.slider("Final Grade (G3) Range", min_g3, max_g3, (min_g3, max_g3))
            filtered = filtered[filtered["G3"].between(g3_range[0], g3_range[1])]

    return filtered


# ---------------------------------------------------------------------------
# Page Sections (8 Sidebar Navigation Modules)
# ---------------------------------------------------------------------------
def page_dashboard(df: pd.DataFrame, dark_mode: bool = False) -> None:
    st.markdown('<div class="section-banner">Executive Performance Overview</div>', unsafe_allow_html=True)
    kpis = compute_kpis(df)
    _render_kpi_cards(kpis, dark_mode=dark_mode)
    st.write("")

    if df.empty:
        st.warning("No student records match the current sidebar filter criteria. Please broaden your filters.")
        return

    st.markdown('<div class="section-banner">Core Academic Drivers (Recreated Analytical Charts)</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.plotly_chart(plotly_study_time_impact(df, dark_mode=dark_mode), use_container_width=True)
    with c2:
        st.plotly_chart(plotly_past_failures_impact(df, dark_mode=dark_mode), use_container_width=True)
    with c3:
        st.plotly_chart(plotly_absences_impact(df, include_45_plus=True, dark_mode=dark_mode), use_container_width=True)

    c_left, c_right = st.columns([1.25, 1.0])
    with c_left:
        st.plotly_chart(plotly_grade_distribution(df, dark_mode=dark_mode), use_container_width=True)
    with c_right:
        st.plotly_chart(plotly_pass_vs_fail(df, dark_mode=dark_mode), use_container_width=True)

    st.markdown('<div class="section-banner">Data-Driven Analytical Insights</div>', unsafe_allow_html=True)
    insights = generate_analytical_insights(df)
    for item in insights:
        st.markdown(
            f"""
            <div class="insight-card">
                <div class="insight-cat">{item['category']}</div>
                <div class="insight-title">{item['title']}</div>
                <div class="insight-detail">{item['detail']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def page_student_records(cleaned_df: pd.DataFrame, filtered_df: pd.DataFrame) -> None:
    st.markdown('<div class="section-banner">Import & Dataset Management</div>', unsafe_allow_html=True)

    col_up, col_preset = st.columns([1.4, 1.0])
    with col_up:
        uploaded = st.file_uploader(
            "Import Student Dataset (CSV or Excel .xlsx/.xls)",
            type=["csv", "xlsx", "xls"],
            help="Required metrics: Study_Time, Previous_Failures, Absences, G1, G2, G3 (UCI or custom columns auto-mapped).",
        )
        if uploaded is not None:
            try:
                new_raw = load_uploaded_file(uploaded)
                required = {"Study_Time", "Previous_Failures", "Absences", "G3"}
                missing_req = required - set(new_raw.columns)
                if missing_req:
                    st.error(f"Uploaded file is missing required academic columns: {sorted(missing_req)}")
                else:
                    if st.button("Apply Uploaded Dataset", type="primary"):
                        _set_active_dataset(new_raw, f"Uploaded File: {uploaded.name}")
                        st.success(f"Loaded and cleaned {len(new_raw)} records from {uploaded.name}.")
                        st.rerun()
            except Exception as exc:
                st.error(f"Could not parse uploaded file: {exc}")

    with col_preset:
        st.markdown("**Switch Built-in Reference Datasets**")
        b1, b2 = st.columns(2)
        if b1.button("UCI Math (n=395)", use_container_width=True):
            raw_mat = load_local_csv(RAW_CSV_PATH)
            _set_active_dataset(raw_mat, "UCI Student Performance — Mathematics (student-mat.csv, n=395)")
            st.rerun()
        if b2.button("Math + Portuguese", use_container_width=True):
            if not POR_CSV_PATH.exists():
                download_uci_datasets(DATASET_DIR)
            df_m = load_local_csv(RAW_CSV_PATH)
            df_p = load_local_csv(POR_CSV_PATH)
            combined = pd.concat([df_m, df_p], ignore_index=True)
            _set_active_dataset(combined, "UCI Combined Mathematics + Portuguese (n=1,044)", sync_artifacts=False)
            st.rerun()

    st.info(
        f"**Active Dataset:** {st.session_state.get('dataset_label', 'UCI Mathematics')}  |  "
        "Note: `Student_Name` and separate `Internal_Marks` are not fabricated when absent from anonymized source files."
    )

    st.markdown('<div class="section-banner">Search & Individual Student Performance</div>', unsafe_allow_html=True)
    c_search, c_band = st.columns([1.2, 1.0])
    search_id = c_search.text_input("Search by Student ID", placeholder="Enter e.g. STU-001 or 025")
    band_opts = ["All"] + (sorted(filtered_df["Grade_Band"].dropna().unique().tolist()) if "Grade_Band" in filtered_df.columns else [])
    sel_band = c_band.selectbox("Filter by Grade Band", band_opts)

    view_df = filtered_df.copy()
    if search_id.strip():
        view_df = view_df[view_df["Student_ID"].astype(str).str.contains(search_id.strip(), case=False, na=False)]
    if sel_band != "All" and "Grade_Band" in view_df.columns:
        view_df = view_df[view_df["Grade_Band"] == sel_band]

    if not view_df.empty:
        selected_sid = st.selectbox("Inspect Individual Student Profile", view_df["Student_ID"].tolist())
        stu = view_df[view_df["Student_ID"] == selected_sid].iloc[0]
        p_r1 = st.columns(3)
        p_r1[0].metric("Student ID", str(stu["Student_ID"]))
        p_r1[1].metric("Gender / Age", f"{stu.get('Gender', 'N/A')} / {stu.get('Age', 'N/A')}")
        p_r1[2].metric("Study Time", f"Level {stu.get('Study_Time', 'N/A')}")
        p_r2 = st.columns(3)
        p_r2[0].metric("Past Failures", f"{stu.get('Previous_Failures', 'N/A')}")
        p_r2[1].metric("Absences", f"{stu.get('Absences', 'N/A')} days")
        avg_g3 = cleaned_df["G3"].mean() if "G3" in cleaned_df.columns else 0
        p_r2[2].metric("Final Grade (G3)", f"{stu.get('G3', 'N/A')} / 20", delta=f"{float(stu.get('G3', 0)) - avg_g3:+.2f} vs avg")

        extra_cols = {
            k: stu[k]
            for k in ["Student_Name", "Subject", "Internal_Marks", "G1", "G2", "Pass_Status", "Grade_Band", "Academic_Support_Needed"]
            if k in stu.index and pd.notna(stu[k])
        }
        st.caption(" | ".join([f"**{k}**: {v}" for k, v in extra_cols.items()]))

    st.markdown('<div class="section-banner">Filtered Student Records Table</div>', unsafe_allow_html=True)
    st.dataframe(view_df, use_container_width=True, height=380)

    dl1, dl2 = st.columns(2)
    dl1.download_button(
        "Download Cleaned Dataset (CSV)",
        data=view_df.to_csv(index=False).encode("utf-8"),
        file_name="cleaned_student_records.csv",
        mime="text/csv",
        use_container_width=True,
    )
    dl2.download_button(
        "Download Tableau-Ready Dataset (CSV)",
        data=cleaned_df.to_csv(index=False).encode("utf-8"),
        file_name="tableau_data.csv",
        mime="text/csv",
        use_container_width=True,
    )


def page_data_cleaning(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> None:
    st.markdown('<div class="section-banner">Python Data Cleaning & Transformation Pipeline</div>', unsafe_allow_html=True)
    report = st.session_state["cleaning_report"]

    c_opt1, c_opt2, c_opt3, c_btn = st.columns([1, 1, 1, 1.2])
    opt_dupes = c_opt1.checkbox("Drop Exact/ID Duplicates", value=True)
    opt_impute = c_opt2.checkbox("Impute Missing Values", value=True)
    opt_clip = c_opt3.checkbox("Clip Out-of-Range Values", value=True)
    if c_btn.button("Re-Run Cleaning & Save CSVs", type="primary", use_container_width=True):
        new_clean, new_rep = clean_student_dataframe(
            raw_df,
            drop_duplicates=opt_dupes,
            impute_missing=opt_impute,
            clip_invalid_ranges=opt_clip,
        )
        export_cleaned_and_tableau_datasets(new_clean, CLEANED_CSV_PATH, TABLEAU_CSV_PATH)
        st.session_state["cleaned_df"] = new_clean
        st.session_state["cleaning_report"] = new_rep
        report = new_rep
        cleaned_df = new_clean
        st.success("Data cleaning completed and exported to dataset/cleaned_data.csv and dashboard/tableau_data.csv.")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Raw Shape", f"{report.raw_rows} x {report.raw_cols}")
    m2.metric("Cleaned Shape", f"{report.cleaned_rows} x {report.cleaned_cols}")
    m3.metric("Missing Cells Found", report.total_missing_cells)
    m4.metric("Duplicates Found", report.exact_duplicate_rows)
    m5.metric("Absences Outliers (IQR)", report.outliers_detected.get("Absences", 0))

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Audit & Cleaning Actions Performed**")
        for act in report.actions_taken:
            st.write(f"- {act}")

        st.markdown("**Data Type & Validity Diagnostics**")
        diag_df = pd.DataFrame(
            [
                {"Check": "Non-Numeric Type Coercions", "Details": str(report.dtype_issues or "None detected")},
                {"Check": "Out-of-Range Values", "Details": str(report.invalid_values or "None detected")},
                {"Check": "IQR Outliers Flagged", "Details": str(report.outliers_detected or "None detected")},
                {"Check": "Valid Zero Grades (G3 = 0)", "Details": str(report.zero_final_grades)},
            ]
        )
        st.table(diag_df)

    with col_b:
        st.markdown("**Column Schema & Post-Cleaning Data Types**")
        schema_df = pd.DataFrame(
            [
                {
                    "Column": col,
                    "Data Type": dtype,
                    "Missing After Clean": int(cleaned_df[col].isna().sum()),
                    "Sample Value": str(cleaned_df[col].iloc[0]) if not cleaned_df.empty else "",
                }
                for col, dtype in report.column_dtypes_after.items()
            ]
        )
        st.dataframe(schema_df, use_container_width=True, height=340)

    st.markdown("**Preview of Cleaned & Transformed Dataset**")
    st.dataframe(cleaned_df.head(25), use_container_width=True)


def page_statistical_analysis(df: pd.DataFrame, dark_mode: bool = False) -> None:
    st.markdown('<div class="section-banner">Descriptive Statistics & Distribution Summary</div>', unsafe_allow_html=True)
    if df.empty:
        st.warning("No records available under current filters.")
        return

    desc_df = compute_descriptive_statistics(df)
    st.dataframe(desc_df, use_container_width=True)

    c1, c2 = st.columns([1.05, 1.0])
    with c1:
        st.markdown("**Grade Band Distribution**")
        st.dataframe(compute_grade_distribution(df), use_container_width=True)
        st.markdown("**Study Time Summary**")
        st.dataframe(summarize_study_time_impact(df), use_container_width=True)
    with c2:
        st.markdown("**Past Failures Summary**")
        st.dataframe(summarize_failures_impact(df), use_container_width=True)
        st.markdown("**Absences Interval Summary**")
        st.dataframe(summarize_absences_impact(df, include_45_plus=True), use_container_width=True)

    st.markdown('<div class="section-banner">Correlation Analysis With Final Grade (G3)</div>', unsafe_allow_html=True)
    corr_res = compute_correlation_analysis(df)
    c_corr1, c_corr2 = st.columns([1.0, 1.2])
    with c_corr1:
        st.dataframe(corr_res["g3_correlations"], use_container_width=True, height=380)
        st.caption("Note: Correlation coefficients quantify statistical association and do not establish causation.")
    with c_corr2:
        st.plotly_chart(plotly_correlation_heatmap(df, dark_mode=dark_mode), use_container_width=True)

    st.markdown('<div class="section-banner">Students Requiring Academic Support Review</div>', unsafe_allow_html=True)
    support_df = identify_students_needing_support(df)
    st.caption(f"{len(support_df)} student(s) flagged via G3 < 10, Previous_Failures >= 2, or Absences >= 15.")
    st.dataframe(support_df, use_container_width=True, height=280)


def page_visualizations(df: pd.DataFrame, dark_mode: bool = False) -> None:
    st.markdown('<div class="section-banner">Mandatory Academic Driver Visualizations</div>', unsafe_allow_html=True)
    if df.empty:
        st.warning("No records match the current filters.")
        return

    t1, t2, t3 = st.columns([1.05, 1.05, 0.9])
    zoom_study = t1.checkbox(
        "Excel 9–12 Axis (Study Time)",
        value=False,
        help="In the student's Excel screenshot, Excel auto-scaled the x-axis starting at 9.0. Toggle to compare with zero-baseline.",
    )
    include_45 = t2.checkbox(
        "Include 45+ Absences Bin (n=3)",
        value=True,
        help="Uncheck to view only the 0–44 intervals shown in the 9-bar reference chart.",
    )
    if t3.button("Export PNG Charts", use_container_width=True):
        saved = save_mandatory_charts_png(df, SCREENSHOTS_DIR, include_45_plus=include_45)
        st.success(f"Saved {len(saved)} PNG chart(s) in screenshots/.")

    m1, m2, m3 = st.columns(3)
    with m1:
        st.plotly_chart(plotly_study_time_impact(df, use_reference_zoom=zoom_study, dark_mode=dark_mode), use_container_width=True)
    with m2:
        st.plotly_chart(plotly_past_failures_impact(df, dark_mode=dark_mode), use_container_width=True)
    with m3:
        st.plotly_chart(plotly_absences_impact(df, include_45_plus=include_45, dark_mode=dark_mode), use_container_width=True)

    st.markdown('<div class="section-banner">Additional Dynamic Analytics Visualizations</div>', unsafe_allow_html=True)
    r1_c1, r1_c2 = st.columns(2)
    with r1_c1:
        st.plotly_chart(plotly_subject_or_term_performance(df, dark_mode=dark_mode), use_container_width=True)
    with r1_c2:
        st.plotly_chart(plotly_grade_distribution(df, dark_mode=dark_mode), use_container_width=True)

    r2_c1, r2_c2 = st.columns(2)
    with r2_c1:
        st.plotly_chart(plotly_pass_vs_fail(df, dark_mode=dark_mode), use_container_width=True)
    with r2_c2:
        st.plotly_chart(plotly_attendance_vs_grade(df, dark_mode=dark_mode), use_container_width=True)

    r3_c1, r3_c2 = st.columns(2)
    with r3_c1:
        st.plotly_chart(plotly_study_time_distribution(df, dark_mode=dark_mode), use_container_width=True)
    with r3_c2:
        st.plotly_chart(plotly_grade_band_summary(df, dark_mode=dark_mode), use_container_width=True)

    r4_c1, r4_c2 = st.columns(2)
    with r4_c1:
        st.plotly_chart(plotly_performance_distribution(df, dark_mode=dark_mode), use_container_width=True)
    with r4_c2:
        st.plotly_chart(plotly_correlation_heatmap(df, dark_mode=dark_mode), use_container_width=True)


def page_sql_database(cleaned_df: pd.DataFrame) -> None:
    st.markdown('<div class="section-banner">SQL Database Management (student_academic_analytics)</div>', unsafe_allow_html=True)

    engine_mode = st.radio(
        "Database Execution Engine",
        ["Local SQLite Relational Mirror (Verified Working)", "MySQL Server Connection (External)"],
        horizontal=True,
    )

    if engine_mode.startswith("Local SQLite"):
        st.info(
            "MySQL Server is not installed in the current Windows environment, so live queries execute against the "
            "local SQLite relational mirror (`database/student_academic_analytics.db`) using the exact normalized schema "
            "(`Students`, `Academic_Records`, `Attendance`). The full MySQL 8.x script is available at `database/student_database.sql`."
        )
        if st.button("Re-Sync SQLite Database From Cleaned Dataset"):
            counts = sync_sqlite_database(cleaned_df, SQLITE_DB_PATH)
            st.success(f"Synced tables: {counts}")
    else:
        mc1, mc2, mc3, mc4 = st.columns(4)
        mysql_host = mc1.text_input("MySQL Host", "localhost")
        mysql_port = mc2.number_input("Port", value=3306, step=1)
        mysql_user = mc3.text_input("Username", "root")
        mysql_pass = mc4.text_input("Password", type="password")

        b_test, b_deploy = st.columns(2)
        if b_test.button("Test MySQL Connection"):
            ok, msg = test_mysql_connection(mysql_host, int(mysql_port), mysql_user, mysql_pass)
            (st.success if ok else st.warning)(msg)
        if b_deploy.button("Run student_database.sql & Sync Data to MySQL"):
            ok, msg = deploy_and_sync_mysql(
                cleaned_df, SQL_SCRIPT_PATH, mysql_host, int(mysql_port), mysql_user, mysql_pass
            )
            (st.success if ok else st.error)(msg)

    st.markdown('<div class="section-banner">Interactive Analytical SQL Query Runner</div>', unsafe_allow_html=True)
    preset_name = st.selectbox("Choose Preset Analytical Query", list(PRESET_SQL_QUERIES.keys()))
    sql_input = st.text_area("SQL Statement (SELECT / INSERT / UPDATE / DELETE)", value=PRESET_SQL_QUERIES[preset_name], height=180)

    if st.button("Execute SQL Query", type="primary"):
        try:
            if engine_mode.startswith("Local SQLite"):
                res_df, status_msg = run_sqlite_query(SQLITE_DB_PATH, sql_input)
            else:
                res_df, status_msg = run_mysql_query(
                    sql_input, mysql_host, int(mysql_port), mysql_user, mysql_pass
                )
            st.success(status_msg)
            if res_df is not None:
                st.dataframe(res_df, use_container_width=True)
        except Exception as exc:
            st.error(f"SQL execution error: {exc}")

    if engine_mode.startswith("Local SQLite"):
        st.markdown('<div class="section-banner">Interactive CRUD Operations (Students / Academic_Records / Attendance)</div>', unsafe_allow_html=True)
        tab_ins, tab_upd, tab_del = st.tabs(["INSERT Student", "UPDATE Grade & Absences", "DELETE Student"])
        with tab_ins:
            ic1, ic2, ic3, ic4 = st.columns(4)
            new_id = ic1.text_input("Student_ID", value="STU-999")
            new_gender = ic2.selectbox("Gender", ["F", "M"])
            new_age = ic3.number_input("Age", 15, 25, 18)
            new_study = ic4.selectbox("Study_Time", [1, 2, 3, 4], index=2)
            ic5, ic6, ic7, ic8 = st.columns(4)
            new_fail = ic5.number_input("Previous_Failures", 0, 4, 0)
            new_abs = ic6.number_input("Absences", 0, 100, 2)
            new_g1 = ic7.number_input("G1", 0, 20, 14)
            new_g3 = ic8.number_input("G3 (Final Grade)", 0, 20, 15)
            if st.button("Insert Into Relational DB"):
                try:
                    msg = crud_insert_student_sqlite(
                        SQLITE_DB_PATH, new_id, new_gender, int(new_age),
                        int(new_study), int(new_fail), int(new_abs), int(new_g1), int(new_g1), int(new_g3)
                    )
                    st.success(msg)
                except Exception as exc:
                    st.error(f"Insert error: {exc}")

        with tab_upd:
            uc1, uc2, uc3 = st.columns(3)
            upd_id = uc1.text_input("Target Student_ID", value="STU-999", key="upd_id")
            upd_g3 = uc2.number_input("New G3", 0, 20, 17, key="upd_g3")
            upd_abs = uc3.number_input("New Absences", 0, 100, 1, key="upd_abs")
            if st.button("Update Record"):
                try:
                    st.success(crud_update_grade_sqlite(SQLITE_DB_PATH, upd_id, int(upd_g3), int(upd_abs)))
                except Exception as exc:
                    st.error(f"Update error: {exc}")

        with tab_del:
            del_id = st.text_input("Student_ID to Delete", value="STU-999", key="del_id")
            if st.button("Delete Student (Cascade)"):
                try:
                    st.success(crud_delete_student_sqlite(SQLITE_DB_PATH, del_id))
                except Exception as exc:
                    st.error(f"Delete error: {exc}")

    with st.expander("View Complete MySQL Script (database/student_database.sql)"):
        sql_text = SQL_SCRIPT_PATH.read_text(encoding="utf-8") if SQL_SCRIPT_PATH.exists() else ""
        st.code(sql_text, language="sql")
        st.download_button(
            "Download student_database.sql",
            data=sql_text.encode("utf-8"),
            file_name="student_database.sql",
            mime="text/sql",
        )


def page_excel_reports(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> None:
    st.markdown('<div class="section-banner">Excel Analytics & Report Generation</div>', unsafe_allow_html=True)
    st.write(
        "Generates a multi-sheet Microsoft Excel workbook (`excel/student_analysis.xlsx`) containing "
        "live Excel formulas (`AVERAGE`, `COUNTIF`, `SUMIF`, `IF`, `MAX`, `MIN`, `MEDIAN`, `STDEV.S`), "
        "Conditional Formatting, an official Excel Table for PivotTables, and native editable Excel BarCharts."
    )
    st.info(
        "Note: The student's original graph photograph (`assets/original_three_graphs.jpg`) is preserved separately "
        "and is not claimed to be an editable Excel chart inside the workbook."
    )

    if st.button("Regenerate Excel Workbook From Active Dataset", type="primary"):
        generate_excel_workbook(raw_df, cleaned_df, EXCEL_PATH)
        st.success(f"Generated Excel workbook successfully at {EXCEL_PATH.name}.")

    if EXCEL_PATH.exists():
        c_dl1, c_dl2 = st.columns(2)
        c_dl1.download_button(
            "Download Excel Workbook (student_analysis.xlsx)",
            data=EXCEL_PATH.read_bytes(),
            file_name="student_analysis.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        if TABLEAU_CSV_PATH.exists():
            c_dl2.download_button(
                "Download Tableau Export (tableau_data.csv)",
                data=TABLEAU_CSV_PATH.read_bytes(),
                file_name="tableau_data.csv",
                mime="text/csv",
                use_container_width=True,
            )

    st.markdown("**Workbook Sheets & Automated Capabilities**")
    sheets_info = pd.DataFrame(
        [
            {"Sheet": "Academic_Summary", "Contents": "KPI block + Study Time, Past Failures & Absences formula tables + 3 native BarCharts"},
            {"Sheet": "Raw_Student_Data", "Contents": f"Raw imported student dataset ({len(raw_df)} rows)"},
            {"Sheet": "Cleaned_Dataset", "Contents": "Cleaned dataset with dynamic IF/AVERAGE formulas & Conditional Formatting"},
            {"Sheet": "Statistical_Summary", "Contents": "AVERAGE, MEDIAN, STDEV.S, MIN, MAX & Grade Band COUNTIF summary"},
            {"Sheet": "Pivot_Table_Ready", "Contents": "Official Excel Table (StudentPerformanceTable) ready for one-click PivotTables"},
            {"Sheet": "Original_Reference_Note", "Contents": "Provenance statement preserving assets/original_three_graphs.jpg separately"},
        ]
    )
    st.table(sheets_info)


def page_project_info() -> None:
    st.markdown('<div class="section-banner">Project Information & Industrial Training Overview</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Project Overview**")
        st.write(
            "The **Student Academic Performance Analysis & Visualization System** demonstrates end-to-end "
            "Data Analytics workflows across Python (Pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit), "
            "SQL (MySQL schema + live SQLite mirror), Microsoft Excel (formulas, conditional formatting, Pivot-ready tables, charts), "
            "and Tableau-ready exports."
        )
        st.markdown("**Dataset Source & Transparency**")
        st.json(DATASET_SOURCE_METADATA)
    with c2:
        st.markdown("**Technical Architecture & Folder Structure**")
        st.code(
            """Student-Academic-Analytics/
├── app.py
├── requirements.txt
├── README.md
├── assets/original_three_graphs.jpg   # Preserved original artifact
├── dataset/
│   ├── raw_data.csv
│   └── cleaned_data.csv
├── python/
│   ├── dataset_loader.py
│   ├── data_cleaning.py
│   ├── data_analysis.py
│   ├── visualization.py
│   ├── database_manager.py
│   └── excel_report.py
├── database/
│   ├── student_database.sql
│   └── student_academic_analytics.db
├── excel/student_analysis.xlsx
├── dashboard/tableau_data.csv
├── reports/analytical_summary.md
└── screenshots/""",
            language="text",
        )

    if SUMMARY_MD_PATH.exists():
        with st.expander("Preview Analytical Summary Report (reports/analytical_summary.md)"):
            st.markdown(SUMMARY_MD_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Main Application Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    _bootstrap_initial_state()
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "bright"

    dark_mode = st.session_state["theme_mode"] == "dark"
    _inject_theme_css(dark_mode)

    hdr_col, btn_col = st.columns([11.2, 0.8], vertical_alignment="center")
    with hdr_col:
        st.markdown(
            """
            <div class="main-header">
                <h1>Student Academic Performance Analysis &amp; Visualization System</h1>
                <p>Industrial Training Data Analytics Suite | Python &bull; SQL &bull; Excel &bull; Interactive BI Dashboard</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with btn_col:
        toggle_icon = "☀️" if dark_mode else "🌙"
        toggle_help = "Switch to Bright theme" if dark_mode else "Switch to Dark theme"
        if st.button(toggle_icon, key="theme_toggle_btn", help=toggle_help):
            st.session_state["theme_mode"] = "bright" if dark_mode else "dark"
            st.rerun()

    st.sidebar.markdown("## Navigation")
    nav_pages = [
        "Dashboard",
        "Student Records",
        "Data Cleaning",
        "Statistical Analysis",
        "Visualizations",
        "SQL Database",
        "Excel Reports",
        "Project Information",
    ]
    selected_page = st.sidebar.radio("Go to Module", nav_pages)

    raw_df = st.session_state["raw_df"]
    cleaned_df = st.session_state["cleaned_df"]
    filtered_df = _apply_sidebar_filters(cleaned_df)

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Showing **{len(filtered_df)}** of **{len(cleaned_df)}** student records")

    if selected_page == "Dashboard":
        page_dashboard(filtered_df, dark_mode=dark_mode)
    elif selected_page == "Student Records":
        page_student_records(cleaned_df, filtered_df)
    elif selected_page == "Data Cleaning":
        page_data_cleaning(raw_df, cleaned_df)
    elif selected_page == "Statistical Analysis":
        page_statistical_analysis(filtered_df, dark_mode=dark_mode)
    elif selected_page == "Visualizations":
        page_visualizations(filtered_df, dark_mode=dark_mode)
    elif selected_page == "SQL Database":
        page_sql_database(cleaned_df)
    elif selected_page == "Excel Reports":
        page_excel_reports(raw_df, cleaned_df)
    elif selected_page == "Project Information":
        page_project_info()


if __name__ == "__main__":
    main()
