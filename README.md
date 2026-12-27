# Student Academic Performance Analysis & Visualization System

An end-to-end Data Analytics and Business Intelligence project built for **Industrial Training submission**, technical demonstration, and viva presentation. It integrates **Python**, **Pandas**, **NumPy**, **Matplotlib**, **Seaborn**, **Plotly**, **Streamlit**, **SQL (MySQL + SQLite mirror)**, **Microsoft Excel**, and **Tableau-compatible exports** while preserving and showcasing the student's original manually created three-graph visualization photograph.

---

## 1. Project Introduction

Educational institutions generate large volumes of student attendance, assessment, and study-habit records, yet raw tabular spreadsheets rarely surface actionable warning signs early. This system ingests student academic records, performs automated data validation and cleaning, runs statistical and correlation analyses, persists normalized records in a relational SQL database, generates formula-driven Microsoft Excel workbooks, and delivers an interactive Streamlit BI dashboard.

---

## 2. Project Objectives

- Analyze relationships between **weekly study time**, **previous academic failures**, **student absences**, prior term grades (`G1`, `G2`), and **final academic grades (`G3`)**.
- Demonstrate practical end-to-end analytics engineering across **Python, SQL, Excel, and BI visualization**.
- Preserve the student's **original manually created graph photograph** unmodified at `assets/original_three_graphs.jpg` inside a dedicated application section (`Original Student Performance Visualizations`) and project documentation.
- Flag students needing early academic support without conflating statistical correlation with causation.

---

## 3. Key Features

- **Interactive Bright/Dark Theme Toggle:** Circular theme toggle button (`🌙` / `☀️`) positioned in the top-right corner of the dashboard header.
- **Dynamic Executive Dashboard:** Live KPIs (`Total Students`, `Average Final Grade`, `Highest Grade`, `Lowest Grade`, `Pass Percentage`, `Average Absences`) updating automatically with sidebar filters.
- **Student Data Management:** CSV/Excel upload with automatic schema normalization, Student ID search, individual student profile inspection, built-in UCI Mathematics & Portuguese preset switching, and cleaned CSV/Tableau export.
- **Python Data Cleaning Pipeline:** Automated missing-value check, duplicate detection, numeric type validation, range checking, IQR outlier flagging, and feature engineering (`Pass_Status`, `Grade_Band`, `Absence_Bucket`, `Attendance_Tier`, `G1_G2_Avg`, `Academic_Support_Needed`).
- **Statistical & Correlation Analysis:** Mean, median, mode, standard deviation, min, max, quartiles, IQR, grade band distribution, Pearson & Spearman correlations with p-values, and non-causal analytical insights.
- **Mandatory & Additional Visualizations:** Interactive Plotly charts + high-DPI Matplotlib/Seaborn PNG exports in Navy, Blue, Orange, and Green.
- **SQL Database Management:** Full MySQL 8.x script (`database/student_database.sql`) defining `student_academic_analytics` (`Students`, `Academic_Records`, `Attendance`) plus an interactive SQLite local mirror (`database/student_academic_analytics.db`) for immediate SQL queries and CRUD operations when MySQL Server is not installed locally.
- **Excel & Tableau Reporting:** Formula-driven workbook (`excel/student_analysis.xlsx`) using `AVERAGE`, `COUNTIF`, `SUMIF`, `IF`, `MAX`, `MIN`, `MEDIAN`, `STDEV.S`, conditional formatting, an official Excel Table (`StudentPerformanceTable`), and native horizontal BarCharts, alongside `dashboard/tableau_data.csv`.

---

## 4. Technology Stack

| Layer | Technologies |
| --- | --- |
| **Language & Environment** | Python 3.12, `.venv` virtual environment |
| **Data Processing & Statistics** | Pandas, NumPy, SciPy |
| **Visualizations & BI App** | Streamlit, Plotly, Matplotlib, Seaborn, Pillow |
| **Database** | MySQL (`student_database.sql`, `mysql-connector-python`) & SQLite local mirror (`sqlite3`) |
| **Spreadsheet Reporting** | Microsoft Excel (`.xlsx` via `openpyxl`), Conditional Formatting, Pivot-Ready Tables |
| **BI Export** | Tableau-compatible CSV (`dashboard/tableau_data.csv`) |
| **Testing** | Pytest |

---

## 5. Folder Structure

```text
Student-Academic-Analytics/
├── app.py                              # Main Streamlit BI dashboard (9 navigation modules)
├── requirements.txt                    # Python package dependencies
├── README.md                           # Project documentation
├── run_dashboard.bat                   # Windows one-click launcher
├── run_dashboard.ps1                   # PowerShell launcher
├── .streamlit/config.toml              # Light Navy/Academic theme configuration
├── assets/
│   └── original_three_graphs.jpg       # Unmodified original student graph photograph
├── dataset/
│   ├── raw_data.csv                    # UCI Mathematics dataset (standardized headers)
│   ├── cleaned_data.csv                # Cleaned & feature-engineered dataset (44 columns)
│   └── uci_student_por_reference.csv   # Optional UCI Portuguese dataset reference
├── python/
│   ├── dataset_loader.py               # UCI fetch, CSV/Excel upload, schema normalization
│   ├── data_cleaning.py                # Validation, outlier flagging, transformation, export
│   ├── data_analysis.py                # KPIs, descriptive stats, correlations, insights
│   ├── visualization.py                # Plotly + Matplotlib/Seaborn charts
│   ├── database_manager.py             # MySQL connector + live SQLite mirror & CRUD
│   ├── excel_report.py                 # Formula-driven Excel workbook generator
│   └── build_project_artifacts.py      # Rebuilds all datasets, DB, charts, Excel & MD summary
├── database/
│   ├── student_database.sql            # Complete MySQL schema, DML & analytical queries
│   └── student_academic_analytics.db   # Pre-populated local SQLite mirror
├── excel/
│   └── student_analysis.xlsx           # Multi-sheet Excel report with formulas & charts
├── dashboard/
│   └── tableau_data.csv                # Tableau-ready flat analytics export
├── reports/
│   ├── analytical_summary.md           # Computed summary tables & insights
│   └── Industrial_Training_Project_Report.md  # Report-ready chapters & viva prep
├── screenshots/                        # Generated PNG analytical charts
└── tests/
    └── test_analytics_pipeline.py      # Automated pytest verification suite
```

---

## 6. Installation Instructions

```powershell
cd Student-Academic-Analytics
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

To rebuild all cleaned datasets, SQLite tables, charts, Excel workbooks, and Markdown summaries from scratch:

```powershell
.venv\Scripts\python.exe python\build_project_artifacts.py
```

---

## 7. Database Setup (MySQL & Local SQLite Alternative)

### Option A: MySQL Server (College Lab / Local MySQL 8.x)
1. Start your MySQL server (e.g., MySQL Workbench or XAMPP).
2. Run the schema and sample query script:
   ```sql
   SOURCE database/student_database.sql;
   ```
3. In the Streamlit app (`SQL Database` module), choose **MySQL Server Connection (External)**, enter host/port/user/password, and click **Run student_database.sql & Sync Data to MySQL**.

### Option B: Built-in SQLite Local Mirror (Works Out-of-the-Box)
Because MySQL Server is not installed on the current Windows environment, the system automatically populates `database/student_academic_analytics.db` with the exact same normalized tables (`Students`, `Academic_Records`, `Attendance`) and foreign keys so all `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `JOIN`, `GROUP BY`, `ORDER BY`, and aggregate queries execute live inside the dashboard without external dependencies.

---

## 8. Application Execution

Run the Streamlit dashboard via PowerShell or batch script:

```powershell
.\run_dashboard.ps1
```

Or directly:

```powershell
.venv\Scripts\streamlit.exe run app.py
```

Run automated tests:

```powershell
.venv\Scripts\python.exe -m pytest tests\test_analytics_pipeline.py -v
```

---

## 9. Dataset Information

- **Primary Dataset:** **UCI Machine Learning Repository — Student Performance Dataset (`student-mat.csv`)**, collected by Paulo Cortez and Alice Silva (2008), University of Minho, Portugal.
- **Nature of Data:** Publicly documented anonymized academic sample dataset (`395` Mathematics students; `0–20` Portuguese grading scale where `G3 >= 10` is Pass).
- **Important Honesty Note:** `Student_Name` and separate `Internal_Marks` are absent from the anonymized UCI dataset and are intentionally not fabricated; when a user uploads a custom CSV/Excel file containing those fields, the system automatically displays and analyzes them.
- **Reference Match:** Quantitative verification confirms `student-mat.csv` reproduces the exact category averages depicted in `assets/original_three_graphs.jpg`:
  - Study Time (`1–4`): `10.05`, `10.17`, `11.40`, `11.26`
  - Past Failures (`0–3`): `11.25`, `8.12`, `6.24`, `5.69`
  - Absences (`0-4` through `40-44`): `10.14`, `11.46`, `10.74`, `9.18`, `11.90`, `8.67`, `8.00`, `8.00`, `11.00` (with 3 extreme records `>44` represented in the `45+` bin `9.33`).

---

## 10. Module Descriptions

1. **Dashboard:** 6 dynamic KPI cards, 3 mandatory driver charts, Grade Distribution, Pass vs Fail donut, and data-driven insights.
2. **Student Records:** CSV/Excel import, UCI Math / Combined dataset toggle, Student ID search, individual student profile card, and CSV/Tableau downloads.
3. **Data Cleaning:** Missing/duplicate/dtype/range/IQR outlier checks, configurable re-cleaning, and post-cleaning schema view.
4. **Statistical Analysis:** Descriptive stats table, grade band distribution, Pearson & Spearman correlation matrix, and academic support risk roster.
5. **Visualizations:** Mandatory horizontal bar charts (with Excel 9–12 auto-scale & 45+ bin toggles) plus 8 additional interactive visualizations and PNG export.
6. **SQL Database:** SQLite/MySQL engine switcher, preset analytical queries, custom SQL runner, live CRUD forms, and downloadable `.sql` script.
7. **Excel Reports:** On-demand regeneration and download of `excel/student_analysis.xlsx` and `dashboard/tableau_data.csv`.
8. **Project Information:** Dataset provenance, architecture diagram, and rendered analytical summary preview.

---

## 11. Visualizations & Screenshots

### Original Student Training Graphs (Preserved Unmodified)
![Original Student Performance Visualizations](assets/original_three_graphs.jpg)

### Reproduced Three Analytical Charts (Python / Matplotlib)
![Reproduced Three Analytical Charts](screenshots/reproduced_three_charts.png)

### Grade Distribution & Pass/Fail Breakdown
![Grade Distribution and Pass vs Fail](screenshots/grade_distribution_and_pass_fail.png)

### Academic & Behavioral Correlation Heatmap
![Correlation Heatmap](screenshots/correlation_heatmap.png)

---

## 12. Future Scope

- Direct integration with live institutional ERP / MySQL / PostgreSQL servers via role-based authentication.
- Early-warning predictive modeling (using `G1`, `G2`, study habits, and attendance) with SHAP feature explanations.
- Automated semester-over-semester cohort tracking and multi-subject GPA aggregation.
- Direct `.twbx` Tableau workbook packaging alongside `dashboard/tableau_data.csv`.
