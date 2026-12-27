"""
Database Management Module (Module 7)
--------------------------------------
Supports both:
1. Live MySQL Server ('student_academic_analytics') via mysql-connector-python
   when MySQL is running and configured.
2. Local SQLite Relational Mirror ('database/student_academic_analytics.db')
   with identical normalized tables (Students, Academic_Records, Attendance),
   foreign-key constraints, CRUD operations, and analytical queries so every
   SQL feature runs end-to-end even when MySQL Server is not installed locally.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except ImportError:  # pragma: no cover
    mysql = None  # type: ignore
    MySQLError = Exception  # type: ignore


SQLITE_SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Attendance;
DROP TABLE IF EXISTS Academic_Records;
DROP TABLE IF EXISTS Students;

CREATE TABLE Students (
    student_id TEXT NOT NULL PRIMARY KEY,
    student_name TEXT NULL,
    gender TEXT NULL,
    age INTEGER NULL,
    school TEXT NULL,
    address_type TEXT NULL,
    family_size TEXT NULL,
    higher_education_goal TEXT NULL,
    internet_access TEXT NULL
);

CREATE TABLE Academic_Records (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT 'Mathematics',
    study_time INTEGER NOT NULL,
    previous_failures INTEGER NOT NULL DEFAULT 0,
    internal_marks REAL NULL,
    g1 INTEGER NOT NULL,
    g2 INTEGER NOT NULL,
    g3 INTEGER NOT NULL,
    pass_status TEXT NOT NULL,
    grade_band TEXT NOT NULL,
    academic_support_needed TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE Attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    absences INTEGER NOT NULL DEFAULT 0,
    absence_bucket TEXT NOT NULL,
    attendance_tier TEXT NOT NULL,
    absence_outlier_flag TEXT NOT NULL DEFAULT 'Normal',
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE ON UPDATE CASCADE
);
"""


PRESET_SQL_QUERIES: Dict[str, str] = {
    "1. Overall KPIs (JOIN + Aggregates)": """
SELECT
    COUNT(*) AS total_students,
    ROUND(AVG(ar.g3), 2) AS avg_final_grade,
    MAX(ar.g3) AS highest_grade,
    MIN(ar.g3) AS lowest_grade,
    SUM(CASE WHEN ar.g3 >= 10 THEN 1 ELSE 0 END) AS pass_count,
    ROUND(SUM(CASE WHEN ar.g3 >= 10 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS pass_percentage,
    ROUND(AVG(att.absences), 2) AS avg_absences
FROM Students s
JOIN Academic_Records ar ON s.student_id = ar.student_id
JOIN Attendance att ON s.student_id = att.student_id;
""".strip(),
    "2. Study Time Impact (GROUP BY + ORDER BY)": """
SELECT
    ar.study_time AS Study_Time,
    COUNT(*) AS Student_Count,
    ROUND(AVG(ar.g3), 2) AS Avg_Final_Grade,
    MIN(ar.g3) AS Min_Grade,
    MAX(ar.g3) AS Max_Grade
FROM Academic_Records ar
GROUP BY ar.study_time
ORDER BY ar.study_time ASC;
""".strip(),
    "3. Past Failures Impact (GROUP BY + Pass Rate)": """
SELECT
    ar.previous_failures AS Previous_Failures,
    COUNT(*) AS Student_Count,
    ROUND(AVG(ar.g3), 2) AS Avg_Final_Grade,
    ROUND(SUM(CASE WHEN ar.g3 >= 10 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS Pass_Rate_Pct
FROM Academic_Records ar
GROUP BY ar.previous_failures
ORDER BY ar.previous_failures ASC;
""".strip(),
    "4. Average Final Grade by Absence Bucket": """
SELECT
    att.absence_bucket AS Absence_Bucket,
    COUNT(*) AS Student_Count,
    ROUND(AVG(att.absences), 2) AS Mean_Absences,
    ROUND(AVG(ar.g3), 2) AS Avg_Final_Grade
FROM Attendance att
JOIN Academic_Records ar ON att.student_id = ar.student_id
GROUP BY att.absence_bucket
ORDER BY MIN(att.absences) ASC;
""".strip(),
    "5. Students Requiring Support (WHERE + Multi-JOIN)": """
SELECT
    s.student_id,
    s.gender,
    s.age,
    ar.study_time,
    ar.previous_failures,
    att.absences,
    ar.g1,
    ar.g2,
    ar.g3,
    ar.grade_band
FROM Students s
JOIN Academic_Records ar ON s.student_id = ar.student_id
JOIN Attendance att ON s.student_id = att.student_id
WHERE ar.g3 < 10 OR ar.previous_failures >= 2 OR att.absences >= 15
ORDER BY ar.g3 ASC, ar.previous_failures DESC, att.absences DESC
LIMIT 50;
""".strip(),
    "6. Gender & Higher-Ed Goal Summary": """
SELECT
    s.gender,
    s.higher_education_goal,
    COUNT(*) AS students,
    ROUND(AVG(ar.g3), 2) AS avg_final_grade,
    ROUND(AVG(att.absences), 2) AS avg_absences
FROM Students s
JOIN Academic_Records ar ON s.student_id = ar.student_id
JOIN Attendance att ON s.student_id = att.student_id
GROUP BY s.gender, s.higher_education_goal
ORDER BY avg_final_grade DESC;
""".strip(),
}


def _extract_row_tuples(df: pd.DataFrame) -> Tuple[List[tuple], List[tuple], List[tuple]]:
    """Transform cleaned student DataFrame into normalized tuples for the 3 SQL tables."""
    student_rows: List[tuple] = []
    academic_rows: List[tuple] = []
    attendance_rows: List[tuple] = []

    for _, row in df.iterrows():
        sid = str(row["Student_ID"])
        student_rows.append(
            (
                sid,
                None if pd.isna(row.get("Student_Name")) else str(row.get("Student_Name")),
                None if pd.isna(row.get("Gender")) else str(row.get("Gender")),
                None if pd.isna(row.get("Age")) else int(row.get("Age")),
                None if pd.isna(row.get("School")) else str(row.get("School")),
                None if pd.isna(row.get("Address_Type")) else str(row.get("Address_Type")),
                None if pd.isna(row.get("Family_Size")) else str(row.get("Family_Size")),
                None if pd.isna(row.get("Higher_Education_Goal")) else str(row.get("Higher_Education_Goal")),
                None if pd.isna(row.get("Internet_Access")) else str(row.get("Internet_Access")),
            )
        )
        academic_rows.append(
            (
                sid,
                str(row.get("Subject", "Mathematics")),
                int(row.get("Study_Time", 1)),
                int(row.get("Previous_Failures", 0)),
                None if pd.isna(row.get("Internal_Marks")) else float(row.get("Internal_Marks")),
                int(row.get("G1", 0)),
                int(row.get("G2", 0)),
                int(row.get("G3", 0)),
                str(row.get("Pass_Status", "Pass" if int(row.get("G3", 0)) >= 10 else "Fail")),
                str(row.get("Grade_Band", "Unknown")),
                str(row.get("Academic_Support_Needed", "No")),
            )
        )
        attendance_rows.append(
            (
                sid,
                int(row.get("Absences", 0)),
                str(row.get("Absence_Bucket", "0-4")),
                str(row.get("Attendance_Tier", "Regular (0-4 absences)")),
                str(row.get("Absence_Outlier_Flag", "Normal")),
            )
        )

    return student_rows, academic_rows, attendance_rows


# ---------------------------------------------------------------------------
# Local SQLite Relational Engine (Guaranteed Working Mirror)
# ---------------------------------------------------------------------------


def sync_sqlite_database(df: pd.DataFrame, db_path: Path) -> Dict[str, int]:
    """Create and populate the normalized SQLite database from cleaned student data."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    student_rows, academic_rows, attendance_rows = _extract_row_tuples(df)

    with sqlite3.connect(db_path) as conn:
        conn.executescript(SQLITE_SCHEMA_SQL)
        conn.executemany(
            """
            INSERT INTO Students (
                student_id, student_name, gender, age, school,
                address_type, family_size, higher_education_goal, internet_access
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            student_rows,
        )
        conn.executemany(
            """
            INSERT INTO Academic_Records (
                student_id, subject, study_time, previous_failures, internal_marks,
                g1, g2, g3, pass_status, grade_band, academic_support_needed
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            academic_rows,
        )
        conn.executemany(
            """
            INSERT INTO Attendance (
                student_id, absences, absence_bucket, attendance_tier, absence_outlier_flag
            ) VALUES (?, ?, ?, ?, ?)
            """,
            attendance_rows,
        )
        conn.commit()

    return {
        "Students": len(student_rows),
        "Academic_Records": len(academic_rows),
        "Attendance": len(attendance_rows),
    }


def run_sqlite_query(db_path: Path, query: str) -> Tuple[Optional[pd.DataFrame], str]:
    """Execute a SQL statement against the local SQLite relational database."""
    stmt = query.strip()
    if not stmt:
        return None, "SQL query is empty."

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cur = conn.cursor()
        cur.execute(stmt)
        if cur.description is not None:
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            return pd.DataFrame(rows, columns=cols), f"Returned {len(rows)} row(s)."
        conn.commit()
        return None, f"Statement executed successfully. Rows affected: {cur.rowcount}."


def crud_insert_student_sqlite(
    db_path: Path,
    student_id: str,
    gender: str,
    age: int,
    study_time: int,
    previous_failures: int,
    absences: int,
    g1: int,
    g2: int,
    g3: int,
    subject: str = "Mathematics",
    student_name: Optional[str] = None,
) -> str:
    """Insert a student record across all three normalized SQL tables atomically."""
    pass_status = "Pass" if g3 >= 10 else "Fail"
    if g3 >= 16:
        band = "Excellent (16-20)"
    elif g3 >= 12:
        band = "Good (12-15)"
    elif g3 >= 10:
        band = "Pass (10-11)"
    elif g3 >= 1:
        band = "Needs Improvement (1-9)"
    else:
        band = "Zero Grade (0)"

    bucket_idx = min(absences // 5, 9)
    bucket_labels = ["0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45+"]
    bucket = bucket_labels[bucket_idx]
    tier = (
        "Regular (0-4 absences)"
        if absences <= 4
        else "Moderate (5-14 absences)"
        if absences <= 14
        else "Chronic Risk (15+ absences)"
    )
    support = "Yes" if (g3 < 10 or previous_failures >= 2 or absences >= 15) else "No"

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute(
            """
            INSERT INTO Students (student_id, student_name, gender, age)
            VALUES (?, ?, ?, ?)
            """,
            (student_id, student_name or None, gender, int(age)),
        )
        conn.execute(
            """
            INSERT INTO Academic_Records (
                student_id, subject, study_time, previous_failures,
                g1, g2, g3, pass_status, grade_band, academic_support_needed
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student_id,
                subject,
                int(study_time),
                int(previous_failures),
                int(g1),
                int(g2),
                int(g3),
                pass_status,
                band,
                support,
            ),
        )
        conn.execute(
            """
            INSERT INTO Attendance (student_id, absences, absence_bucket, attendance_tier)
            VALUES (?, ?, ?, ?)
            """,
            (student_id, int(absences), bucket, tier),
        )
        conn.commit()
    return f"Inserted student '{student_id}' into Students, Academic_Records, and Attendance."


def crud_update_grade_sqlite(
    db_path: Path, student_id: str, new_g3: int, new_absences: int
) -> str:
    """Update a student's G3 grade and absences across Academic_Records and Attendance."""
    pass_status = "Pass" if new_g3 >= 10 else "Fail"
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cur1 = conn.execute(
            "UPDATE Academic_Records SET g3 = ?, pass_status = ? WHERE student_id = ?",
            (int(new_g3), pass_status, student_id),
        )
        cur2 = conn.execute(
            "UPDATE Attendance SET absences = ? WHERE student_id = ?",
            (int(new_absences), student_id),
        )
        conn.commit()
    return f"Updated {cur1.rowcount} Academic_Records row(s) and {cur2.rowcount} Attendance row(s) for '{student_id}'."


def crud_delete_student_sqlite(db_path: Path, student_id: str) -> str:
    """Delete a student by Student_ID (cascades to Academic_Records and Attendance)."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cur = conn.execute("DELETE FROM Students WHERE student_id = ?", (student_id,))
        conn.commit()
    return f"Deleted {cur.rowcount} student record(s) for '{student_id}' (cascaded child rows)."


# ---------------------------------------------------------------------------
# Live MySQL Server Connector (Used When MySQL Server Is Running)
# ---------------------------------------------------------------------------


def test_mysql_connection(
    host: str = "localhost",
    port: int = 3306,
    user: str = "root",
    password: str = "",
    database: Optional[str] = "student_academic_analytics",
) -> Tuple[bool, str]:
    """Check whether a live MySQL Server is reachable with the supplied credentials."""
    if mysql is None:
        return False, "mysql-connector-python is not installed."
    try:
        kwargs: Dict[str, Any] = {
            "host": host,
            "port": int(port),
            "user": user,
            "password": password,
            "connection_timeout": 4,
        }
        if database:
            kwargs["database"] = database
        conn = mysql.connector.connect(**kwargs)
        version = conn.get_server_info()
        conn.close()
        return True, f"Connected to MySQL Server {version} ({host}:{port})."
    except MySQLError as exc:
        return False, f"MySQL Server unreachable: {exc}"


def deploy_and_sync_mysql(
    df: pd.DataFrame,
    sql_script_path: Path,
    host: str = "localhost",
    port: int = 3306,
    user: str = "root",
    password: str = "",
) -> Tuple[bool, str]:
    """Execute student_database.sql on MySQL Server and bulk-insert cleaned student records."""
    if mysql is None:
        return False, "mysql-connector-python is not installed."
    try:
        conn = mysql.connector.connect(
            host=host, port=int(port), user=user, password=password, connection_timeout=5
        )
        cur = conn.cursor()
        sql_text = sql_script_path.read_text(encoding="utf-8")
        # Execute DDL statements cleanly
        for stmt in [s.strip() for s in sql_text.split(";") if s.strip()]:
            if stmt.upper().startswith(("CREATE", "USE", "DROP", "INSERT", "UPDATE", "DELETE")):
                cur.execute(stmt)
        conn.commit()

        student_rows, academic_rows, attendance_rows = _extract_row_tuples(df)
        cur.execute("USE student_academic_analytics")
        cur.execute("DELETE FROM Attendance")
        cur.execute("DELETE FROM Academic_Records")
        cur.execute("DELETE FROM Students")
        cur.executemany(
            """
            INSERT INTO Students (
                student_id, student_name, gender, age, school,
                address_type, family_size, higher_education_goal, internet_access
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            student_rows,
        )
        cur.executemany(
            """
            INSERT INTO Academic_Records (
                student_id, subject, study_time, previous_failures, internal_marks,
                g1, g2, g3, pass_status, grade_band, academic_support_needed
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            academic_rows,
        )
        cur.executemany(
            """
            INSERT INTO Attendance (
                student_id, absences, absence_bucket, attendance_tier, absence_outlier_flag
            ) VALUES (%s, %s, %s, %s, %s)
            """,
            attendance_rows,
        )
        conn.commit()
        cur.close()
        conn.close()
        return True, f"Synced {len(student_rows)} records to MySQL database 'student_academic_analytics'."
    except MySQLError as exc:
        return False, f"MySQL sync failed: {exc}"


def run_mysql_query(
    query: str,
    host: str = "localhost",
    port: int = 3306,
    user: str = "root",
    password: str = "",
    database: str = "student_academic_analytics",
) -> Tuple[Optional[pd.DataFrame], str]:
    """Run a query against a live MySQL Server instance."""
    if mysql is None:
        return None, "mysql-connector-python is not installed."
    try:
        conn = mysql.connector.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=database,
            connection_timeout=5,
        )
        cur = conn.cursor()
        cur.execute(query)
        if cur.description is not None:
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            df_res = pd.DataFrame(rows, columns=cols)
            cur.close()
            conn.close()
            return df_res, f"MySQL returned {len(df_res)} row(s)."
        conn.commit()
        affected = cur.rowcount
        cur.close()
        conn.close()
        return None, f"MySQL executed statement. Rows affected: {affected}."
    except MySQLError as exc:
        return None, f"MySQL query error: {exc}"
