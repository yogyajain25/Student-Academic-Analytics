-- ============================================================================
-- Student Academic Performance Analysis & Visualization System
-- Module 7: MySQL Relational Database Schema & Analytical Queries
-- Database Name: student_academic_analytics
-- ============================================================================

CREATE DATABASE IF NOT EXISTS student_academic_analytics
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE student_academic_analytics;

-- Drop child tables first if resetting schema
DROP TABLE IF EXISTS Attendance;
DROP TABLE IF EXISTS Academic_Records;
DROP TABLE IF EXISTS Students;

-- ----------------------------------------------------------------------------
-- 1. Students Table (Core Student Demographics & Context)
-- Note: student_name is nullable because the public UCI dataset is anonymized.
-- ----------------------------------------------------------------------------
CREATE TABLE Students (
    student_id VARCHAR(20) NOT NULL PRIMARY KEY,
    student_name VARCHAR(100) NULL,
    gender VARCHAR(10) NULL,
    age INT NULL CHECK (age IS NULL OR (age BETWEEN 10 AND 35)),
    school VARCHAR(20) NULL,
    address_type VARCHAR(10) NULL,
    family_size VARCHAR(10) NULL,
    higher_education_goal VARCHAR(10) NULL,
    internet_access VARCHAR(10) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 2. Academic_Records Table (Study Habits, Prior Failures & Term/Final Grades)
-- ----------------------------------------------------------------------------
CREATE TABLE Academic_Records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    subject VARCHAR(60) NOT NULL DEFAULT 'Mathematics',
    study_time TINYINT NOT NULL CHECK (study_time BETWEEN 1 AND 4),
    previous_failures TINYINT NOT NULL DEFAULT 0 CHECK (previous_failures >= 0),
    internal_marks DECIMAL(5,2) NULL,
    g1 TINYINT NOT NULL CHECK (g1 BETWEEN 0 AND 20),
    g2 TINYINT NOT NULL CHECK (g2 BETWEEN 0 AND 20),
    g3 TINYINT NOT NULL CHECK (g3 BETWEEN 0 AND 20),
    pass_status VARCHAR(10) NOT NULL,
    grade_band VARCHAR(30) NOT NULL,
    academic_support_needed VARCHAR(5) NOT NULL,
    CONSTRAINT fk_academic_student
        FOREIGN KEY (student_id) REFERENCES Students(student_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 3. Attendance Table (Absences & Attendance Tier Classification)
-- ----------------------------------------------------------------------------
CREATE TABLE Attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    absences INT NOT NULL DEFAULT 0 CHECK (absences >= 0),
    absence_bucket VARCHAR(20) NOT NULL,
    attendance_tier VARCHAR(40) NOT NULL,
    absence_outlier_flag VARCHAR(30) NOT NULL DEFAULT 'Normal',
    CONSTRAINT fk_attendance_student
        FOREIGN KEY (student_id) REFERENCES Students(student_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE INDEX idx_academic_student ON Academic_Records(student_id);
CREATE INDEX idx_academic_g3 ON Academic_Records(g3);
CREATE INDEX idx_attendance_student ON Attendance(student_id);
CREATE INDEX idx_attendance_bucket ON Attendance(absence_bucket);

-- ============================================================================
-- SAMPLE DML OPERATIONS (INSERT, UPDATE, DELETE)
-- Note: Full 395-record population is automated by python/database_manager.py.
-- Below are sample records demonstrating INSERT, UPDATE, and DELETE syntax.
-- ============================================================================

INSERT INTO Students (student_id, student_name, gender, age, school, address_type, family_size, higher_education_goal, internet_access)
VALUES
    ('STU-DEMO-1', NULL, 'F', 18, 'GP', 'U', 'GT3', 'yes', 'no'),
    ('STU-DEMO-2', NULL, 'M', 17, 'GP', 'U', 'LE3', 'yes', 'yes');

INSERT INTO Academic_Records (student_id, subject, study_time, previous_failures, internal_marks, g1, g2, g3, pass_status, grade_band, academic_support_needed)
VALUES
    ('STU-DEMO-1', 'Mathematics', 2, 0, NULL, 5, 6, 6, 'Fail', 'Needs Improvement (1-9)', 'Yes'),
    ('STU-DEMO-2', 'Mathematics', 3, 0, NULL, 15, 16, 16, 'Pass', 'Excellent (16-20)', 'No');

INSERT INTO Attendance (student_id, absences, absence_bucket, attendance_tier, absence_outlier_flag)
VALUES
    ('STU-DEMO-1', 6, '5-9', 'Moderate (5-14 absences)', 'Normal'),
    ('STU-DEMO-2', 2, '0-4', 'Regular (0-4 absences)', 'Normal');

-- UPDATE example: Adjust study_time and grade for demonstration record
UPDATE Academic_Records
SET study_time = 3, g3 = 11, pass_status = 'Pass', grade_band = 'Pass (10-11)'
WHERE student_id = 'STU-DEMO-1';

-- DELETE example: Remove temporary demonstration rows (cascades to child tables)
DELETE FROM Students
WHERE student_id IN ('STU-DEMO-1', 'STU-DEMO-2');

-- ============================================================================
-- ANALYTICAL SQL QUERIES (SELECT, WHERE, GROUP BY, ORDER BY, JOIN, AGGREGATES)
-- ============================================================================

-- Query 1: Overall KPI Summary using Aggregate Functions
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

-- Query 2: Impact of Study Time on Final Grade (GROUP BY + ORDER BY)
SELECT
    ar.study_time,
    COUNT(*) AS student_count,
    ROUND(AVG(ar.g3), 2) AS avg_final_grade,
    MIN(ar.g3) AS min_grade,
    MAX(ar.g3) AS max_grade,
    ROUND(AVG(att.absences), 2) AS avg_absences
FROM Academic_Records ar
JOIN Attendance att ON ar.student_id = att.student_id
GROUP BY ar.study_time
ORDER BY ar.study_time ASC;

-- Query 3: Impact of Previous Failures on Final Grade
SELECT
    ar.previous_failures,
    COUNT(*) AS student_count,
    ROUND(AVG(ar.g3), 2) AS avg_final_grade,
    ROUND(SUM(CASE WHEN ar.g3 >= 10 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS pass_rate_pct
FROM Academic_Records ar
GROUP BY ar.previous_failures
ORDER BY ar.previous_failures ASC;

-- Query 4: Average Final Grade by Absence Bucket
SELECT
    att.absence_bucket,
    COUNT(*) AS student_count,
    ROUND(AVG(att.absences), 2) AS mean_absences,
    ROUND(AVG(ar.g3), 2) AS avg_final_grade
FROM Attendance att
JOIN Academic_Records ar ON att.student_id = ar.student_id
GROUP BY att.absence_bucket
ORDER BY MIN(att.absences) ASC;

-- Query 5: High-Risk Students Requiring Academic Support (WHERE + Multi-Table JOIN)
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
WHERE ar.g3 < 10
   OR ar.previous_failures >= 2
   OR att.absences >= 15
ORDER BY ar.g3 ASC, ar.previous_failures DESC, att.absences DESC;

-- Query 6: Gender & Higher Education Aspiration Breakdown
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
