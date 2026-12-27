# Industrial Training Project Report
## Student Academic Performance Analysis & Visualization System

---

## Chapter 1: Introduction & Problem Statement

Educational institutions collect substantial student records covering attendance, weekly study effort, prior course failures, and periodic examination grades (`G1`, `G2`, `G3`). Without structured data cleaning, relational storage, statistical exploration, and visual reporting, early academic warning signs remain buried inside flat files.

This project implements an end-to-end **Student Academic Performance Analysis & Visualization System** using **Python**, **SQL**, **Microsoft Excel**, **Tableau-ready exports**, and an interactive **Streamlit** Business Intelligence dashboard.

### Objectives
1. Clean, validate, and enrich raw student academic records using Pandas and NumPy.
2. Quantify statistical distributions, pass percentages, and correlations between study habits, past failures, absences, and final grades (`G3`).
3. Design a normalized 3-table relational SQL database (`student_academic_analytics`) supporting CRUD and analytical queries.
4. Generate a formula-driven, conditionally formatted Microsoft Excel analytics workbook (`student_analysis.xlsx`).
5. Preserve and showcase the student's original manually prepared three-graph visualization photograph alongside dynamic Python-generated charts.

---

## Chapter 2: System Architecture & Technology Stack

- **Data Ingestion & Cleaning (`python/dataset_loader.py`, `python/data_cleaning.py`):** Schema normalization, missing-value detection, duplicate elimination, numeric validation, IQR outlier flagging (`1.5 * IQR`), and feature engineering.
- **Statistical Analytics (`python/data_analysis.py`):** Dynamic KPIs, Mean/Median/Mode/Std Dev/Quartiles/IQR, Pearson & Spearman correlations (`scipy.stats`), and cautious non-causal insights.
- **Database Layer (`database/student_database.sql`, `python/database_manager.py`):** Normalized relational schema (`Students`, `Academic_Records`, `Attendance`) with foreign-key cascading. Includes full MySQL 8.x script plus a pre-populated SQLite mirror (`student_academic_analytics.db`) for environments without a local MySQL Server daemon.
- **Spreadsheet & BI Export (`python/excel_report.py`):** Six-sheet `.xlsx` workbook using `AVERAGE`, `COUNTIF`, `SUMIF`, `IF`, `MAX`, `MIN`, `MEDIAN`, `STDEV.S`, conditional formatting, official Excel Table (`StudentPerformanceTable`), and native horizontal BarCharts, plus `dashboard/tableau_data.csv`.
- **Interactive Frontend (`app.py`, `python/visualization.py`):** Nine-module Streamlit dashboard with real-time sidebar filters, Plotly charts, Matplotlib/Seaborn PNG exports, SQL query console, and an interactive zoom viewer for the original photograph.

---

## Chapter 3: Dataset & Data Cleaning Methodology

- **Source Dataset:** Publicly available **UCI Student Performance Dataset (`student-mat.csv`, Mathematics)** by P. Cortez & A. Silva (2008), containing **395 student records** scored on a `0–20` scale (`Pass >= 10`).
- **Privacy & Integrity:** Personal names (`Student_Name`) and separate `Internal_Marks` are absent from the anonymized source data and are intentionally never fabricated.
- **Cleaning Findings on `student-mat.csv`:**
  - `0` missing values and `0` exact duplicate rows detected.
  - `15` absence records flagged as IQR outliers (`Absence_Outlier_Flag`), preserved transparently rather than silently discarded.
  - `38` valid `G3 = 0` records retained (representing zero final score / non-completion on the `0–20` scale).
  - Engineered 8 analytical columns (`Study_Time_Label`, `Absence_Bucket`, `Attendance_Tier`, `G1_G2_Avg`, `Grade_Progression`, `Pass_Status`, `Grade_Band`, `Academic_Support_Needed`), bringing the table from `395 x 35` to `395 x 44`.

---

## Chapter 4: Statistical Analysis & Key Results

- **Overall KPIs:** Total Students = `395`, Mean `G3` = `10.42`, Median `G3` = `11.00`, Std Dev = `4.58`, Min = `0`, Max = `20`, Pass Rate = `67.09%` (`265` Pass / `130` Fail), Mean Absences = `5.71` days.
- **Strongest Predictors / Correlates of `G3`:**
  - Second-period grade `G2`: Pearson `r = +0.905` (`p < 0.0001`)
  - First-period grade `G1`: Pearson `r = +0.801` (`p < 0.0001`)
  - Previous course failures: Pearson `r = -0.360` (`p < 0.0001`) — mean `G3` drops from `11.25` (`0` failures) to `8.12` (`1`), `6.24` (`2`), and `5.69` (`3`).
  - Weekly Study Time: Pearson `r = +0.098` (`p = 0.0521`) — higher study levels `3` (`11.40`) and `4` (`11.26`) outperform levels `1` (`10.05`) and `2` (`10.17`).
  - Absences: Linear `r = +0.034` (`p = 0.4973`) — flat linear trend overall due to very small sample sizes (`n = 1..3`) in extreme upper absence bins (`25+`).
- **Support Cohort:** `155` students satisfy at least one academic-support criterion (`G3 < 10`, `Previous_Failures >= 2`, or `Absences >= 15`).

---

## Chapter 5: Data Visualization

### 5.1 Original Student Performance Visualizations (Mandatory Artifact)

![Original Student Performance Visualizations](../assets/original_three_graphs.jpg)

*Figure 5.1: Original student-prepared Excel dashboard photograph created during data analytics training and preserved unmodified at `assets/original_three_graphs.jpg`. It depicts (1) Impact of Study Time on Final Grade (Blue), (2) Impact of Past Failures on Final Grade (Orange), and (3) Average Final Grade by Student Absences (Green).*

### 5.2 Dynamic Python Reproductions & Additional Visuals

![Reproduced Three Analytical Charts](../screenshots/reproduced_three_charts.png)

*Figure 5.2: Dynamic Python/Matplotlib horizontal bar reproductions generated from `dataset/cleaned_data.csv`, displaying zero-baseline proportions and exact data labels.*

![Grade Distribution and Pass vs Fail](../screenshots/grade_distribution_and_pass_fail.png)

*Figure 5.3: Final grade (`G3`) histogram relative to the pass threshold (`10`) and overall Pass vs Fail proportion.*

![Correlation Heatmap](../screenshots/correlation_heatmap.png)

*Figure 5.4: Pearson correlation heatmap across academic grades, prior failures, study time, absences, age, and parental education.*

---

## Chapter 6: Database & Excel Implementation

1. **Relational Database (`student_academic_analytics`):** Three tables (`Students`, `Academic_Records`, `Attendance`) normalized in 3NF-friendly structure with primary/foreign keys and cascading updates/deletes (`database/student_database.sql`).
2. **Excel Analytics Workbook (`excel/student_analysis.xlsx`):** Six worksheets (`Academic_Summary`, `Raw_Student_Data`, `Cleaned_Dataset`, `Statistical_Summary`, `Pivot_Table_Ready`, `Original_Reference_Note`) demonstrating live Excel formulas, conditional formatting, PivotTable readiness, and native editable Excel charts, while preserving the original photograph separately.

---

## Chapter 7: Viva Presentation Q&A Summary

1. **Why is `G2` (`r = 0.905`) correlated more strongly with `G3` than `Study_Time` (`r = 0.098`)?**
   Prior term assessments capture cumulative subject mastery, assessment skill, and attendance effects, whereas weekly study hours alone do not measure study efficiency or baseline preparation.
2. **Why does the `20-24` or `40-44` absence bin look higher in the green bar chart?**
   Those upper intervals contain very few students (`n = 10` for `20-24`, `n = 1` for `40-44`), so individual student scores heavily sway the bin mean. This demonstrates why sample counts (`n`) must accompany group averages and why correlation does not prove causation.
3. **Why did the original Excel study-time bars for levels 1 and 2 look half as long as levels 3 and 4?**
   Excel automatically set the horizontal axis minimum to `9.0` (displaying `9.0` to `12.0`). Plotting from zero (`10.05, 10.17, 11.40, 11.26`) with data labels prevents visual exaggeration while confirming identical underlying data.
4. **How are `G3 = 0` records handled during data cleaning?**
   They are audited and retained as valid scores on the `0–20` scale rather than treated as missing data or dropped, preserving pass-rate accuracy (`67.09%`).
