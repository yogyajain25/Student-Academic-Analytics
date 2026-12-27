"""
Dataset Loading & Schema Normalization Module
---------------------------------------------
Loads the documented UCI Student Performance dataset (Mathematics - student-mat.csv)
or user-uploaded CSV/Excel datasets and normalizes column names without fabricating
missing personal details (such as Student_Name or Internal_Marks).
"""

from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd

UCI_STUDENT_ZIP_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00320/student.zip"
)

DATASET_SOURCE_METADATA = {
    "name": "UCI Machine Learning Repository — Student Performance Dataset (Mathematics)",
    "authors": "Paulo Cortez and Alice Silva (2008), University of Minho, Portugal",
    "url": "https://archive.ics.uci.edu/dataset/320/student+performance",
    "file": "student-mat.csv",
    "records": 395,
    "grade_scale": "0 to 20 (Portuguese secondary education scale; Pass threshold >= 10)",
    "study_time_scale": {
        1: "< 2 hours/week",
        2: "2 to 5 hours/week",
        3: "5 to 10 hours/week",
        4: "> 10 hours/week",
    },
    "notes": (
        "Publicly available academic dataset. Matches the underlying values shown in "
        "assets/original_three_graphs.jpg. Student_Name and separate Internal_Marks are "
        "not part of the anonymized UCI dataset and are intentionally left unavailable."
    ),
}

# Mapping from common raw/UCI/custom column names to canonical schema names
COLUMN_ALIASES = {
    "student_id": "Student_ID",
    "studentid": "Student_ID",
    "id": "Student_ID",
    "roll_no": "Student_ID",
    "rollno": "Student_ID",
    "student_name": "Student_Name",
    "studentname": "Student_Name",
    "name": "Student_Name",
    "sex": "Gender",
    "gender": "Gender",
    "age": "Age",
    "studytime": "Study_Time",
    "study_time": "Study_Time",
    "failures": "Previous_Failures",
    "previous_failures": "Previous_Failures",
    "past_failures": "Previous_Failures",
    "absences": "Absences",
    "internal_marks": "Internal_Marks",
    "internalmarks": "Internal_Marks",
    "g1": "G1",
    "g2": "G2",
    "g3": "G3",
    "final_grade": "G3",
    "subject": "Subject",
    "course": "Subject",
    "school": "School",
    "address": "Address_Type",
    "famsize": "Family_Size",
    "pstatus": "Parent_Status",
    "medu": "Mother_Edu",
    "fedu": "Father_Edu",
    "mjob": "Mother_Job",
    "fjob": "Father_Job",
    "reason": "School_Choice_Reason",
    "guardian": "Guardian",
    "traveltime": "Travel_Time",
    "schoolsup": "School_Support",
    "famsup": "Family_Support",
    "paid": "Extra_Paid_Classes",
    "activities": "Extracurricular_Activities",
    "nursery": "Nursery_Attended",
    "higher": "Higher_Education_Goal",
    "internet": "Internet_Access",
    "romantic": "Romantic_Relationship",
    "famrel": "Family_Relationship",
    "freetime": "Free_Time",
    "goout": "Going_Out",
    "dalc": "Weekday_Alcohol",
    "walc": "Weekend_Alcohol",
    "health": "Health_Status",
}

REQUIRED_ANALYTICS_COLUMNS = [
    "Student_ID",
    "Study_Time",
    "Previous_Failures",
    "Absences",
    "G1",
    "G2",
    "G3",
]


def download_uci_datasets(dataset_dir: Path) -> Tuple[Path, Path]:
    """Download UCI student-mat.csv and save standardized raw_data.csv (plus reference student-por.csv)."""
    dataset_dir.mkdir(parents=True, exist_ok=True)
    raw_csv_path = dataset_dir / "raw_data.csv"
    por_csv_path = dataset_dir / "uci_student_por_reference.csv"

    req = urllib.request.Request(
        UCI_STUDENT_ZIP_URL, headers={"User-Agent": "Student-Academic-Analytics/1.0"}
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        zip_bytes = resp.read()

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        mat_df = pd.read_csv(zf.open("student-mat.csv"), sep=";")
        por_df = pd.read_csv(zf.open("student-por.csv"), sep=";")

    mat_std = normalize_schema(mat_df, default_subject="Mathematics")
    por_std = normalize_schema(
        por_df, default_subject="Portuguese", id_prefix="POR"
    )

    mat_std.to_csv(raw_csv_path, index=False)
    por_std.to_csv(por_csv_path, index=False)
    return raw_csv_path, por_csv_path


def normalize_schema(
    df: pd.DataFrame,
    default_subject: Optional[str] = None,
    id_prefix: str = "STU",
) -> pd.DataFrame:
    """Standardize column names while strictly avoiding fabrication of missing personal details."""
    normalized = df.copy()
    rename_map = {}
    for col in normalized.columns:
        key = str(col).strip().lower().replace(" ", "_")
        if key in COLUMN_ALIASES:
            target = COLUMN_ALIASES[key]
            # Avoid colliding if target already exists
            if target not in normalized.columns or target == col:
                rename_map[col] = target

    normalized = normalized.rename(columns=rename_map)

    if "Student_ID" not in normalized.columns:
        pad = max(3, len(str(len(normalized))))
        normalized.insert(
            0,
            "Student_ID",
            [f"{id_prefix}-{i:0{pad}d}" for i in range(1, len(normalized) + 1)],
        )

    if "Subject" not in normalized.columns and default_subject:
        normalized["Subject"] = default_subject

    # Order core columns cleanly first, preserving all additional columns
    preferred_order = [
        "Student_ID",
        "Student_Name",
        "Gender",
        "Age",
        "Subject",
        "Study_Time",
        "Previous_Failures",
        "Absences",
        "Internal_Marks",
        "G1",
        "G2",
        "G3",
    ]
    front = [c for c in preferred_order if c in normalized.columns]
    rest = [c for c in normalized.columns if c not in front]
    return normalized[front + rest]


def load_uploaded_file(uploaded_file) -> pd.DataFrame:
    """Read an uploaded CSV or Excel file (supports comma or semicolon separated CSVs)."""
    filename = getattr(uploaded_file, "name", "uploaded.csv").lower()
    if filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
    else:
        raw_bytes = uploaded_file.read()
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        text = raw_bytes.decode("utf-8", errors="replace")
        first_line = text.splitlines()[0] if text.splitlines() else ""
        sep = ";" if first_line.count(";") > first_line.count(",") else ","
        df = pd.read_csv(io.StringIO(text), sep=sep)
    return normalize_schema(df)


def load_local_csv(path: Path) -> pd.DataFrame:
    """Load a local CSV file (auto-detecting comma vs semicolon delimiter) and normalize schema."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        first_line = f.readline()
    sep = ";" if first_line.count(";") > first_line.count(",") else ","
    df = pd.read_csv(path, sep=sep)
    return normalize_schema(df)
