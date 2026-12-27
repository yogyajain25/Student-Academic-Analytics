"""
Data Cleaning & Transformation Module (Module 3)
------------------------------------------------
Performs missing value detection, duplicate detection, data type validation,
invalid/out-of-range detection, IQR outlier flagging, data transformation, and
clean dataset export using Pandas and NumPy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from python.dataset_loader import normalize_schema

NUMERIC_RULES: Dict[str, Tuple[float, float, bool]] = {
    # col: (min_valid, max_valid, is_int)
    "Age": (10, 35, True),
    "Study_Time": (1, 4, True),
    "Previous_Failures": (0, 10, True),
    "Absences": (0, 365, True),
    "G1": (0, 20, True),
    "G2": (0, 20, True),
    "G3": (0, 20, True),
    "Internal_Marks": (0, 100, False),
}

STUDY_TIME_LABELS = {
    1: "1 (< 2 hrs/wk)",
    2: "2 (2-5 hrs/wk)",
    3: "3 (5-10 hrs/wk)",
    4: "4 (> 10 hrs/wk)",
}

ABSENCE_BINS = [-1, 4, 9, 14, 19, 24, 29, 34, 39, 44, 10_000]
ABSENCE_LABELS = [
    "0-4",
    "5-9",
    "10-14",
    "15-19",
    "20-24",
    "25-29",
    "30-34",
    "35-39",
    "40-44",
    "45+",
]


@dataclass
class CleaningReport:
    """Structured audit report capturing pre-cleaning and post-cleaning diagnostics."""

    raw_rows: int
    raw_cols: int
    cleaned_rows: int
    cleaned_cols: int
    missing_by_column: Dict[str, int] = field(default_factory=dict)
    total_missing_cells: int = 0
    imputed_cells: int = 0
    exact_duplicate_rows: int = 0
    duplicate_student_ids: int = 0
    dtype_issues: Dict[str, int] = field(default_factory=dict)
    invalid_values: Dict[str, int] = field(default_factory=dict)
    outliers_detected: Dict[str, int] = field(default_factory=dict)
    zero_final_grades: int = 0
    actions_taken: List[str] = field(default_factory=list)
    column_dtypes_after: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "raw_rows": self.raw_rows,
            "raw_cols": self.raw_cols,
            "cleaned_rows": self.cleaned_rows,
            "cleaned_cols": self.cleaned_cols,
            "missing_by_column": self.missing_by_column,
            "total_missing_cells": self.total_missing_cells,
            "imputed_cells": self.imputed_cells,
            "exact_duplicate_rows": self.exact_duplicate_rows,
            "duplicate_student_ids": self.duplicate_student_ids,
            "dtype_issues": self.dtype_issues,
            "invalid_values": self.invalid_values,
            "outliers_detected": self.outliers_detected,
            "zero_final_grades": self.zero_final_grades,
            "actions_taken": self.actions_taken,
            "column_dtypes_after": self.column_dtypes_after,
        }


def detect_iqr_outliers(series: pd.Series) -> pd.Series:
    """Return boolean mask of IQR outliers (1.5 * IQR rule)."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty:
        return pd.Series(False, index=series.index)
    q1 = clean.quantile(0.25)
    q3 = clean.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return pd.Series(False, index=series.index)
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    numeric_s = pd.to_numeric(series, errors="coerce")
    return (numeric_s < lower) | (numeric_s > upper)


def assign_grade_band(score: float) -> str:
    """Map 0-20 Portuguese grade scale into readable performance bands."""
    if pd.isna(score):
        return "Unknown"
    if score >= 16:
        return "Excellent (16-20)"
    if score >= 12:
        return "Good (12-15)"
    if score >= 10:
        return "Pass (10-11)"
    if score >= 1:
        return "Needs Improvement (1-9)"
    return "Zero Grade (0)"


def clean_student_dataframe(
    raw_df: pd.DataFrame,
    pass_threshold: float = 10.0,
    drop_duplicates: bool = True,
    impute_missing: bool = True,
    clip_invalid_ranges: bool = True,
) -> Tuple[pd.DataFrame, CleaningReport]:
    """
    Validate, clean, and enrich a student dataset using Pandas and NumPy.

    Does NOT fabricate missing personal identity columns such as Student_Name
    or Internal_Marks if those columns are absent from the source dataset.
    """
    df = normalize_schema(raw_df)
    raw_rows, raw_cols = df.shape
    actions: List[str] = []

    # 1. Missing values inspection
    missing_counts = {
        col: int(cnt) for col, cnt in df.isna().sum().items() if int(cnt) > 0
    }
    total_missing = int(df.isna().sum().sum())
    if total_missing == 0:
        actions.append("Verified 0 missing values across all columns.")
    else:
        actions.append(
            f"Detected {total_missing} missing cell(s) across {len(missing_counts)} column(s)."
        )

    # 2. Duplicate detection
    exact_dupes = int(df.duplicated().sum())
    id_dupes = (
        int(df["Student_ID"].duplicated().sum()) if "Student_ID" in df.columns else 0
    )
    if drop_duplicates and exact_dupes > 0:
        df = df.drop_duplicates().reset_index(drop=True)
        actions.append(f"Removed {exact_dupes} exact duplicate row(s).")
    elif exact_dupes == 0:
        actions.append("Verified 0 exact duplicate rows.")

    if drop_duplicates and id_dupes > 0 and "Student_ID" in df.columns:
        before = len(df)
        df = df.drop_duplicates(subset=["Student_ID"], keep="first").reset_index(
            drop=True
        )
        removed_ids = before - len(df)
        if removed_ids > 0:
            actions.append(
                f"Deduplicated {removed_ids} record(s) sharing duplicate Student_ID values."
            )

    # 3. Data type validation and numeric coercion
    dtype_issues: Dict[str, int] = {}
    invalid_values: Dict[str, int] = {}
    imputed_cells = 0

    for col, (min_v, max_v, is_int) in NUMERIC_RULES.items():
        if col not in df.columns:
            continue

        orig_non_null = df[col].notna()
        coerced = pd.to_numeric(df[col], errors="coerce")
        bad_types = int((orig_non_null & coerced.isna()).sum())
        if bad_types > 0:
            dtype_issues[col] = bad_types
            actions.append(
                f"Coerced {bad_types} non-numeric value(s) in '{col}' to NaN for cleaning."
            )

        out_of_range = (coerced < min_v) | (coerced > max_v)
        bad_range_cnt = int(out_of_range.fillna(False).sum())
        if bad_range_cnt > 0:
            invalid_values[col] = bad_range_cnt
            if clip_invalid_ranges:
                coerced = coerced.clip(lower=min_v, upper=max_v)
                actions.append(
                    f"Clipped {bad_range_cnt} out-of-range value(s) in '{col}' to [{min_v}, {max_v}]."
                )
            else:
                coerced = coerced.mask(out_of_range, np.nan)
                actions.append(
                    f"Marked {bad_range_cnt} out-of-range value(s) in '{col}' as NaN."
                )

        if impute_missing and coerced.isna().any():
            na_count = int(coerced.isna().sum())
            fill_val = coerced.median()
            if pd.isna(fill_val):
                fill_val = min_v
            if is_int:
                fill_val = round(float(fill_val))
            coerced = coerced.fillna(fill_val)
            imputed_cells += na_count
            actions.append(
                f"Imputed {na_count} missing/coerced value(s) in '{col}' with median ({fill_val})."
            )

        if is_int and not coerced.isna().any():
            df[col] = np.rint(coerced).astype("int64")
        else:
            df[col] = coerced

    # Clean string / categorical columns (strip whitespace, impute missing with mode if needed)
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()
        if col == "Gender":
            # Standardize common gender labels cleanly if present
            gender_map = {"f": "F", "female": "F", "m": "M", "male": "M"}
            lower_s = df[col].str.lower()
            mapped = lower_s.map(gender_map)
            df[col] = mapped.where(mapped.notna(), df[col])
        if impute_missing and df[col].isna().any() and col not in {"Student_Name"}:
            na_count = int(df[col].isna().sum())
            modes = df[col].mode(dropna=True)
            fill_str = str(modes.iloc[0]) if not modes.empty else "Unknown"
            df[col] = df[col].fillna(fill_str)
            imputed_cells += na_count
            actions.append(
                f"Imputed {na_count} missing categorical value(s) in '{col}' with mode ('{fill_str}')."
            )

    # 4. Outlier inspection (retained transparently with flag)
    outliers_detected: Dict[str, int] = {}
    for col in ["Absences", "G1", "G2", "G3"]:
        if col in df.columns:
            mask = detect_iqr_outliers(df[col])
            cnt = int(mask.sum())
            if cnt > 0:
                outliers_detected[col] = cnt

    if "Absences" in df.columns:
        abs_outliers = detect_iqr_outliers(df["Absences"])
        df["Absence_Outlier_Flag"] = np.where(abs_outliers, "High Absence Outlier", "Normal")
        if int(abs_outliers.sum()) > 0:
            actions.append(
                f"Flagged {int(abs_outliers.sum())} IQR absence outlier(s) while preserving records."
            )

    zero_g3 = int((df["G3"] == 0).sum()) if "G3" in df.columns else 0
    if zero_g3 > 0:
        actions.append(
            f"Retained {zero_g3} record(s) with G3 = 0 (valid minimum grade on 0-20 scale, representing zero final score/non-completion)."
        )

    # 5. Feature engineering / Data transformation
    if "Study_Time" in df.columns:
        df["Study_Time_Label"] = (
            df["Study_Time"]
            .map(STUDY_TIME_LABELS)
            .fillna(df["Study_Time"].astype(str))
        )

    if "Absences" in df.columns:
        df["Absence_Bucket"] = pd.cut(
            df["Absences"],
            bins=ABSENCE_BINS,
            labels=ABSENCE_LABELS,
            right=True,
        ).astype(str)
        df["Attendance_Tier"] = np.select(
            [
                df["Absences"] <= 4,
                df["Absences"].between(5, 14),
                df["Absences"] >= 15,
            ],
            [
                "Regular (0-4 absences)",
                "Moderate (5-14 absences)",
                "Chronic Risk (15+ absences)",
            ],
            default="Unknown",
        )

    if {"G1", "G2"}.issubset(df.columns):
        df["G1_G2_Avg"] = ((df["G1"] + df["G2"]) / 2.0).round(2)

    if {"G1", "G3"}.issubset(df.columns):
        df["Grade_Progression"] = df["G3"] - df["G1"]

    if "G3" in df.columns:
        df["Pass_Status"] = np.where(df["G3"] >= pass_threshold, "Pass", "Fail")
        df["Grade_Band"] = df["G3"].apply(assign_grade_band)

    if {"G3", "Previous_Failures", "Absences"}.issubset(df.columns):
        df["Academic_Support_Needed"] = np.where(
            (df["G3"] < pass_threshold)
            | (df["Previous_Failures"] >= 2)
            | (df["Absences"] >= 15),
            "Yes",
            "No",
        )

    actions.append(
        "Engineered derived analytical columns: Study_Time_Label, Absence_Bucket, "
        "Attendance_Tier, G1_G2_Avg, Grade_Progression, Pass_Status, Grade_Band, Academic_Support_Needed."
    )

    report = CleaningReport(
        raw_rows=raw_rows,
        raw_cols=raw_cols,
        cleaned_rows=len(df),
        cleaned_cols=len(df.columns),
        missing_by_column=missing_counts,
        total_missing_cells=total_missing,
        imputed_cells=imputed_cells,
        exact_duplicate_rows=exact_dupes,
        duplicate_student_ids=id_dupes,
        dtype_issues=dtype_issues,
        invalid_values=invalid_values,
        outliers_detected=outliers_detected,
        zero_final_grades=zero_g3,
        actions_taken=actions,
        column_dtypes_after={c: str(t) for c, t in df.dtypes.items()},
    )
    return df, report


def export_cleaned_and_tableau_datasets(
    cleaned_df: pd.DataFrame,
    cleaned_csv_path: Path,
    tableau_csv_path: Optional[Path] = None,
) -> Tuple[Path, Optional[Path]]:
    """Persist cleaned_data.csv and Tableau-compatible dataset."""
    cleaned_csv_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(cleaned_csv_path, index=False)

    if tableau_csv_path is not None:
        tableau_csv_path.parent.mkdir(parents=True, exist_ok=True)
        tableau_df = cleaned_df.copy()
        # Add Tableau-friendly numeric pass flag and clear dimension labels
        if "Pass_Status" in tableau_df.columns:
            tableau_df["Is_Pass_Numeric"] = np.where(
                tableau_df["Pass_Status"] == "Pass", 1, 0
            )
        if "Academic_Support_Needed" in tableau_df.columns:
            tableau_df["Needs_Support_Numeric"] = np.where(
                tableau_df["Academic_Support_Needed"] == "Yes", 1, 0
            )
        tableau_df.to_csv(tableau_csv_path, index=False)

    return cleaned_csv_path, tableau_csv_path
