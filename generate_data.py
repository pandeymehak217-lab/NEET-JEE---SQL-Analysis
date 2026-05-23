"""
Generate a realistic NEET/JEE dataset
Tables: students, exams, scores, coaching_institutes, seat_allocation
"""
import pandas as pd
import random
from datetime import datetime, date, timedelta

random.seed(42)

# ── Config ──────────────────────────────────────────────
N_STUDENTS   = 2000
N_INSTITUTES = 50
YEARS        = [2019, 2020, 2021, 2022, 2023, 2024]

# ── Reference Data ──────────────────────────────────────
STATES = [
    'Maharashtra', 'Rajasthan', 'Andhra Pradesh', 'Telangana', 'Tamil Nadu',
    'Karnataka', 'Delhi', 'Uttar Pradesh', 'Gujarat', 'Kerala',
    'West Bengal', 'Bihar', 'Madhya Pradesh', 'Punjab', 'Haryana'
]

STATE_TIERS = {
    'Rajasthan': 'Tier1',      # Kota coaching hub
    'Delhi': 'Tier1',
    'Andhra Pradesh': 'Tier1', # Strong NEET culture
    'Telangana': 'Tier1',
    'Tamil Nadu': 'Tier1',
    'Maharashtra': 'Tier2',
    'Karnataka': 'Tier2',
    'Kerala': 'Tier2',
    'Gujarat': 'Tier2',
    'Uttar Pradesh': 'Tier2',
    'West Bengal': 'Tier3',
    'Bihar': 'Tier3',
    'Madhya Pradesh': 'Tier3',
    'Punjab': 'Tier3',
    'Haryana': 'Tier3',
}

CITIES = {
    'Rajasthan': ['Kota', 'Jaipur', 'Jodhpur'],
    'Delhi': ['New Delhi', 'Dwarka', 'Rohini'],
    'Andhra Pradesh': ['Vijayawada', 'Visakhapatnam', 'Guntur'],
    'Telangana': ['Hyderabad', 'Warangal', 'Karimnagar'],
    'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai'],
    'Maharashtra': ['Mumbai', 'Pune', 'Nagpur'],
    'Karnataka': ['Bengaluru', 'Mysuru', 'Hubli'],
    'Kerala': ['Kochi', 'Thiruvananthapuram', 'Kozhikode'],
    'Gujarat': ['Ahmedabad', 'Surat', 'Vadodara'],
    'Uttar Pradesh': ['Lucknow', 'Allahabad', 'Varanasi'],
    'West Bengal': ['Kolkata', 'Howrah', 'Durgapur'],
    'Bihar': ['Patna', 'Gaya', 'Muzaffarpur'],
    'Madhya Pradesh': ['Bhopal', 'Indore', 'Gwalior'],
    'Punjab': ['Chandigarh', 'Ludhiana', 'Amritsar'],
    'Haryana': ['Gurugram', 'Faridabad', 'Hisar'],
}

CATEGORIES = ['General', 'OBC', 'SC', 'ST', 'EWS']
CAT_WEIGHTS = [40, 27, 15, 8, 10]

COACHING_NAMES = [
    'Allen Career Institute', 'Resonance', 'FIITJEE', 'Aakash Institute',
    'Narayana', 'Sri Chaitanya', 'Vibrant Academy', 'Bansal Classes',
    'Motion IIT JEE', 'Career Point', 'Brilliant Study Centre',
    'BASE Institute', 'Lakshya Institute', 'Vidyamandir Classes',
    'IITian\'s Pace', 'Nucleus Education', 'PW (Physics Wallah)',
    'Unacademy', 'BYJU\'S', 'Vedantu', 'Self Study', 'School Only',
    'Local Coaching', 'Online Only', 'Toppr'
] + [f'Regional Institute {i}' for i in range(1, 26)]

EXAM_TYPES = ['NEET', 'JEE_Main', 'JEE_Advanced']

MEDICAL_COLLEGES = [
    'AIIMS Delhi', 'AIIMS Mumbai', 'AIIMS Bhopal', 'AIIMS Jodhpur',
    'Maulana Azad Medical College', 'Grant Medical College',
    'Seth GS Medical College', 'KMC Manipal', 'Kasturba Medical College',
    'Christian Medical College Vellore', 'JIPMER Puducherry',
    'BJ Medical College Pune', 'Government Medical College Nagpur',
    'SMS Medical College Jaipur', 'Gandhi Medical College Hyderabad',
    'Stanley Medical College Chennai', 'Government Medical College Kozhikode',
    'VMMC New Delhi', 'Lady Hardinge Medical College', 'RNT Medical College'
]

ENGINEERING_COLLEGES = [
    'IIT Bombay', 'IIT Delhi', 'IIT Madras', 'IIT Kanpur', 'IIT Kharagpur',
    'IIT Roorkee', 'IIT Guwahati', 'IIT Hyderabad', 'IIT BHU', 'IIT Indore',
    'NIT Trichy', 'NIT Warangal', 'NIT Surathkal', 'NIT Calicut',
    'BITS Pilani', 'BITS Goa', 'BITS Hyderabad',
    'VIT Vellore', 'Manipal Institute of Technology', 'SRM Institute',
    'Government College of Engineering Pune', 'COEP Pune'
]

BRANCHES = {
    'NEET': ['MBBS', 'BDS', 'BAMS', 'BHMS', 'B.V.Sc'],
    'JEE_Main': ['Computer Science', 'Electronics', 'Mechanical', 'Civil', 'Chemical', 'Electrical'],
    'JEE_Advanced': ['Computer Science', 'Electronics', 'Mechanical', 'Civil', 'Chemical', 'Electrical', 'Engineering Physics']
}

CUTOFFS = {
    'NEET': {
        'General': 720, 'OBC': 640, 'SC': 560, 'ST': 520, 'EWS': 640,
        'AIIMS': 680, 'Government_Medical': 580
    },
    'JEE_Main': {
        'General': 89.0, 'OBC': 74.0, 'SC': 54.0, 'ST': 44.0, 'EWS': 78.0
    },
    'JEE_Advanced': {
        'General': 90, 'OBC': 80, 'SC': 65, 'ST': 60, 'EWS': 85
    }
}

# Year-wise NEET cutoff trends (actual approximate data)
NEET_CUTOFFS_BY_YEAR = {
    2019: {'General': 701, 'OBC': 616, 'SC': 531, 'ST': 469},
    2020: {'General': 720, 'OBC': 634, 'SC': 549, 'ST': 485},
    2021: {'General': 720, 'OBC': 634, 'SC': 549, 'ST': 485},
    2022: {'General': 715, 'OBC': 628, 'SC': 545, 'ST': 480},
    2023: {'General': 720, 'OBC': 638, 'SC': 555, 'ST': 490},
    2024: {'General': 720, 'OBC': 642, 'SC': 558, 'ST': 493},
}

first_names = [
    'Aarav','Aditi','Aditya','Akash','Ananya','Anjali','Arjun','Deepika',
    'Divya','Ishaan','Isha','Karan','Kavya','Meera','Mihir','Nisha',
    'Priya','Rahul','Riya','Rohit','Sanjay','Shreya','Siddharth','Sneha',
    'Tanvi','Utkarsh','Varun','Vikram','Yash','Zara','Arnav','Bhavya',
    'Chirag','Dhruv','Esha','Farhan','Gaurav','Harsha','Ira','Jay'
]
last_names = [
    'Sharma','Patel','Singh','Gupta','Kumar','Verma','Joshi','Nair',
    'Reddy','Mehta','Shah','Iyer','Pillai','Rao','Malhotra','Agarwal',
    'Banerjee','Chatterjee','Mishra','Pandey','Trivedi','Desai','Kapoor',
    'Saxena','Tiwari','Yadav','Bose','Das','Menon','Krishnan'
]

# ── Generate Coaching Institutes ─────────────────────────
institutes = []
for i, name in enumerate(COACHING_NAMES[:N_INSTITUTES], 1):
    state = random.choice(STATES)
    institutes.append({
        'institute_id': f'INS{i:03d}',
        'institute_name': name,
        'city': random.choice(CITIES[state]),
        'state': state,
        'institute_type': random.choices(
            ['Premium', 'Mid-Range', 'Budget', 'Online'],
            weights=[20, 35, 30, 15])[0],
        'monthly_fee': random.choice([5000, 8000, 12000, 15000, 20000, 25000, 30000, 0]),
        'batch_size': random.randint(20, 120),
        'founded_year': random.randint(1995, 2018),
        'rating': round(random.uniform(3.0, 5.0), 1),
    })
institutes_df = pd.DataFrame(institutes)

# ── Generate Students ────────────────────────────────────
students = []
for sid in range(1, N_STUDENTS + 1):
    state = random.choice(STATES)
    category = random.choices(CATEGORIES, weights=CAT_WEIGHTS)[0]
    state_tier = STATE_TIERS[state]

    # Family income affects coaching quality
    family_income = random.choices(
        ['<2L', '2-5L', '5-10L', '10-20L', '>20L'],
        weights=[15, 25, 30, 20, 10])[0]

    # School type
    school_type = random.choices(
        ['Government', 'Private', 'Navodaya/KV', 'CBSE Private', 'State Board Private'],
        weights=[30, 20, 10, 25, 15])[0]

    # Coaching institute
    institute = random.choice(institutes)

    # Attempts (some students repeat)
    attempts = random.choices([1, 2, 3], weights=[60, 30, 10])[0]

    students.append({
        'student_id': f'STU{sid:04d}',
        'student_name': f'{random.choice(first_names)} {random.choice(last_names)}',
        'age': random.randint(16, 22),
        'gender': random.choices(['M', 'F'], weights=[55, 45])[0],
        'state': state,
        'city': random.choice(CITIES[state]),
        'category': category,
        'state_tier': state_tier,
        'school_type': school_type,
        'family_income_bracket': family_income,
        'institute_id': institute['institute_id'],
        'institute_name': institute['institute_name'],
        'coaching_type': institute['institute_type'],
        'total_attempts': attempts,
        'study_hours_per_day': round(random.uniform(4, 14), 1),
        'mock_tests_taken': random.randint(5, 80),
    })
students_df = pd.DataFrame(students)

# ── Generate Exam Scores ─────────────────────────────────
scores = []
score_id = 1

for _, student in students_df.iterrows():
    exam_type = random.choices(
        EXAM_TYPES, weights=[50, 35, 15])[0]

    n_attempts = student['total_attempts']
    base_year = random.choice(YEARS[:-n_attempts+1] if n_attempts > 1 else YEARS)

    # Score improves with attempts and study hours
    for attempt in range(1, n_attempts + 1):
        year = base_year + (attempt - 1)
        if year > 2024:
            break

        # Base score influenced by multiple factors
        state_bonus = {'Tier1': 15, 'Tier2': 5, 'Tier3': -5}[student['state_tier']]
        coaching_bonus = {'Premium': 20, 'Mid-Range': 10, 'Budget': 0, 'Online': 5}[student['coaching_type']]
        study_bonus = (student['study_hours_per_day'] - 8) * 3
        mock_bonus = min(student['mock_tests_taken'] * 0.5, 20)
        attempt_bonus = (attempt - 1) * 15  # Improves with attempts
        income_bonus = {'<2L': -10, '2-5L': -5, '5-10L': 0, '10-20L': 8, '>20L': 15}[student['family_income_bracket']]

        if exam_type == 'NEET':
            max_score = 720
            base = random.gauss(420, 90)
            score = min(max_score, max(0, base + state_bonus + coaching_bonus +
                                      study_bonus + mock_bonus + attempt_bonus + income_bonus))
            score = round(score)
            physics_score   = round(score * random.uniform(0.28, 0.38))
            chemistry_score = round(score * random.uniform(0.28, 0.38))
            biology_score   = score - physics_score - chemistry_score
            biology_score   = max(0, min(180, biology_score))

            # Cutoff for year
            year_cutoff = NEET_CUTOFFS_BY_YEAR.get(year, NEET_CUTOFFS_BY_YEAR[2024])
            cat_cutoff  = year_cutoff.get(student['category'], year_cutoff['General'])
            qualified   = 1 if score >= cat_cutoff else 0
            percentile  = round(min(99.99, max(0.01, (score / max_score) * 100 +
                                              random.gauss(0, 2))), 4)
            air         = int((1 - percentile/100) * 180000) + random.randint(1, 500)

            scores.append({
                'score_id':        f'SC{score_id:06d}',
                'student_id':      student['student_id'],
                'exam_type':       exam_type,
                'exam_year':       year,
                'attempt_number':  attempt,
                'total_score':     score,
                'physics_score':   physics_score,
                'chemistry_score': chemistry_score,
                'biology_score':   biology_score,
                'maths_score':     None,
                'percentile':      percentile,
                'air':             air,
                'category_rank':   int(air * random.uniform(0.15, 0.35)),
                'qualified':       qualified,
                'cutoff_score':    cat_cutoff,
                'score_vs_cutoff': score - cat_cutoff,
            })

        elif exam_type == 'JEE_Main':
            max_score = 300
            base = random.gauss(120, 50)
            score = min(max_score, max(0, base + state_bonus*0.5 + coaching_bonus*0.5 +
                                      study_bonus*0.5 + mock_bonus*0.5 + attempt_bonus*0.5))
            score = round(score)
            physics_score   = round(score * random.uniform(0.28, 0.38))
            chemistry_score = round(score * random.uniform(0.28, 0.38))
            maths_score     = score - physics_score - chemistry_score

            percentile = round(min(99.99, max(0.01, (score/max_score)*100 + random.gauss(0,3))), 4)
            cat_cutoff = CUTOFFS['JEE_Main'].get(student['category'], 89.0)
            qualified  = 1 if percentile >= cat_cutoff else 0
            air        = int((1 - percentile/100) * 1200000) + random.randint(1, 1000)

            scores.append({
                'score_id':        f'SC{score_id:06d}',
                'student_id':      student['student_id'],
                'exam_type':       exam_type,
                'exam_year':       year,
                'attempt_number':  attempt,
                'total_score':     score,
                'physics_score':   physics_score,
                'chemistry_score': chemistry_score,
                'biology_score':   None,
                'maths_score':     maths_score,
                'percentile':      percentile,
                'air':             air,
                'category_rank':   int(air * random.uniform(0.15, 0.35)),
                'qualified':       qualified,
                'cutoff_score':    cat_cutoff,
                'score_vs_cutoff': score - cat_cutoff,
            })

        elif exam_type == 'JEE_Advanced':
            max_score = 360
            base = random.gauss(100, 45)
            score = min(max_score, max(0, base + state_bonus + coaching_bonus +
                                      study_bonus + mock_bonus + attempt_bonus))
            score = round(score)
            physics_score   = round(score * random.uniform(0.28, 0.38))
            chemistry_score = round(score * random.uniform(0.28, 0.38))
            maths_score     = score - physics_score - chemistry_score

            cat_cutoff = CUTOFFS['JEE_Advanced'].get(student['category'], 90)
            qualified  = 1 if score >= cat_cutoff else 0
            percentile = round(min(99.99, max(0.01, (score/max_score)*100 + random.gauss(0,2))), 4)
            air        = int((1 - percentile/100) * 160000) + random.randint(1, 200)

            scores.append({
                'score_id':        f'SC{score_id:06d}',
                'student_id':      student['student_id'],
                'exam_type':       exam_type,
                'exam_year':       year,
                'attempt_number':  attempt,
                'total_score':     score,
                'physics_score':   physics_score,
                'chemistry_score': chemistry_score,
                'biology_score':   None,
                'maths_score':     maths_score,
                'percentile':      percentile,
                'air':             air,
                'category_rank':   int(air * random.uniform(0.15, 0.35)),
                'qualified':       qualified,
                'cutoff_score':    cat_cutoff,
                'score_vs_cutoff': score - cat_cutoff,
            })

        score_id += 1

scores_df = pd.DataFrame(scores)

# ── Generate Seat Allocation ─────────────────────────────
allocations = []
alloc_id = 1
qualified_scores = scores_df[scores_df['qualified'] == 1].copy()

for _, sc in qualified_scores.iterrows():
    student = students_df[students_df['student_id'] == sc['student_id']].iloc[0]

    if sc['exam_type'] == 'NEET':
        if sc['total_score'] >= 680:
            college = random.choice(MEDICAL_COLLEGES[:5])   # AIIMS
        elif sc['total_score'] >= 620:
            college = random.choice(MEDICAL_COLLEGES[5:10]) # Top Govt
        elif sc['total_score'] >= 580:
            college = random.choice(MEDICAL_COLLEGES[10:])  # Other Govt
        else:
            college = f"Private Medical College {random.randint(1,50)}"
        branch = random.choices(BRANCHES['NEET'], weights=[60,15,10,10,5])[0]
        college_type = 'Government' if 'Private' not in college else 'Private'

    elif sc['exam_type'] == 'JEE_Advanced':
        if sc['total_score'] >= 280:
            college = random.choice(ENGINEERING_COLLEGES[:5])   # Top IITs
        elif sc['total_score'] >= 200:
            college = random.choice(ENGINEERING_COLLEGES[5:10]) # Other IITs
        else:
            college = random.choice(ENGINEERING_COLLEGES[10:15])
        branch = random.choices(BRANCHES['JEE_Advanced'], weights=[35,20,15,10,8,8,4])[0]
        college_type = 'IIT'

    else:  # JEE Main
        if sc['percentile'] >= 98:
            college = random.choice(ENGINEERING_COLLEGES[10:17])  # NITs/BITS
        else:
            college = f"State Engineering College {random.randint(1,100)}"
        branch = random.choices(BRANCHES['JEE_Main'], weights=[35,20,15,10,10,10])[0]
        college_type = 'NIT/BITS' if 'State' not in college else 'State'

    allocations.append({
        'allocation_id':  f'ALLOC{alloc_id:05d}',
        'student_id':     sc['student_id'],
        'score_id':       sc['score_id'],
        'exam_type':      sc['exam_type'],
        'exam_year':      sc['exam_year'],
        'college_name':   college,
        'college_type':   college_type,
        'branch':         branch,
        'category':       student['category'],
        'state':          student['state'],
        'round_number':   random.randint(1, 6),
        'fee_per_year':   random.choice([25000, 50000, 75000, 100000, 150000, 200000, 500000, 800000]),
        'hostel_required': random.choice([0, 1]),
    })
    alloc_id += 1

allocations_df = pd.DataFrame(allocations)

# ── Save all CSVs ────────────────────────────────────────
base = '/Users/mehekpandey/neet_jee_project/data'
students_df.to_csv(f'{base}/students.csv', index=False)
institutes_df.to_csv(f'{base}/institutes.csv', index=False)
scores_df.to_csv(f'{base}/scores.csv', index=False)
allocations_df.to_csv(f'{base}/seat_allocations.csv', index=False)

print(f"✅ Students:        {len(students_df)} rows")
print(f"✅ Institutes:      {len(institutes_df)} rows")
print(f"✅ Exam Scores:     {len(scores_df)} rows")
print(f"✅ Seat Allocations:{len(allocations_df)} rows")
print(f"\nNEET scores:        {len(scores_df[scores_df['exam_type']=='NEET'])}")
print(f"JEE Main scores:    {len(scores_df[scores_df['exam_type']=='JEE_Main'])}")
print(f"JEE Advanced scores:{len(scores_df[scores_df['exam_type']=='JEE_Advanced'])}")
print(f"Qualified students: {scores_df['qualified'].sum()}")
print(f"Years covered:      {sorted(scores_df['exam_year'].unique())}")
