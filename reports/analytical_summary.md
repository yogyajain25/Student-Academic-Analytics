# Student Academic Performance Analysis & Visualization System
## Analytical Summary & Industrial Training Technical Report

---

## 1. Executive Summary & Dataset Provenance

- **Dataset Source:** UCI Machine Learning Repository — Student Performance Dataset (Mathematics) (Paulo Cortez and Alice Silva (2008), University of Minho, Portugal)
- **Source File:** `student-mat.csv` (publicly documented academic sample dataset; anonymized — `Student_Name` and separate `Internal_Marks` are not fabricated)
- **Grading Scale:** 0 to 20 (Portuguese secondary education scale; Pass threshold >= 10)
- **Records Analyzed:** 395 students

### Dynamic Key Performance Indicators (KPIs)
| Metric | Value |
| --- | --- |
| Total Students | 395 |
| Average Final Grade (G3) | 10.42 / 20 |
| Median Final Grade (G3) | 11.00 / 20 |
| Highest Final Grade (G3) | 20 / 20 |
| Lowest Final Grade (G3) | 0 / 20 |
| Pass Percentage (>= 10) | 67.09% (265 Pass / 130 Fail) |
| Average Student Absences | 5.71 days |
| Students Flagged for Academic Support | 155 |

---

## 2. Data Cleaning & Preprocessing Audit (Python / Pandas / NumPy)

- **Raw Shape:** 395 rows x 35 columns
- **Cleaned & Enriched Shape:** 395 rows x 44 columns
- **Missing Values Found:** 0
- **Exact Duplicate Rows Found:** 0
- **IQR Absence Outliers Flagged:** 15 (preserved with `Absence_Outlier_Flag`)
- **Valid Zero Final Grades (G3 = 0):** 38

**Cleaning Actions Executed:**
- Verified 0 missing values across all columns.
- Verified 0 exact duplicate rows.
- Flagged 15 IQR absence outlier(s) while preserving records.
- Retained 38 record(s) with G3 = 0 (valid minimum grade on 0-20 scale, representing zero final score/non-completion).
- Engineered derived analytical columns: Study_Time_Label, Absence_Bucket, Attendance_Tier, G1_G2_Avg, Grade_Progression, Pass_Status, Grade_Band, Academic_Support_Needed.

---

## 3. Statistical Data Analysis

### 3.1 Descriptive Statistics
| Metric | Count | Mean | Median | Mode | Std_Dev | Min | Q1_25% | Q3_75% | IQR | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Age | 395 | 16.7 | 17.0 | 16.0 | 1.28 | 15.0 | 16.0 | 18.0 | 2.0 | 22.0 |
| Study_Time | 395 | 2.04 | 2.0 | 2.0 | 0.84 | 1.0 | 1.0 | 2.0 | 1.0 | 4.0 |
| Previous_Failures | 395 | 0.33 | 0.0 | 0.0 | 0.74 | 0.0 | 0.0 | 0.0 | 0.0 | 3.0 |
| Absences | 395 | 5.71 | 4.0 | 0.0 | 8.0 | 0.0 | 0.0 | 8.0 | 8.0 | 75.0 |
| G1 | 395 | 10.91 | 11.0 | 10.0 | 3.32 | 3.0 | 8.0 | 13.0 | 5.0 | 19.0 |
| G2 | 395 | 10.71 | 11.0 | 9.0 | 3.76 | 0.0 | 9.0 | 13.0 | 4.0 | 19.0 |
| G3 | 395 | 10.42 | 11.0 | 10.0 | 4.58 | 0.0 | 8.0 | 14.0 | 6.0 | 20.0 |
| G1_G2_Avg | 395 | 10.81 | 11.0 | 9.0 | 3.41 | 2.0 | 8.5 | 13.0 | 4.5 | 19.0 |
| Grade_Progression | 395 | -0.49 | 0.0 | 0.0 | 2.76 | -12.0 | -1.0 | 1.0 | 2.0 | 4.0 |

### 3.2 Grade Band Distribution
| Grade_Band | Student_Count | Percentage |
| --- | --- | --- |
| Excellent (16-20) | 40 | 10.13 |
| Good (12-15) | 122 | 30.89 |
| Pass (10-11) | 103 | 26.08 |
| Needs Improvement (1-9) | 92 | 23.29 |
| Zero Grade (0) | 38 | 9.62 |

### 3.3 Correlation With Final Grade (G3)
| Feature | Pearson_r | Spearman_rho | p_value | Association |
| --- | --- | --- | --- | --- |
| G2 | 0.905 | 0.957 | 0.0 | Strong Positive |
| G1 | 0.801 | 0.878 | 0.0 | Strong Positive |
| Previous_Failures | -0.36 | -0.361 | 0.0 | Moderate Negative |
| Mother_Edu | 0.217 | 0.225 | 0.0 | Weak Positive |
| Age | -0.162 | -0.173 | 0.0013 | Weak Negative |
| Father_Edu | 0.152 | 0.17 | 0.0024 | Weak Positive |
| Going_Out | -0.133 | -0.166 | 0.0082 | Weak Negative |
| Study_Time | 0.098 | 0.105 | 0.0521 | Weak Positive |
| Weekday_Alcohol | -0.055 | -0.121 | 0.2785 | Weak Negative |
| Weekend_Alcohol | -0.052 | -0.104 | 0.3032 | Weak Negative |
| Absences | 0.034 | 0.018 | 0.4973 | Weak Positive |
| Free_Time | 0.011 | -0.005 | 0.8227 | Weak Positive |

> **Methodological Note:** Correlation measures statistical co-variation and does **not** prove causal relationships.

---

## 4. Data Visualization Chapter

### 4.1 Original Student Performance Visualizations (Mandatory Artifact)

![Original Student Performance Visualizations](../assets/original_three_graphs.jpg)

*Caption: Original student-prepared Excel dashboard photograph created during data analytics training, preserved unmodified at `assets/original_three_graphs.jpg`. It displays (1) Impact of Study Time on Final Grade (Blue), (2) Impact of Past Failures on Final Grade (Orange), and (3) Average Final Grade by Student Absences (Green).*

### 4.2 Reproduced Analytical Charts (Generated Dynamically via Python)

![Reproduced Three Analytical Charts](../screenshots/reproduced_three_charts.png)

#### Study Time vs Final Grade
| Study_Time | Student_Count | Avg_Final_Grade | Median_Final_Grade | Pass_Rate_Pct | Category_Label |
| --- | --- | --- | --- | --- | --- |
| 1 | 105 | 10.05 | 10.0 | 64.8 | 1 (< 2 hrs/wk) |
| 2 | 198 | 10.17 | 11.0 | 64.6 | 2 (2-5 hrs/wk) |
| 3 | 65 | 11.4 | 12.0 | 75.4 | 3 (5-10 hrs/wk) |
| 4 | 27 | 11.26 | 12.0 | 74.1 | 4 (> 10 hrs/wk) |

#### Past Failures vs Final Grade
| Previous_Failures | Student_Count | Avg_Final_Grade | Median_Final_Grade | Pass_Rate_Pct | Category_Label |
| --- | --- | --- | --- | --- | --- |
| 0 | 312 | 11.25 | 11.0 | 75.0 | 0 |
| 1 | 50 | 8.12 | 9.0 | 48.0 | 1 |
| 2 | 17 | 6.24 | 8.0 | 17.6 | 2 |
| 3 | 16 | 5.69 | 7.0 | 25.0 | 3 |

#### Absences Intervals vs Final Grade
| Absence_Bucket | Student_Count | Avg_Final_Grade | Median_Final_Grade | Pass_Rate_Pct |
| --- | --- | --- | --- | --- |
| 0-4 | 244 | 10.14 | 11.0 | 68.9 |
| 5-9 | 68 | 11.46 | 11.0 | 72.1 |
| 10-14 | 47 | 10.74 | 11.0 | 63.8 |
| 15-19 | 17 | 9.18 | 9.0 | 47.1 |
| 20-24 | 10 | 11.9 | 12.5 | 70.0 |
| 25-29 | 3 | 8.67 | 9.0 | 33.3 |
| 30-34 | 1 | 8.0 | 8.0 | 0.0 |
| 35-39 | 1 | 8.0 | 8.0 | 0.0 |
| 40-44 | 1 | 11.0 | 11.0 | 100.0 |
| 45+ | 3 | 9.33 | 9.0 | 33.3 |

### 4.3 Additional Visual Analytics
![Grade Distribution and Pass vs Fail](../screenshots/grade_distribution_and_pass_fail.png)

![Correlation Heatmap](../screenshots/correlation_heatmap.png)

---

## 5. Key Data-Driven Analytical Insights

### 1. Overall Academic Performance: Average Grade 10.42/20 with 67.1% Pass Rate
Across 395 student(s), the mean final grade (G3) is 10.42 (median 11.00), ranging from 0 to 20. 265 student(s) meet the pass threshold (>= 10), while 130 fall below.

### 2. Study-Time Patterns: Higher Weekly Study Time Associates With Higher Mean Grades (Pearson r = +0.098)
Students in Study Time 1 average 10.05 (n=105), whereas Study Time 3 reaches the highest mean at 11.40 (n=65). Because study time is only weakly correlated overall, study quality and prior preparation likely co-vary with hours spent.

### 3. Past Failures & Grades: Prior Course Failures Strongly Track Lower Final Grades (r = -0.360)
Students with 0 previous failures average 11.25 (pass rate 75.0%), compared with 5.69 for students with 3 prior failures (n=16). This reflects a strong negative statistical association rather than standalone proof of causation.

### 4. Absence-Related Trends: Non-Linear Attendance Pattern With Small-Sample Extremes (r = +0.034)
Average absences stand at 5.71 days. Among higher-volume bins (>=10 students), 20-24 averages 11.90 vs 9.18 in 15-19. Note that upper buckets such as 25-29, 30-34, 35-39, 40-44, 45+ contain very small sample counts (<= 3 students each), which causes bin averages like 20-24 or 40-44 to fluctuate sharply.

### 5. Academic Support Priority: 155 Student(s) Identified for Academic Support Review
155 student(s) meet at least one risk criterion (G3 < 10, Previous Failures >= 2, or Absences >= 15). Combining prior-term grades (G1, G2) with failure history offers the strongest early warning signal, while avoiding causal claims from observational correlations alone.


---

## 6. SQL & Excel Deliverables

- **SQL Script:** `database/student_database.sql` defines `student_academic_analytics` with normalized tables `Students`, `Academic_Records`, and `Attendance`, plus `INSERT`, `UPDATE`, `DELETE`, `WHERE`, `GROUP BY`, `ORDER BY`, `JOIN`, and aggregate queries.
- **Local Relational Mirror:** `database/student_academic_analytics.db` (SQLite) supports interactive SQL execution and CRUD operations in the application when MySQL Server is unavailable locally.
- **Excel Workbook:** `excel/student_analysis.xlsx` includes dynamic formulas (`AVERAGE`, `COUNTIF`, `SUMIF`, `IF`, `MAX`, `MIN`, `MEDIAN`, `STDEV.S`), Conditional Formatting, a PivotTable-ready Excel Table, and native editable Excel BarCharts.
- **Tableau Export:** `dashboard/tableau_data.csv` provides clean dimensions and numeric flags ready for Tableau Public/Desktop ingestion.
