# 🎓 NEET / JEE Rank & Score Analysis
### Advanced SQL Portfolio Project | Data Analyst | 2025

[![SQL](https://img.shields.io/badge/SQL-PostgreSQL%20%7C%20DuckDB-blue)]()
[![Dataset](https://img.shields.io/badge/Dataset-2%2C938%20Exam%20Records-green)]()
[![Years](https://img.shields.io/badge/Period-2019--2024-orange)]()
[![Tables](https://img.shields.io/badge/Tables-4-purple)]()
[![Queries](https://img.shields.io/badge/SQL%20Queries-20%2B-red)]()

---

## 📌 Project Overview

**Business Context:**  
India's edtech market is worth $10B+. Platforms like BYJU'S, Unacademy, and Vedantu
need deep analytics on NEET/JEE performance to personalise learning, allocate resources,
and drive student outcomes. This project delivers exactly that — a production-grade SQL
analytics pipeline on 6 years of national entrance exam data.

**Why this impresses recruiters:**
- 4 related tables with realistic relationships (not just one flat file)
- 20+ advanced SQL queries covering every concept interviewers test
- Real business context — every query answers a question a product team would actually ask
- Covers NEET, JEE Main, and JEE Advanced in one unified model

---

## 🗂️ Dataset

| Table | Rows | Description |
|-------|------|-------------|
| `students` | 2,000 | Demographics, coaching, study habits |
| `institutes` | 50 | Coaching institutes with fees and ratings |
| `scores` | 2,938 | Exam scores across 6 years, 3 exam types |
| `seat_allocations` | 625 | College admissions with branch and fees |

**Period:** 2019 – 2024  
**Exam Types:** NEET · JEE Main · JEE Advanced  
**States:** 15 Indian states across Tier 1/2/3

---

## 🎯 Business Questions Answered

| # | Question | SQL Concept |
|---|----------|------------|
| 1 | How have NEET cutoffs changed over 5 years? | GROUP BY, AVG, trend |
| 2 | Which states produce the best medical aspirants? | JOIN, RANK() |
| 3 | Is the exam getting harder year-over-year? | LAG(), CTE |
| 4 | What percentile band does a student fall in? | PERCENT_RANK(), NTILE() |
| 5 | Do repeat attempts actually improve scores? | LAG(), PARTITION |
| 6 | Which subject do students score lowest in? | Conditional AVG, CASE |
| 7 | How are seats distributed across categories? | PIVOT with CASE WHEN |
| 8 | Which coaching institute has best results? | RANK(), GROUP BY |
| 9 | Does expensive coaching = better results? | Fee bracket analysis |
| 10 | How does pass rate trend over 6 years? | Rolling average, SUM OVER |
| 11 | Who are the top 3 rankers per state per year? | DENSE_RANK(), PARTITION |
| 12 | Does studying more hours actually help? | Bucket analysis, CASE |
| 13 | What is the overall platform KPI summary? | Multi-table aggregation |

---

## 🔑 Key Findings

### 📉 Cutoff Trends
- NEET cutoff for General category **rose by 30 marks** from 2019→2022 (622→655)
- 2024 shows a slight dip — possibly reflecting paper difficulty changes
- **Pass rate declining**: from 7.22% (2019) to 3.41% (2024) — competition is intensifying

### 🗺️ State Performance
- **Delhi, Tamil Nadu, Telangana** top the rankings — metro advantage is real
- **Bihar** surprises with 10.89% qualification rate despite being Tier 3
- Tier 1 states average ~475 score vs Tier 3 average ~441

### 🏫 Coaching ROI
- **Self-study students** score highest on average (335.7) — quality > cost
- Coaching fee does NOT linearly correlate with results
- **Study hours matter more**: 12+ hrs/day students score 30+ marks above <6 hrs students

### 📊 Category Analysis
- General category dominates JEE Advanced allocations (40%+)
- ST/SC students show strong representation in NEET government college admissions
- OBC students have improving qualification rates year-over-year

---

## 💻 SQL Concepts Used

```
✅ PERCENT_RANK()           ✅ DENSE_RANK() / RANK()
✅ NTILE() — decile buckets ✅ LAG() — year-over-year comparison
✅ PARTITION BY             ✅ PIVOT with CASE WHEN
✅ Rolling averages         ✅ Running totals
✅ Multi-table CTEs         ✅ Cumulative SUM() OVER
✅ Conditional aggregation  ✅ Score improvement tracking
✅ Statistical analysis     ✅ Bracket/bucket analysis
```

---

## 🚀 How to Run

### Option 1: DuckDB (Zero Setup — Recommended)
```bash
pip install duckdb pandas
python generate_data.py   # Creates all 4 CSV files
python run_queries.py     # Runs all 13 queries
```

### Option 2: PostgreSQL
```bash
psql -d your_db -f queries/neet_jee_analysis.sql
# Then COPY data from CSVs
```

---

## 📁 Project Structure

```
neet-jee-sql-analysis/
│
├── data/
│   ├── students.csv          # 2,000 students
│   ├── institutes.csv        # 50 coaching institutes
│   ├── scores.csv            # 2,938 exam scores
│   └── seat_allocations.csv  # 625 college admissions
│
├── queries/
│   └── neet_jee_analysis.sql # 20+ SQL queries, 6 sections
│
├── generate_data.py          # Realistic data generator
├── run_queries.py            # Execute all queries via DuckDB
└── README.md
```

---

## 📝 Resume Bullet Points

> - Built **advanced SQL analytics pipeline** on 2,938 NEET/JEE exam records (2019–2024) across 4 related tables using CTEs, Window Functions, and PIVOT logic
> - Implemented **score percentile engine** using PERCENT_RANK() and NTILE() partitioned by exam type and year, categorising 2,000 students into performance bands (Top 1%/5%/15%/30%)
> - Tracked **year-over-year cutoff trends** using LAG() window function, revealing NEET General cutoff rose 33 marks (2019→2022) with declining pass rates from 7.22% to 3.41%
> - Designed **category-wise seat allocation PIVOT** using CASE WHEN to analyse reservation quota distribution across General/OBC/SC/ST/EWS for 625 college admissions
> - Ranked **50 coaching institutes** using RANK() and PARTITION BY to identify top performers by qualification rate and average AIR — revealed self-study students outperform ₹20K+/month coaching
> - Built **Top-N per group query** using DENSE_RANK() PARTITION BY state and year to surface top 3 rankers across 15 states — a classic recruiter interview question

---

## 🛠️ Tools

| Tool | Use |
|------|-----|
| SQL (PostgreSQL syntax) | All 20+ analysis queries |
| DuckDB | Local SQL engine, no server needed |
| Python + Pandas | Realistic dataset generation |
| GitHub | Portfolio hosting |

---

## 👤 Author

**[Your Name]** — Fresher Data Analyst  
📧 your.email@gmail.com | 🔗 LinkedIn | 💻 GitHub

*Dataset is synthetically generated to simulate real NEET/JEE exam patterns based on publicly available cutoff data.*

---
⭐ *Star this repo if it helped you!*
