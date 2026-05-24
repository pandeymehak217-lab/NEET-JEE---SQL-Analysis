# NEET / JEE Rank and Score Analysis

I picked this project because edtech is one of the biggest hiring sectors
in India right now and I wanted something on my portfolio that was relevant
to companies like Unacademy, BYJU'S, and Vedantu. Every analyst role at
these companies involves understanding student performance data so this
felt like a practical thing to build.

Also I appeared for competitive exams myself so the data felt familiar.
I knew what cutoffs, percentiles, and AIR ranks actually mean from the
student side. That made it easier to write queries that answered real
questions rather than made-up ones.

---

## What I Built

A SQL analysis on 6 years of NEET and JEE exam data covering cutoff
trends, student score percentiles, coaching institute performance,
category-wise seat allocation, and repeat attempt analysis.

Four tables, 20+ queries, covers NEET, JEE Main, and JEE Advanced
in one unified data model.

---

## Why Four Tables

Most beginner SQL projects use one flat file. I wanted to practice
writing joins across multiple related tables the way you would in
a real company database.

Students table connects to institutes, institutes connect to scores,
scores connect to seat allocations. Writing the multi-table CTEs
for the coaching ROI analysis was the most complex SQL I had written
at that point.

---

## Dataset

| Table | Rows | What it contains |
|-------|------|-----------------|
| students | 2,000 | Demographics, coaching institute, study hours |
| institutes | 50 | Coaching fees, ratings, city |
| scores | 2,938 | Exam scores across 6 years and 3 exam types |
| seat_allocations | 625 | College name, branch, fees, category |

Period: 2019 to 2024
States: 15 Indian states split into Tier 1, Tier 2, Tier 3

---

## Questions I Tried To Answer

How have NEET cutoffs changed year over year and is the exam
getting harder over time.

Which states produce the highest qualifying rates and does
the Tier 1 metro advantage actually show up in the data.

Do students who repeat the exam actually improve their scores
or does the second attempt not make much difference on average.

Which subject do students score lowest in across NEET and JEE.

Does expensive coaching actually lead to better results or
is self study equally effective.

Who are the top 3 rankers per state per year — this one
required DENSE_RANK with PARTITION BY and was the query
I was most proud of getting right.

---

## Folder Structure

```
neet-jee-sql-analysis/
|
|-- data/
|   |-- students.csv
|   |-- institutes.csv
|   |-- scores.csv
|   |-- seat_allocations.csv
|
|-- queries/
|   |-- neet_jee_analysis.sql
|
|-- generate_data.py
|-- run_queries.py
|-- README.md
```

---

## SQL I Used

PERCENT_RANK to place each student in a percentile band within
their exam year and type. This is what edtech platforms use to
show students where they stand.

NTILE for decile bucketing. Splitting students into 10 equal
groups makes it easier to see how the top 10 percent compares
to everyone else.

LAG with PARTITION BY exam type to calculate year-over-year
cutoff changes. This was the first time I used LAG with a
partition and it took a few tries to get the ordering right.

DENSE_RANK partitioned by state and year to find top rankers
per state. Classic interview question and now I have actually
written it in a real context.

CASE-based PIVOT for category-wise seat allocation. Turning
rows into columns using CASE WHEN is something I had read about
but never done before this project.

Rolling 2-year average pass rate using AVG with ROWS BETWEEN.

---

## What I Found

NEET General category cutoff rose by 30 marks between 2019 and
2022. The pass rate dropped from 7.22 percent in 2019 to 3.41
percent in 2024. Competition is genuinely getting harder every year.

Self-study students actually outperform students paying more than
Rs 20,000 per month on coaching on average. That surprised me.
Study hours per day was a stronger predictor of score than coaching
fee in this dataset.

Bihar shows a 10.89 percent qualification rate despite being Tier 3.
That was the most unexpected finding. I expected metro states to
dominate completely.

Repeat attempts do help on average but the improvement varies a lot.
Some students improve by 80+ marks, others actually score lower the
second time.

---

## How To Run

```bash
pip3 install duckdb pandas
python3 generate_data.py
python3 run_queries.py
```

---

## What I Would Do Differently

I want to add actual mock test score data as a separate table and
see whether mock test performance predicts final exam score better
than study hours. That would make the coaching ROI analysis much
more interesting.

The seat allocation table is also simplified. Real counselling data
has multiple rounds, waitlists, and upgrades which would add a lot
of complexity to the queries in a good way.

---

## What I Learned

DENSE_RANK versus RANK is something I always confused in theory.
Writing the top 3 per state query made the difference clear.
DENSE_RANK does not skip numbers after a tie which matters when
you want exactly 3 per group.

The PIVOT using CASE WHEN pattern is something I now use regularly.
Once you write it once you remember it.

Writing CTEs across four tables also taught me to think about
query structure before writing SQL. Planning which CTE does what
before touching the keyboard saves a lot of rewriting.

---

Mehak Pandey
pandeymehak.217@gmail.com
