-- ================================================================
--  NEET / JEE RANK & SCORE ANALYSIS
--  Advanced SQL Portfolio Project
--  Author  : [Your Name]
--  Tools   : PostgreSQL / MySQL / DuckDB
--  Dataset : 2,000 students | 2,938 exam scores | 6 years (2019-2024)
--  Tables  : students, institutes, scores, seat_allocations
-- ================================================================

-- ──────────────────────────────────────────────────────────────
--  SCHEMA SETUP
-- ──────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS students (
    student_id             VARCHAR(10) PRIMARY KEY,
    student_name           VARCHAR(100),
    age                    INT,
    gender                 CHAR(1),
    state                  VARCHAR(50),
    city                   VARCHAR(50),
    category               VARCHAR(10),
    state_tier             VARCHAR(10),
    school_type            VARCHAR(30),
    family_income_bracket  VARCHAR(10),
    institute_id           VARCHAR(10),
    institute_name         VARCHAR(100),
    coaching_type          VARCHAR(20),
    total_attempts         INT,
    study_hours_per_day    DECIMAL(4,1),
    mock_tests_taken       INT
);

CREATE TABLE IF NOT EXISTS institutes (
    institute_id    VARCHAR(10) PRIMARY KEY,
    institute_name  VARCHAR(100),
    city            VARCHAR(50),
    state           VARCHAR(50),
    institute_type  VARCHAR(20),
    monthly_fee     INT,
    batch_size      INT,
    founded_year    INT,
    rating          DECIMAL(3,1)
);

CREATE TABLE IF NOT EXISTS scores (
    score_id         VARCHAR(10) PRIMARY KEY,
    student_id       VARCHAR(10),
    exam_type        VARCHAR(20),
    exam_year        INT,
    attempt_number   INT,
    total_score      INT,
    physics_score    INT,
    chemistry_score  INT,
    biology_score    INT,
    maths_score      INT,
    percentile       DECIMAL(8,4),
    air              INT,
    category_rank    INT,
    qualified        INT,
    cutoff_score     DECIMAL(8,2),
    score_vs_cutoff  DECIMAL(8,2)
);

CREATE TABLE IF NOT EXISTS seat_allocations (
    allocation_id   VARCHAR(10) PRIMARY KEY,
    student_id      VARCHAR(10),
    score_id        VARCHAR(10),
    exam_type       VARCHAR(20),
    exam_year       INT,
    college_name    VARCHAR(100),
    college_type    VARCHAR(20),
    branch          VARCHAR(50),
    category        VARCHAR(10),
    state           VARCHAR(50),
    round_number    INT,
    fee_per_year    INT,
    hostel_required INT
);


-- ================================================================
--  SECTION 1: STATE-WISE NEET CUTOFF TRENDS OVER 5 YEARS
--  Shows how cutoffs shifted — great for edtech product teams
--  Skills: GROUP BY, YEAR filter, AVG, trend analysis
-- ================================================================

-- Q1.1  Year-wise NEET cutoff trend (actual cutoff scores used)
SELECT
    sc.exam_year,
    sc.exam_type,
    COUNT(*)                                AS total_students,
    COUNT(CASE WHEN sc.qualified=1 THEN 1 END) AS qualified_count,
    ROUND(AVG(sc.cutoff_score), 0)          AS avg_cutoff,
    ROUND(AVG(CASE WHEN sc.qualified=1 THEN sc.total_score END), 0) AS avg_qualified_score,
    ROUND(MAX(sc.total_score), 0)           AS topper_score,
    ROUND(MIN(CASE WHEN sc.qualified=1 THEN sc.total_score END), 0) AS min_qualifying_score,
    ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END) * 100.0 / COUNT(*), 2) AS pass_rate_pct
FROM scores sc
WHERE sc.exam_type = 'NEET'
GROUP BY sc.exam_year, sc.exam_type
ORDER BY sc.exam_year;


-- Q1.2  State-wise average NEET score and qualification rate
-- Reveals which states produce better medical aspirants
SELECT
    st.state,
    st.state_tier,
    COUNT(DISTINCT sc.student_id)           AS total_aspirants,
    ROUND(AVG(sc.total_score), 1)           AS avg_score,
    ROUND(AVG(sc.percentile), 2)            AS avg_percentile,
    COUNT(CASE WHEN sc.qualified=1 THEN 1 END) AS qualified_count,
    ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*), 2) AS qualification_rate,
    ROUND(MAX(sc.total_score), 0)           AS state_topper_score,
    RANK() OVER (ORDER BY AVG(sc.total_score) DESC) AS state_rank_by_score
FROM scores sc
JOIN students st ON sc.student_id = st.student_id
WHERE sc.exam_type = 'NEET'
GROUP BY st.state, st.state_tier
ORDER BY avg_score DESC;


-- Q1.3  NEET cutoff trend year-over-year using LAG()
-- Tracks how difficult the exam has gotten
WITH yearly_cutoffs AS (
    SELECT
        exam_year,
        ROUND(AVG(cutoff_score), 0)     AS avg_cutoff,
        ROUND(AVG(total_score), 0)      AS avg_score,
        ROUND(MAX(total_score), 0)      AS top_score
    FROM scores
    WHERE exam_type = 'NEET'
    GROUP BY exam_year
)
SELECT
    exam_year,
    avg_cutoff,
    avg_score,
    top_score,
    LAG(avg_cutoff) OVER (ORDER BY exam_year)  AS prev_year_cutoff,
    avg_cutoff - LAG(avg_cutoff) OVER (ORDER BY exam_year) AS cutoff_change,
    ROUND(
        (avg_cutoff - LAG(avg_cutoff) OVER (ORDER BY exam_year)) * 100.0
        / NULLIF(LAG(avg_cutoff) OVER (ORDER BY exam_year), 0),
    2) AS cutoff_change_pct
FROM yearly_cutoffs
ORDER BY exam_year;


-- ================================================================
--  SECTION 2: SCORE PERCENTILE CALCULATOR USING PERCENT_RANK()
--  Core analytics for any edtech platform
--  Skills: PERCENT_RANK(), NTILE(), CASE, CTEs
-- ================================================================

-- Q2.1  Full percentile distribution with tier labels
WITH ranked AS (
    SELECT
        sc.student_id,
        st.student_name,
        st.state,
        st.category,
        st.coaching_type,
        sc.exam_type,
        sc.exam_year,
        sc.total_score,
        sc.air,
        sc.qualified,
        PERCENT_RANK() OVER (
            PARTITION BY sc.exam_type, sc.exam_year
            ORDER BY sc.total_score
        ) AS score_percentile,
        NTILE(10) OVER (
            PARTITION BY sc.exam_type, sc.exam_year
            ORDER BY sc.total_score
        ) AS score_decile
    FROM scores sc
    JOIN students st ON sc.student_id = st.student_id
)
SELECT
    student_id,
    student_name,
    state,
    category,
    coaching_type,
    exam_type,
    exam_year,
    total_score,
    air,
    ROUND(score_percentile * 100, 2)    AS percentile_rank,
    score_decile,
    CASE
        WHEN score_percentile >= 0.99 THEN '🏆 Top 1% — IIT/AIIMS Territory'
        WHEN score_percentile >= 0.95 THEN '🥇 Top 5% — NIT/Govt Medical'
        WHEN score_percentile >= 0.85 THEN '🥈 Top 15% — Good College'
        WHEN score_percentile >= 0.70 THEN '🥉 Top 30% — State College'
        WHEN score_percentile >= 0.50 THEN '📘 Above Average'
        ELSE                               '📕 Below Average — Retry'
    END AS performance_band,
    qualified
FROM ranked
ORDER BY exam_year, exam_type, score_percentile DESC;


-- Q2.2  Score improvement analysis for repeat students
-- Shows whether coaching and repeated attempts actually help
WITH attempt_scores AS (
    SELECT
        sc.student_id,
        st.student_name,
        st.coaching_type,
        st.study_hours_per_day,
        st.mock_tests_taken,
        sc.exam_type,
        sc.attempt_number,
        sc.exam_year,
        sc.total_score,
        sc.percentile,
        sc.qualified,
        LAG(sc.total_score) OVER (
            PARTITION BY sc.student_id, sc.exam_type
            ORDER BY sc.attempt_number
        ) AS prev_attempt_score,
        LAG(sc.percentile) OVER (
            PARTITION BY sc.student_id, sc.exam_type
            ORDER BY sc.attempt_number
        ) AS prev_percentile
    FROM scores sc
    JOIN students st ON sc.student_id = st.student_id
    WHERE st.total_attempts > 1
)
SELECT
    student_id,
    student_name,
    coaching_type,
    study_hours_per_day,
    mock_tests_taken,
    exam_type,
    attempt_number,
    exam_year,
    total_score,
    prev_attempt_score,
    total_score - prev_attempt_score          AS score_improvement,
    ROUND(percentile - prev_percentile, 2)    AS percentile_improvement,
    CASE
        WHEN total_score - prev_attempt_score > 50  THEN '🚀 Major Improvement'
        WHEN total_score - prev_attempt_score > 20  THEN '📈 Good Improvement'
        WHEN total_score - prev_attempt_score > 0   THEN '📊 Slight Improvement'
        WHEN total_score - prev_attempt_score = 0   THEN '➡️ No Change'
        ELSE                                             '📉 Declined'
    END AS improvement_label,
    -- Did they finally qualify?
    MAX(qualified) OVER (PARTITION BY student_id, exam_type) AS eventually_qualified
FROM attempt_scores
WHERE attempt_number > 1
ORDER BY score_improvement DESC;


-- Q2.3  Subject-wise weakness analysis — where do students lose marks?
-- Invaluable for edtech content teams to know what to improve
SELECT
    sc.exam_type,
    sc.exam_year,
    ROUND(AVG(sc.physics_score), 1)     AS avg_physics,
    ROUND(AVG(sc.chemistry_score), 1)   AS avg_chemistry,
    ROUND(AVG(sc.biology_score), 1)     AS avg_biology,
    ROUND(AVG(sc.maths_score), 1)       AS avg_maths,
    -- Which subject has lowest average (weakness)
    CASE
        WHEN sc.exam_type = 'NEET' THEN
            CASE
                WHEN AVG(sc.physics_score) < AVG(sc.chemistry_score)
                 AND AVG(sc.physics_score) < AVG(sc.biology_score)
                THEN 'Physics is weakest'
                WHEN AVG(sc.chemistry_score) < AVG(sc.biology_score)
                THEN 'Chemistry is weakest'
                ELSE 'Biology is weakest'
            END
        ELSE
            CASE
                WHEN AVG(sc.physics_score) < AVG(sc.chemistry_score)
                 AND AVG(sc.physics_score) < AVG(sc.maths_score)
                THEN 'Physics is weakest'
                WHEN AVG(sc.chemistry_score) < AVG(sc.maths_score)
                THEN 'Chemistry is weakest'
                ELSE 'Maths is weakest'
            END
    END AS weakest_subject,
    COUNT(*) AS student_count
FROM scores sc
GROUP BY sc.exam_type, sc.exam_year
ORDER BY sc.exam_type, sc.exam_year;


-- ================================================================
--  SECTION 3: CATEGORY-WISE SEAT ALLOCATION WITH PIVOT LOGIC
--  Reveals reservation system impact on college admissions
--  Skills: CASE-based PIVOT, GROUP BY, window functions
-- ================================================================

-- Q3.1  Category-wise seat allocation PIVOT
-- Classic pivot using CASE WHEN — favourite interview question
SELECT
    exam_type,
    exam_year,
    COUNT(*)                                                    AS total_seats,
    COUNT(CASE WHEN category = 'General' THEN 1 END)           AS general_seats,
    COUNT(CASE WHEN category = 'OBC'     THEN 1 END)           AS obc_seats,
    COUNT(CASE WHEN category = 'SC'      THEN 1 END)           AS sc_seats,
    COUNT(CASE WHEN category = 'ST'      THEN 1 END)           AS st_seats,
    COUNT(CASE WHEN category = 'EWS'     THEN 1 END)           AS ews_seats,
    -- Percentage breakdown
    ROUND(COUNT(CASE WHEN category='General' THEN 1 END)*100.0/COUNT(*),1) AS general_pct,
    ROUND(COUNT(CASE WHEN category='OBC'     THEN 1 END)*100.0/COUNT(*),1) AS obc_pct,
    ROUND(COUNT(CASE WHEN category='SC'      THEN 1 END)*100.0/COUNT(*),1) AS sc_pct,
    ROUND(COUNT(CASE WHEN category='ST'      THEN 1 END)*100.0/COUNT(*),1) AS st_pct
FROM seat_allocations
GROUP BY exam_type, exam_year
ORDER BY exam_type, exam_year;


-- Q3.2  College type allocation by category
-- Shows which categories get into government vs private colleges
SELECT
    sa.category,
    sa.college_type,
    COUNT(*)                                AS allocated_seats,
    ROUND(AVG(sc.total_score), 1)          AS avg_score_admitted,
    ROUND(AVG(sa.fee_per_year), 0)         AS avg_annual_fee,
    ROUND(AVG(sc.air), 0)                  AS avg_air_rank,
    COUNT(*)*100.0/SUM(COUNT(*)) OVER (PARTITION BY sa.category) AS pct_within_category
FROM seat_allocations sa
JOIN scores sc ON sa.score_id = sc.score_id
GROUP BY sa.category, sa.college_type
ORDER BY sa.category, allocated_seats DESC;


-- Q3.3  Branch preference analysis — what do top rankers choose?
SELECT
    sa.exam_type,
    sa.branch,
    COUNT(*)                               AS students_enrolled,
    ROUND(AVG(sc.total_score), 1)          AS avg_entry_score,
    ROUND(AVG(sc.air), 0)                  AS avg_air_rank,
    ROUND(MIN(sc.total_score), 0)          AS lowest_entry_score,
    RANK() OVER (
        PARTITION BY sa.exam_type
        ORDER BY AVG(sc.air)               -- Lower AIR = more competitive branch
    ) AS branch_competitiveness_rank
FROM seat_allocations sa
JOIN scores sc ON sa.score_id = sc.score_id
GROUP BY sa.exam_type, sa.branch
ORDER BY sa.exam_type, avg_air_rank;


-- ================================================================
--  SECTION 4: COACHING INSTITUTE IMPACT ANALYSIS
--  Top coaching institutes by student AIR — GROUP BY + RANK
--  Skills: RANK(), GROUP BY, PARTITION, CTEs
-- ================================================================

-- Q4.1  Coaching institute performance ranking
-- Which institutes produce the most top rankers?
WITH inst_performance AS (
    SELECT
        st.institute_name,
        st.coaching_type,
        ins.monthly_fee,
        ins.rating,
        sc.exam_type,
        COUNT(DISTINCT sc.student_id)          AS total_students,
        COUNT(CASE WHEN sc.qualified=1 THEN 1 END) AS qualified_count,
        ROUND(AVG(sc.total_score), 1)          AS avg_score,
        ROUND(AVG(sc.air), 0)                  AS avg_air,
        MIN(sc.air)                            AS best_air,  -- Lower = better
        COUNT(CASE WHEN sc.air <= 1000 THEN 1 END)  AS top_1000_rankers,
        COUNT(CASE WHEN sc.air <= 10000 THEN 1 END) AS top_10000_rankers
    FROM scores sc
    JOIN students st ON sc.student_id = st.student_id
    JOIN institutes ins ON st.institute_id = ins.institute_id
    GROUP BY st.institute_name, st.coaching_type, ins.monthly_fee, ins.rating, sc.exam_type
)
SELECT
    institute_name,
    coaching_type,
    monthly_fee,
    rating,
    exam_type,
    total_students,
    qualified_count,
    ROUND(qualified_count*100.0/NULLIF(total_students,0), 1) AS qualification_rate_pct,
    avg_score,
    avg_air,
    best_air,
    top_1000_rankers,
    top_10000_rankers,
    RANK() OVER (
        PARTITION BY exam_type
        ORDER BY qualified_count*100.0/NULLIF(total_students,0) DESC
    ) AS qualification_rank,
    RANK() OVER (
        PARTITION BY exam_type
        ORDER BY avg_air                  -- Lower avg AIR = better
    ) AS air_rank
FROM inst_performance
ORDER BY exam_type, qualification_rate_pct DESC;


-- Q4.2  ROI analysis — fee vs result quality
-- Does expensive coaching actually deliver better results?
SELECT
    CASE
        WHEN ins.monthly_fee = 0      THEN 'Free/Self Study'
        WHEN ins.monthly_fee <= 5000  THEN '< ₹5K/month'
        WHEN ins.monthly_fee <= 10000 THEN '₹5K-10K/month'
        WHEN ins.monthly_fee <= 20000 THEN '₹10K-20K/month'
        ELSE                               '> ₹20K/month'
    END AS fee_bracket,
    COUNT(DISTINCT sc.student_id)          AS total_students,
    ROUND(AVG(sc.total_score), 1)          AS avg_score,
    ROUND(AVG(sc.percentile), 2)           AS avg_percentile,
    ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*), 2) AS qualification_rate,
    ROUND(AVG(sc.air), 0)                  AS avg_air_rank
FROM scores sc
JOIN students st ON sc.student_id = st.student_id
JOIN institutes ins ON st.institute_id = ins.institute_id
GROUP BY
    CASE
        WHEN ins.monthly_fee = 0      THEN 'Free/Self Study'
        WHEN ins.monthly_fee <= 5000  THEN '< ₹5K/month'
        WHEN ins.monthly_fee <= 10000 THEN '₹5K-10K/month'
        WHEN ins.monthly_fee <= 20000 THEN '₹10K-20K/month'
        ELSE                               '> ₹20K/month'
    END
ORDER BY avg_score DESC;


-- ================================================================
--  SECTION 5: ADVANCED WINDOW FUNCTION QUERIES
--  The queries that separate average from great SQL analysts
-- ================================================================

-- Q5.1  Running pass rate by year and exam type
-- Tracks whether qualifying is getting harder over time
WITH yearly AS (
    SELECT
        exam_type,
        exam_year,
        COUNT(*)                                   AS total,
        SUM(qualified)                             AS passed
    FROM scores
    GROUP BY exam_type, exam_year
)
SELECT
    exam_type,
    exam_year,
    total,
    passed,
    ROUND(passed*100.0/total, 2)                   AS pass_rate,
    ROUND(AVG(passed*100.0/total) OVER (
        PARTITION BY exam_type
        ORDER BY exam_year
        ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
    ), 2)                                          AS rolling_2yr_pass_rate,
    SUM(total)   OVER (PARTITION BY exam_type ORDER BY exam_year) AS cumulative_students,
    SUM(passed)  OVER (PARTITION BY exam_type ORDER BY exam_year) AS cumulative_passed
FROM yearly
ORDER BY exam_type, exam_year;


-- Q5.2  Gender gap analysis — score difference by gender across years
SELECT
    sc.exam_type,
    sc.exam_year,
    st.gender,
    COUNT(*)                                   AS student_count,
    ROUND(AVG(sc.total_score), 1)             AS avg_score,
    ROUND(AVG(sc.percentile), 2)              AS avg_percentile,
    ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*), 2) AS qualification_rate,
    -- Gender gap using window function
    ROUND(AVG(sc.total_score) -
        AVG(AVG(sc.total_score)) OVER (PARTITION BY sc.exam_type, sc.exam_year),
    2) AS score_gap_from_avg
FROM scores sc
JOIN students st ON sc.student_id = st.student_id
GROUP BY sc.exam_type, sc.exam_year, st.gender
ORDER BY sc.exam_type, sc.exam_year, st.gender;


-- Q5.3  Family income impact on exam performance
-- Critical insight for scholarship/access programs
SELECT
    st.family_income_bracket,
    sc.exam_type,
    COUNT(DISTINCT sc.student_id)             AS students,
    ROUND(AVG(sc.total_score), 1)             AS avg_score,
    ROUND(AVG(sc.study_hours_per_day), 1)     AS avg_study_hours,  -- Note: from students table
    ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*), 2) AS qualification_rate,
    ROUND(AVG(sc.air), 0)                     AS avg_rank,
    -- Relative to overall average
    ROUND(AVG(sc.total_score) -
        AVG(AVG(sc.total_score)) OVER (PARTITION BY sc.exam_type),
    1) AS score_vs_overall_avg
FROM scores sc
JOIN students st ON sc.student_id = st.student_id
GROUP BY st.family_income_bracket, sc.exam_type
ORDER BY sc.exam_type,
    CASE st.family_income_bracket
        WHEN '<2L'   THEN 1
        WHEN '2-5L'  THEN 2
        WHEN '5-10L' THEN 3
        WHEN '10-20L'THEN 4
        WHEN '>20L'  THEN 5
    END;


-- Q5.4  Top 10 rankers per state per year (dense_rank)
-- A classic interview question — top N per group
WITH state_ranks AS (
    SELECT
        st.state,
        sc.exam_year,
        sc.exam_type,
        st.student_name,
        st.category,
        st.coaching_type,
        sc.total_score,
        sc.air,
        sc.percentile,
        DENSE_RANK() OVER (
            PARTITION BY st.state, sc.exam_year, sc.exam_type
            ORDER BY sc.total_score DESC
        ) AS state_rank
    FROM scores sc
    JOIN students st ON sc.student_id = st.student_id
    WHERE sc.exam_type = 'NEET'
)
SELECT *
FROM state_ranks
WHERE state_rank <= 3        -- Top 3 per state per year
ORDER BY exam_year, state, state_rank;


-- ================================================================
--  SECTION 6: EXECUTIVE KPI DASHBOARD
--  The 5 numbers every edtech CEO wants to see
-- ================================================================

-- Q6.1  Overall platform summary
SELECT
    COUNT(DISTINCT sc.student_id)             AS total_students,
    COUNT(*)                                  AS total_exam_attempts,
    ROUND(AVG(sc.total_score), 1)             AS avg_score,
    SUM(sc.qualified)                         AS total_qualifications,
    ROUND(SUM(sc.qualified)*100.0/COUNT(*), 2) AS overall_pass_rate,
    COUNT(DISTINCT sa.allocation_id)          AS seats_allocated,
    COUNT(DISTINCT sa.college_name)           AS colleges_represented,
    ROUND(AVG(sa.fee_per_year), 0)            AS avg_college_fee
FROM scores sc
LEFT JOIN seat_allocations sa ON sc.score_id = sa.score_id;


-- Q6.2  Exam difficulty index per year
-- Combined metric: pass rate + avg score + topper score
WITH yearly AS (
    SELECT
        exam_type,
        exam_year,
        ROUND(AVG(total_score), 1)                     AS avg_score,
        ROUND(AVG(total_score)*100.0/MAX(total_score+1),1) AS score_ratio,
        ROUND(SUM(qualified)*100.0/COUNT(*), 2)        AS pass_rate,
        MAX(total_score)                               AS topper_score
    FROM scores
    GROUP BY exam_type, exam_year
)
SELECT *,
    -- Difficulty index: lower pass rate + lower avg score = harder
    ROUND(100 - ((pass_rate + score_ratio) / 2), 2) AS difficulty_index,
    RANK() OVER (PARTITION BY exam_type ORDER BY pass_rate) AS hardest_year_rank
FROM yearly
ORDER BY exam_type, exam_year;


-- Q6.3  Study hours vs score correlation buckets
-- Data to prove: more study hours → better scores
SELECT
    CASE
        WHEN st.study_hours_per_day < 6  THEN '< 6 hrs'
        WHEN st.study_hours_per_day < 8  THEN '6-8 hrs'
        WHEN st.study_hours_per_day < 10 THEN '8-10 hrs'
        WHEN st.study_hours_per_day < 12 THEN '10-12 hrs'
        ELSE                                  '12+ hrs'
    END AS study_bracket,
    sc.exam_type,
    COUNT(*)                                   AS students,
    ROUND(AVG(sc.total_score), 1)             AS avg_score,
    ROUND(AVG(sc.percentile), 2)              AS avg_percentile,
    ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*), 2) AS pass_rate,
    ROUND(AVG(st.mock_tests_taken), 0)        AS avg_mock_tests
FROM scores sc
JOIN students st ON sc.student_id = st.student_id
GROUP BY
    CASE
        WHEN st.study_hours_per_day < 6  THEN '< 6 hrs'
        WHEN st.study_hours_per_day < 8  THEN '6-8 hrs'
        WHEN st.study_hours_per_day < 10 THEN '8-10 hrs'
        WHEN st.study_hours_per_day < 12 THEN '10-12 hrs'
        ELSE                                  '12+ hrs'
    END,
    sc.exam_type
ORDER BY sc.exam_type, avg_score DESC;
