"""
Run all NEET/JEE SQL queries using DuckDB
"""
import duckdb, pandas as pd

BASE = '/Users/mehekpandey/neet_jee_project/data'
con  = duckdb.connect()

con.execute(f"CREATE TABLE students        AS SELECT * FROM read_csv_auto('{BASE}/students.csv')")
con.execute(f"CREATE TABLE institutes      AS SELECT * FROM read_csv_auto('{BASE}/institutes.csv')")
con.execute(f"CREATE TABLE scores          AS SELECT * FROM read_csv_auto('{BASE}/scores.csv')")
con.execute(f"CREATE TABLE seat_allocations AS SELECT * FROM read_csv_auto('{BASE}/seat_allocations.csv')")

queries = {

"Q1.1 NEET Year-wise Cutoff Trend": """
    SELECT exam_year, exam_type,
           COUNT(*) AS total_students,
           COUNT(CASE WHEN qualified=1 THEN 1 END) AS qualified_count,
           ROUND(AVG(cutoff_score),0) AS avg_cutoff,
           ROUND(MAX(total_score),0) AS topper_score,
           ROUND(COUNT(CASE WHEN qualified=1 THEN 1 END)*100.0/COUNT(*),2) AS pass_rate_pct
    FROM scores WHERE exam_type='NEET'
    GROUP BY exam_year, exam_type ORDER BY exam_year
""",

"Q1.2 State-wise NEET Performance + Rank": """
    SELECT st.state, st.state_tier,
           COUNT(DISTINCT sc.student_id) AS total_aspirants,
           ROUND(AVG(sc.total_score),1) AS avg_score,
           COUNT(CASE WHEN sc.qualified=1 THEN 1 END) AS qualified_count,
           ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*),2) AS qualification_rate,
           RANK() OVER (ORDER BY AVG(sc.total_score) DESC) AS state_rank
    FROM scores sc JOIN students st ON sc.student_id=st.student_id
    WHERE sc.exam_type='NEET'
    GROUP BY st.state, st.state_tier ORDER BY avg_score DESC
""",

"Q1.3 NEET Cutoff YoY Change (LAG)": """
    WITH y AS (
        SELECT exam_year,
               ROUND(AVG(cutoff_score),0) AS avg_cutoff,
               ROUND(MAX(total_score),0) AS top_score
        FROM scores WHERE exam_type='NEET' GROUP BY exam_year
    )
    SELECT exam_year, avg_cutoff, top_score,
           LAG(avg_cutoff) OVER (ORDER BY exam_year) AS prev_cutoff,
           avg_cutoff - LAG(avg_cutoff) OVER (ORDER BY exam_year) AS cutoff_change
    FROM y ORDER BY exam_year
""",

"Q2.1 PERCENT_RANK Percentile + Performance Band": """
    WITH ranked AS (
        SELECT sc.student_id, st.student_name, st.state, st.coaching_type,
               sc.exam_type, sc.exam_year, sc.total_score, sc.air, sc.qualified,
               PERCENT_RANK() OVER (PARTITION BY sc.exam_type, sc.exam_year ORDER BY sc.total_score) AS pct_rank
        FROM scores sc JOIN students st ON sc.student_id=st.student_id
    )
    SELECT student_name, state, coaching_type, exam_type, exam_year,
           total_score, air,
           ROUND(pct_rank*100,2) AS percentile_rank,
           CASE WHEN pct_rank>=0.99 THEN 'Top 1% - IIT/AIIMS'
                WHEN pct_rank>=0.95 THEN 'Top 5% - NIT/Govt Medical'
                WHEN pct_rank>=0.85 THEN 'Top 15% - Good College'
                WHEN pct_rank>=0.70 THEN 'Top 30% - State College'
                ELSE 'Below 70% - Retry'
           END AS performance_band,
           qualified
    FROM ranked ORDER BY exam_year, pct_rank DESC LIMIT 20
""",

"Q2.2 Score Improvement for Repeat Students (LAG)": """
    WITH a AS (
        SELECT sc.student_id, st.student_name, st.coaching_type,
               sc.exam_type, sc.attempt_number, sc.exam_year,
               sc.total_score,
               LAG(sc.total_score) OVER (PARTITION BY sc.student_id, sc.exam_type ORDER BY sc.attempt_number) AS prev_score
        FROM scores sc JOIN students st ON sc.student_id=st.student_id
        WHERE st.total_attempts > 1
    )
    SELECT student_id, student_name, coaching_type, exam_type,
           attempt_number, exam_year, total_score, prev_score,
           total_score - prev_score AS improvement,
           CASE WHEN total_score-prev_score > 50  THEN 'Major Improvement'
                WHEN total_score-prev_score > 20  THEN 'Good Improvement'
                WHEN total_score-prev_score > 0   THEN 'Slight Improvement'
                WHEN total_score-prev_score = 0   THEN 'No Change'
                ELSE 'Declined' END AS label
    FROM a WHERE attempt_number > 1
    ORDER BY improvement DESC LIMIT 15
""",

"Q2.3 Subject-wise Weakness Analysis": """
    SELECT exam_type, exam_year,
           ROUND(AVG(physics_score),1) AS avg_physics,
           ROUND(AVG(chemistry_score),1) AS avg_chemistry,
           ROUND(AVG(biology_score),1) AS avg_biology,
           ROUND(AVG(maths_score),1) AS avg_maths,
           COUNT(*) AS students
    FROM scores
    GROUP BY exam_type, exam_year ORDER BY exam_type, exam_year
""",

"Q3.1 Category-wise Seat Allocation PIVOT": """
    SELECT exam_type, exam_year,
           COUNT(*) AS total_seats,
           COUNT(CASE WHEN category='General' THEN 1 END) AS general,
           COUNT(CASE WHEN category='OBC'     THEN 1 END) AS obc,
           COUNT(CASE WHEN category='SC'      THEN 1 END) AS sc,
           COUNT(CASE WHEN category='ST'      THEN 1 END) AS st,
           COUNT(CASE WHEN category='EWS'     THEN 1 END) AS ews
    FROM seat_allocations
    GROUP BY exam_type, exam_year ORDER BY exam_type, exam_year
""",

"Q4.1 Coaching Institute Rankings": """
    SELECT st.institute_name, st.coaching_type,
           sc.exam_type,
           COUNT(DISTINCT sc.student_id) AS students,
           COUNT(CASE WHEN sc.qualified=1 THEN 1 END) AS qualified,
           ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*),1) AS pass_rate,
           ROUND(AVG(sc.total_score),1) AS avg_score,
           MIN(sc.air) AS best_air_rank,
           RANK() OVER (PARTITION BY sc.exam_type
                        ORDER BY COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*) DESC) AS rank
    FROM scores sc JOIN students st ON sc.student_id=st.student_id
    GROUP BY st.institute_name, st.coaching_type, sc.exam_type
    ORDER BY sc.exam_type, pass_rate DESC LIMIT 20
""",

"Q4.2 Fee vs Results ROI": """
    SELECT CASE WHEN ins.monthly_fee=0 THEN 'Free/Self Study'
                WHEN ins.monthly_fee<=5000  THEN '<5K/month'
                WHEN ins.monthly_fee<=10000 THEN '5K-10K/month'
                WHEN ins.monthly_fee<=20000 THEN '10K-20K/month'
                ELSE '>20K/month' END AS fee_bracket,
           COUNT(*) AS students,
           ROUND(AVG(sc.total_score),1) AS avg_score,
           ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*),2) AS pass_rate
    FROM scores sc
    JOIN students st ON sc.student_id=st.student_id
    JOIN institutes ins ON st.institute_id=ins.institute_id
    GROUP BY 1 ORDER BY avg_score DESC
""",

"Q5.1 Running Pass Rate with Rolling Average": """
    WITH y AS (
        SELECT exam_type, exam_year, COUNT(*) AS total, SUM(qualified) AS passed
        FROM scores GROUP BY exam_type, exam_year
    )
    SELECT exam_type, exam_year, total, passed,
           ROUND(passed*100.0/total,2) AS pass_rate,
           ROUND(AVG(passed*100.0/total) OVER (PARTITION BY exam_type ORDER BY exam_year
                 ROWS BETWEEN 1 PRECEDING AND CURRENT ROW),2) AS rolling_2yr_avg,
           SUM(total)  OVER (PARTITION BY exam_type ORDER BY exam_year) AS cumulative_students
    FROM y ORDER BY exam_type, exam_year
""",

"Q5.4 Top 3 Per State Per Year (DENSE_RANK)": """
    WITH r AS (
        SELECT st.state, sc.exam_year, st.student_name, st.category,
               st.coaching_type, sc.total_score, sc.air, sc.percentile,
               DENSE_RANK() OVER (PARTITION BY st.state, sc.exam_year ORDER BY sc.total_score DESC) AS state_rank
        FROM scores sc JOIN students st ON sc.student_id=st.student_id
        WHERE sc.exam_type='NEET'
    )
    SELECT * FROM r WHERE state_rank <= 3
    ORDER BY exam_year, state, state_rank LIMIT 30
""",

"Q6.1 Executive KPI Summary": """
    SELECT COUNT(DISTINCT sc.student_id) AS total_students,
           COUNT(*) AS total_attempts,
           ROUND(AVG(sc.total_score),1) AS avg_score,
           SUM(sc.qualified) AS total_qualifications,
           ROUND(SUM(sc.qualified)*100.0/COUNT(*),2) AS overall_pass_rate,
           COUNT(DISTINCT sa.allocation_id) AS seats_allocated
    FROM scores sc LEFT JOIN seat_allocations sa ON sc.score_id=sa.score_id
""",

"Q6.3 Study Hours vs Score": """
    SELECT CASE WHEN st.study_hours_per_day < 6  THEN '<6 hrs'
                WHEN st.study_hours_per_day < 8  THEN '6-8 hrs'
                WHEN st.study_hours_per_day < 10 THEN '8-10 hrs'
                WHEN st.study_hours_per_day < 12 THEN '10-12 hrs'
                ELSE '12+ hrs' END AS study_bracket,
           sc.exam_type,
           COUNT(*) AS students,
           ROUND(AVG(sc.total_score),1) AS avg_score,
           ROUND(COUNT(CASE WHEN sc.qualified=1 THEN 1 END)*100.0/COUNT(*),2) AS pass_rate
    FROM scores sc JOIN students st ON sc.student_id=st.student_id
    GROUP BY 1, sc.exam_type ORDER BY sc.exam_type, avg_score DESC
""",
}

print("=" * 65)
print("  NEET / JEE RANK & SCORE ANALYSIS — QUERY RESULTS")
print("=" * 65)

summary = []
for name, sql in queries.items():
    print(f"\n{'─'*65}")
    print(f"  {name}")
    print(f"{'─'*65}")
    df = con.execute(sql).df()
    print(df.to_string(index=False))
    summary.append({'query': name, 'rows': len(df), 'cols': len(df.columns)})

print(f"\n{'='*65}")
print("  ALL QUERIES PASSED ✅")
print(f"{'='*65}")
for r in summary:
    print(f"  ✅  {r['query']:50s} → {r['rows']} rows × {r['cols']} cols")

con.close()
