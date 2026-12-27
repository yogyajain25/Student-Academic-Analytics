"""
Excel Analytics Report Generator (Module 8)
-------------------------------------------
Builds a multi-sheet Microsoft Excel workbook ('excel/student_analysis.xlsx')
featuring dynamic Excel formulas (AVERAGE, COUNTIF, SUMIF, IF, MAX, MIN, MEDIAN,
STDEV.S), Conditional Formatting, an official Excel Table ready for PivotTables,
and native editable horizontal BarCharts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from python.data_cleaning import ABSENCE_LABELS

NAVY_HEX = "1B365D"
HEADER_TEXT_HEX = "FFFFFF"
LIGHT_BG_HEX = "F4F7FA"
BORDER_HEX = "CBD5E0"

FILL_NAVY = PatternFill("solid", fgColor=NAVY_HEX)
FILL_SUBHEADER = PatternFill("solid", fgColor="E2E8F0")
FILL_ZEBRA = PatternFill("solid", fgColor="F8FAFC")
FILL_PASS = PatternFill("solid", fgColor="DCFCE7")
FILL_FAIL = PatternFill("solid", fgColor="FEE2E2")
FILL_WARN = PatternFill("solid", fgColor="FEF3C7")

FONT_TITLE = Font(name="Calibri", size=15, bold=True, color=NAVY_HEX)
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="4A5568")
FONT_SECTION = Font(name="Calibri", size=12, bold=True, color=NAVY_HEX)
FONT_HEADER = Font(name="Calibri", size=11, bold=True, color=HEADER_TEXT_HEX)
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1A202C")
FONT_BODY = Font(name="Calibri", size=10, color="1A202C")

THIN_SIDE = Side(border_style="thin", color=BORDER_HEX)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def _style_header_row(ws, row_idx: int, num_cols: int) -> None:
    ws.row_dimensions[row_idx].height = 24
    for col_idx in range(1, num_cols + 1):
        cell = ws.cell(row=row_idx, column=col_idx)
        cell.fill = FILL_NAVY
        cell.font = FONT_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def _auto_fit_columns(ws, max_width: int = 28, min_width: int = 11) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col[:120]:
            val = "" if cell.value is None else str(cell.value)
            if val.startswith("="):
                val = "12345.67"
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = max(min_width, min(max_width, max_len + 4))


def _write_dataframe_sheet(ws, df: pd.DataFrame, freeze_cell: str = "A2") -> Dict[str, str]:
    """Write a DataFrame starting at row 1 and return {col_name: col_letter} mapping."""
    headers = list(df.columns)
    ws.append(headers)
    _style_header_row(ws, 1, len(headers))

    for row_vals in df.itertuples(index=False, name=None):
        clean_vals = [None if pd.isna(v) else v for v in row_vals]
        ws.append(clean_vals)

    for r in range(2, len(df) + 2):
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if r % 2 == 1:
                cell.fill = FILL_ZEBRA

    ws.freeze_panes = freeze_cell
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(df) + 1}"
    _auto_fit_columns(ws)
    return {name: get_column_letter(idx + 1) for idx, name in enumerate(headers)}


def _add_horizontal_bar_chart(
    ws,
    title: str,
    cat_col: int,
    val_col: int,
    min_row: int,
    max_row: int,
    anchor: str,
    bar_hex: str,
    x_title: str = "Average Final Grade (G3)",
) -> None:
    chart = BarChart()
    chart.type = "bar"
    chart.style = 10
    chart.title = title
    chart.legend = None
    chart.x_axis.title = None
    chart.y_axis.title = x_title
    chart.width = 14.5
    chart.height = 8.2

    data_ref = Reference(ws, min_col=val_col, min_row=min_row - 1, max_row=max_row)
    cats_ref = Reference(ws, min_col=cat_col, min_row=min_row, max_row=max_row)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)

    if chart.series:
        series = chart.series[0]
        series.graphicalProperties.solidFill = bar_hex
        series.graphicalProperties.line.solidFill = bar_hex

    ws.add_chart(chart, anchor)


def generate_excel_workbook(
    raw_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Create the complete Excel analytics workbook with formulas, formatting, and charts."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    # Keep Summary as first sheet; create data sheets cleanly
    ws_summary = wb.active
    ws_summary.title = "Academic_Summary"
    ws_raw = wb.create_sheet("Raw_Student_Data")
    ws_clean = wb.create_sheet("Cleaned_Dataset")
    ws_stats = wb.create_sheet("Statistical_Summary")
    ws_pivot = wb.create_sheet("Pivot_Table_Ready")
    ws_ref = wb.create_sheet("Original_Reference_Note")

    n_rows = len(cleaned_df)
    last_row = n_rows + 1

    # 1. Raw_Student_Data
    _write_dataframe_sheet(ws_raw, raw_df)

    # 2. Cleaned_Dataset (with dynamic Excel formulas for engineered columns!)
    col_map = _write_dataframe_sheet(ws_clean, cleaned_df)

    # Inject live Excel formulas into engineered columns when source columns exist
    g1_col = col_map.get("G1")
    g2_col = col_map.get("G2")
    g3_col = col_map.get("G3")
    fail_col = col_map.get("Previous_Failures")
    abs_col = col_map.get("Absences")
    study_col = col_map.get("Study_Time")
    abs_bucket_col = col_map.get("Absence_Bucket")
    pass_col = col_map.get("Pass_Status")
    band_col = col_map.get("Grade_Band")
    sup_col = col_map.get("Academic_Support_Needed")
    g12_col = col_map.get("G1_G2_Avg")
    prog_col = col_map.get("Grade_Progression")

    for r in range(2, last_row + 1):
        if g12_col and g1_col and g2_col:
            ws_clean[f"{g12_col}{r}"] = f"=AVERAGE({g1_col}{r},{g2_col}{r})"
            ws_clean[f"{g12_col}{r}"].number_format = "0.00"
        if prog_col and g3_col and g1_col:
            ws_clean[f"{prog_col}{r}"] = f"={g3_col}{r}-{g1_col}{r}"
        if pass_col and g3_col:
            ws_clean[f"{pass_col}{r}"] = f'=IF({g3_col}{r}>=10,"Pass","Fail")'
        if band_col and g3_col:
            ws_clean[f"{band_col}{r}"] = (
                f'=IF({g3_col}{r}>=16,"Excellent (16-20)",'
                f'IF({g3_col}{r}>=12,"Good (12-15)",'
                f'IF({g3_col}{r}>=10,"Pass (10-11)",'
                f'IF({g3_col}{r}>=1,"Needs Improvement (1-9)","Zero Grade (0)"))))'
            )
        if sup_col and g3_col and fail_col and abs_col:
            ws_clean[f"{sup_col}{r}"] = (
                f'=IF(OR({g3_col}{r}<10,{fail_col}{r}>=2,{abs_col}{r}>=15),"Yes","No")'
            )

    # Conditional formatting on Cleaned_Dataset
    if g3_col and n_rows > 0:
        ws_clean.conditional_formatting.add(
            f"{g3_col}2:{g3_col}{last_row}",
            ColorScaleRule(
                start_type="num", start_value=0, start_color="F8696B",
                mid_type="num", mid_value=10, mid_color="FFEB84",
                end_type="num", end_value=20, end_color="63BE7B",
            ),
        )
    if pass_col and n_rows > 0:
        ws_clean.conditional_formatting.add(
            f"{pass_col}2:{pass_col}{last_row}",
            CellIsRule(operator="equal", formula=['"Pass"'], fill=FILL_PASS, font=Font(bold=True, color="166534")),
        )
        ws_clean.conditional_formatting.add(
            f"{pass_col}2:{pass_col}{last_row}",
            CellIsRule(operator="equal", formula=['"Fail"'], fill=FILL_FAIL, font=Font(bold=True, color="991B1B")),
        )
    if sup_col and n_rows > 0:
        ws_clean.conditional_formatting.add(
            f"{sup_col}2:{sup_col}{last_row}",
            CellIsRule(operator="equal", formula=['"Yes"'], fill=FILL_WARN, font=Font(bold=True, color="92400E")),
        )
    if abs_col and n_rows > 0:
        ws_clean.conditional_formatting.add(
            f"{abs_col}2:{abs_col}{last_row}",
            CellIsRule(operator="greaterThanOrEqual", formula=["15"], fill=FILL_FAIL),
        )

    # 3. Pivot_Table_Ready (clean flat Excel Table)
    pivot_cols = [
        c
        for c in [
            "Student_ID",
            "Student_Name",
            "Gender",
            "Age",
            "Subject",
            "Study_Time",
            "Study_Time_Label",
            "Previous_Failures",
            "Absences",
            "Absence_Bucket",
            "Attendance_Tier",
            "Internal_Marks",
            "G1",
            "G2",
            "G3",
            "Pass_Status",
            "Grade_Band",
            "Academic_Support_Needed",
        ]
        if c in cleaned_df.columns
    ]
    pivot_df = cleaned_df[pivot_cols].copy()
    _write_dataframe_sheet(ws_pivot, pivot_df)
    if len(pivot_df) > 0:
        table_ref = f"A1:{get_column_letter(len(pivot_cols))}{len(pivot_df) + 1}"
        tab = Table(displayName="StudentPerformanceTable", ref=table_ref)
        tab.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        ws_pivot.add_table(tab)

    # 4. Statistical_Summary (formula-driven Mean, Median, StdDev, Min, Max + Grade Band counts)
    ws_stats["A1"] = "STATISTICAL SUMMARY (DYNAMIC EXCEL FORMULAS)"
    ws_stats["A1"].font = FONT_TITLE
    ws_stats["A2"] = "All metrics below calculate dynamically from the Cleaned_Dataset worksheet."
    ws_stats["A2"].font = FONT_SUBTITLE

    stat_headers = ["Numeric Variable", "Count", "Mean (AVERAGE)", "Median (MEDIAN)", "Std Dev (STDEV.S)", "Min (MIN)", "Max (MAX)"]
    ws_stats.append([])
    ws_stats.append(stat_headers)
    _style_header_row(ws_stats, 4, len(stat_headers))

    stat_vars = [c for c in ["Age", "Study_Time", "Previous_Failures", "Absences", "Internal_Marks", "G1", "G2", "G3"] if c in col_map]
    row_ptr = 5
    for var in stat_vars:
        cl = col_map[var]
        rng = f"Cleaned_Dataset!${cl}$2:${cl}${last_row}"
        ws_stats.cell(row=row_ptr, column=1, value=var).font = FONT_BOLD
        ws_stats.cell(row=row_ptr, column=2, value=f"=COUNT({rng})")
        ws_stats.cell(row=row_ptr, column=3, value=f"=AVERAGE({rng})").number_format = "0.00"
        ws_stats.cell(row=row_ptr, column=4, value=f"=MEDIAN({rng})").number_format = "0.00"
        ws_stats.cell(row=row_ptr, column=5, value=f"=STDEV.S({rng})").number_format = "0.00"
        ws_stats.cell(row=row_ptr, column=6, value=f"=MIN({rng})").number_format = "0.00"
        ws_stats.cell(row=row_ptr, column=7, value=f"=MAX({rng})").number_format = "0.00"
        for c in range(1, 8):
            ws_stats.cell(row=row_ptr, column=c).border = CELL_BORDER
        row_ptr += 1

    # Grade Band Breakdown on Statistical_Summary
    band_start = row_ptr + 2
    ws_stats.cell(row=band_start - 1, column=1, value="GRADE BAND DISTRIBUTION (COUNTIF)").font = FONT_SECTION
    band_headers = ["Grade Band", "Student Count", "Share (%)"]
    for idx, h in enumerate(band_headers, start=1):
        ws_stats.cell(row=band_start, column=idx, value=h)
    _style_header_row(ws_stats, band_start, 3)

    bands = [
        "Excellent (16-20)",
        "Good (12-15)",
        "Pass (10-11)",
        "Needs Improvement (1-9)",
        "Zero Grade (0)",
    ]
    b_row = band_start + 1
    for band in bands:
        ws_stats.cell(row=b_row, column=1, value=band).font = FONT_BODY
        if band_col:
            ws_stats.cell(
                row=b_row,
                column=2,
                value=f'=COUNTIF(Cleaned_Dataset!${band_col}$2:${band_col}${last_row},A{b_row})',
            )
            ws_stats.cell(
                row=b_row,
                column=3,
                value=f"=IF(SUM($B${band_start+1}:$B${band_start+len(bands)})>0,B{b_row}/SUM($B${band_start+1}:$B${band_start+len(bands)}),0)",
            ).number_format = "0.0%"
        for c in range(1, 4):
            ws_stats.cell(row=b_row, column=c).border = CELL_BORDER
        b_row += 1
    _auto_fit_columns(ws_stats, max_width=32)

    # 5. Academic_Summary (Executive KPIs + 3 Formula Tables + 3 Native Excel Horizontal Bar Charts)
    ws_summary["A1"] = "STUDENT ACADEMIC PERFORMANCE ANALYSIS SUMMARY"
    ws_summary["A1"].font = FONT_TITLE
    ws_summary["A2"] = (
        "All KPIs and category averages below use live Excel formulas (AVERAGE, COUNTIF, SUMIF, IF, MAX, MIN). "
        "Original training photograph is preserved separately in assets/original_three_graphs.jpg."
    )
    ws_summary["A2"].font = FONT_SUBTITLE

    ws_summary["A4"] = "KEY PERFORMANCE INDICATORS"
    ws_summary["A4"].font = FONT_SECTION
    ws_summary["A5"] = "KPI Metric"
    ws_summary["B5"] = "Value"
    ws_summary["C5"] = "Excel Formula Basis"
    _style_header_row(ws_summary, 5, 3)

    id_col = col_map["Student_ID"]
    kpi_rows = [
        ("Total Students", f"=COUNTA(Cleaned_Dataset!${id_col}$2:${id_col}${last_row})", "COUNTA", "0"),
        ("Average Final Grade (G3)", f"=AVERAGE(Cleaned_Dataset!${g3_col}$2:${g3_col}${last_row})" if g3_col else 0, "AVERAGE", "0.00"),
        ("Highest Final Grade (G3)", f"=MAX(Cleaned_Dataset!${g3_col}$2:${g3_col}${last_row})" if g3_col else 0, "MAX", "0"),
        ("Lowest Final Grade (G3)", f"=MIN(Cleaned_Dataset!${g3_col}$2:${g3_col}${last_row})" if g3_col else 0, "MIN", "0"),
        ("Passing Students (G3 >= 10)", f'=COUNTIF(Cleaned_Dataset!${pass_col}$2:${pass_col}${last_row},"Pass")' if pass_col else 0, "COUNTIF", "0"),
        ("Pass Percentage (%)", "=IF(B6>0,(B10/B6)*100,0)", "IF + Division", "0.00"),
        ("Average Absences", f"=AVERAGE(Cleaned_Dataset!${abs_col}$2:${abs_col}${last_row})" if abs_col else 0, "AVERAGE", "0.00"),
        ("Students Needing Support", f'=COUNTIF(Cleaned_Dataset!${sup_col}$2:${sup_col}${last_row},"Yes")' if sup_col else 0, "COUNTIF", "0"),
    ]
    for offset, (label, formula_val, basis, num_fmt) in enumerate(kpi_rows):
        r = 6 + offset
        ws_summary.cell(row=r, column=1, value=label).font = FONT_BOLD
        c_val = ws_summary.cell(row=r, column=2, value=formula_val)
        c_val.font = FONT_BOLD
        c_val.number_format = num_fmt
        ws_summary.cell(row=r, column=3, value=basis).font = FONT_SUBTITLE
        for c in range(1, 4):
            ws_summary.cell(row=r, column=c).border = CELL_BORDER

    # Table 1: Study Time Impact
    st_header_row = 16
    ws_summary.cell(row=st_header_row - 1, column=1, value="1. IMPACT OF STUDY TIME ON FINAL GRADE").font = FONT_SECTION
    for idx, h in enumerate(["Study Time", "Student Count", "Avg Final Grade"], start=1):
        ws_summary.cell(row=st_header_row, column=idx, value=h)
    _style_header_row(ws_summary, st_header_row, 3)

    study_levels = sorted(cleaned_df["Study_Time"].dropna().unique().tolist()) if "Study_Time" in cleaned_df.columns else [1, 2, 3, 4]
    for idx, lvl in enumerate(study_levels):
        r = st_header_row + 1 + idx
        ws_summary.cell(row=r, column=1, value=int(lvl)).font = FONT_BODY
        if study_col and g3_col:
            ws_summary.cell(row=r, column=2, value=f"=COUNTIF(Cleaned_Dataset!${study_col}$2:${study_col}${last_row},A{r})")
            ws_summary.cell(row=r, column=3, value=f"=IF(B{r}>0,SUMIF(Cleaned_Dataset!${study_col}$2:${study_col}${last_row},A{r},Cleaned_Dataset!${g3_col}$2:${g3_col}${last_row})/B{r},0)").number_format = "0.00"
        for c in range(1, 4):
            ws_summary.cell(row=r, column=c).border = CELL_BORDER
    st_max_row = st_header_row + len(study_levels)

    # Table 2: Past Failures Impact
    pf_header_row = st_max_row + 3
    ws_summary.cell(row=pf_header_row - 1, column=1, value="2. IMPACT OF PAST FAILURES ON FINAL GRADE").font = FONT_SECTION
    for idx, h in enumerate(["Previous Failures", "Student Count", "Avg Final Grade"], start=1):
        ws_summary.cell(row=pf_header_row, column=idx, value=h)
    _style_header_row(ws_summary, pf_header_row, 3)

    fail_levels = sorted(cleaned_df["Previous_Failures"].dropna().unique().tolist()) if "Previous_Failures" in cleaned_df.columns else [0, 1, 2, 3]
    for idx, fl in enumerate(fail_levels):
        r = pf_header_row + 1 + idx
        ws_summary.cell(row=r, column=1, value=int(fl)).font = FONT_BODY
        if fail_col and g3_col:
            ws_summary.cell(row=r, column=2, value=f"=COUNTIF(Cleaned_Dataset!${fail_col}$2:${fail_col}${last_row},A{r})")
            ws_summary.cell(row=r, column=3, value=f"=IF(B{r}>0,SUMIF(Cleaned_Dataset!${fail_col}$2:${fail_col}${last_row},A{r},Cleaned_Dataset!${g3_col}$2:${g3_col}${last_row})/B{r},0)").number_format = "0.00"
        for c in range(1, 4):
            ws_summary.cell(row=r, column=c).border = CELL_BORDER
    pf_max_row = pf_header_row + len(fail_levels)

    # Table 3: Student Absences Buckets Impact
    ab_header_row = pf_max_row + 3
    ws_summary.cell(row=ab_header_row - 1, column=1, value="3. AVERAGE FINAL GRADE BY STUDENT ABSENCES").font = FONT_SECTION
    for idx, h in enumerate(["Absence Interval", "Student Count", "Avg Final Grade"], start=1):
        ws_summary.cell(row=ab_header_row, column=idx, value=h)
    _style_header_row(ws_summary, ab_header_row, 3)

    present_buckets = [
        b for b in ABSENCE_LABELS
        if "Absence_Bucket" in cleaned_df.columns and (cleaned_df["Absence_Bucket"] == b).any()
    ]
    for idx, b_lbl in enumerate(present_buckets):
        r = ab_header_row + 1 + idx
        ws_summary.cell(row=r, column=1, value=b_lbl).font = FONT_BODY
        if abs_bucket_col and g3_col:
            ws_summary.cell(row=r, column=2, value=f"=COUNTIF(Cleaned_Dataset!${abs_bucket_col}$2:${abs_bucket_col}${last_row},A{r})")
            ws_summary.cell(row=r, column=3, value=f"=IF(B{r}>0,SUMIF(Cleaned_Dataset!${abs_bucket_col}$2:${abs_bucket_col}${last_row},A{r},Cleaned_Dataset!${g3_col}$2:${g3_col}${last_row})/B{r},0)").number_format = "0.00"
        for c in range(1, 4):
            ws_summary.cell(row=r, column=c).border = CELL_BORDER
    ab_max_row = ab_header_row + len(present_buckets)

    # Conditional formatting on Avg Final Grade cells in summary tables
    for rng in [
        f"C{st_header_row+1}:C{st_max_row}",
        f"C{pf_header_row+1}:C{pf_max_row}",
        f"C{ab_header_row+1}:C{ab_max_row}",
    ]:
        ws_summary.conditional_formatting.add(
            rng,
            ColorScaleRule(
                start_type="num", start_value=5, start_color="F8696B",
                mid_type="num", mid_value=10, mid_color="FFEB84",
                end_type="num", end_value=13, end_color="63BE7B",
            ),
        )

    # Embed 3 native editable Excel horizontal BarCharts on Academic_Summary
    if study_levels:
        _add_horizontal_bar_chart(
            ws_summary,
            "Impact of Study Time on Final Grade",
            cat_col=1, val_col=3,
            min_row=st_header_row + 1, max_row=st_max_row,
            anchor="E4", bar_hex="2B6CB0",
        )
    if fail_levels:
        _add_horizontal_bar_chart(
            ws_summary,
            "Impact of Past Failures on Final Grade",
            cat_col=1, val_col=3,
            min_row=pf_header_row + 1, max_row=pf_max_row,
            anchor="E19", bar_hex="D97706",
        )
    if present_buckets:
        _add_horizontal_bar_chart(
            ws_summary,
            "Average Final Grade by Student Absences",
            cat_col=1, val_col=3,
            min_row=ab_header_row + 1, max_row=ab_max_row,
            anchor="E34", bar_hex="4C8C3A",
        )

    ws_summary.column_dimensions["A"].width = 30
    ws_summary.column_dimensions["B"].width = 16
    ws_summary.column_dimensions["C"].width = 20

    # 6. Original_Reference_Note
    ws_ref["A1"] = "ORIGINAL STUDENT GRAPH PHOTOGRAPH PROVENANCE"
    ws_ref["A1"].font = FONT_TITLE
    notes = [
        "1. The student's original reference photograph containing three manually prepared Excel graphs is preserved unmodified at: assets/original_three_graphs.jpg.",
        "2. That photograph is an unedited original-work artifact and is NOT claimed to be an editable Excel chart inside this workbook.",
        "3. The native charts in the Academic_Summary worksheet are dynamically generated from the cleaned UCI Student Performance Mathematics dataset (student-mat.csv, n=395) using live Excel formulas.",
        "4. Matching reference insights: Study Time (blue), Past Failures (orange), and Student Absences (green).",
    ]
    for i, line in enumerate(notes, start=3):
        cell = ws_ref.cell(row=i, column=1, value=line)
        cell.font = FONT_BODY
    ws_ref.column_dimensions["A"].width = 115

    wb.save(output_path)
    return output_path
