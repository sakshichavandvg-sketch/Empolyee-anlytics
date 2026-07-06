"""
generate_ibm_dataset.py
Generates a synthetic IBM HR Analytics-style dataset with realistic
distributions and saves it as WA_Fn-UseC_-HR-Employee-Attrition.csv

Run once:  python generate_ibm_dataset.py
"""

import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)

N = 1470  # Same size as the real IBM dataset

# ── Department & Role mapping ────────────────────────────────────
DEPT_ROLES = {
    "Sales": ["Sales Executive", "Sales Representative", "Manager"],
    "Research & Development": [
        "Research Scientist", "Laboratory Technician",
        "Manufacturing Director", "Research Director", "Healthcare Representative"
    ],
    "Human Resources": ["Human Resources", "Manager"],
}

DEPT_WEIGHTS = [0.327, 0.572, 0.101]   # Sales, R&D, HR

departments  = rng.choice(list(DEPT_ROLES.keys()), size=N, p=DEPT_WEIGHTS)
job_roles    = [rng.choice(DEPT_ROLES[d]) for d in departments]

# ── Age ──────────────────────────────────────────────────────────
ages = rng.integers(18, 61, size=N)

# ── Attrition (16.1% rate same as IBM) ──────────────────────────
attrition_prob = np.where(ages < 30, 0.28,
                 np.where(ages < 40, 0.14, 0.08))
attrition = rng.random(N) < attrition_prob
attrition_labels = np.where(attrition, "Yes", "No")

# ── Monthly Income (dept-influenced) ────────────────────────────
base_salary = {"Sales": 6500, "Research & Development": 6200, "Human Resources": 5800}
salaries = np.array([
    max(1100, int(rng.normal(base_salary[d], 2500)))
    for d in departments
])
salaries = salaries.clip(1009, 19999)

# ── Years At Company ─────────────────────────────────────────────
years_at_company = np.array([
    max(0, int(rng.exponential(6.5)))
    for _ in range(N)
]).clip(0, 40)

# ── Performance Rating (IBM: mostly 3-4) ────────────────────────
perf_probs = [0.01, 0.15, 0.53, 0.31]
performance_rating = rng.choice([1, 2, 3, 4], size=N, p=perf_probs)

# ── Job Satisfaction (1-4 uniform-ish) ──────────────────────────
satisfaction_probs = [0.19, 0.19, 0.30, 0.32]
job_satisfaction = rng.choice([1, 2, 3, 4], size=N, p=satisfaction_probs)

# ── Other IBM columns ────────────────────────────────────────────
business_travel    = rng.choice(["Travel_Rarely", "Travel_Frequently", "Non-Travel"],
                                size=N, p=[0.709, 0.189, 0.102])
daily_rate         = rng.integers(102, 1500, size=N)
distance_from_home = rng.integers(1, 30, size=N)
education          = rng.choice([1, 2, 3, 4, 5], size=N, p=[0.115, 0.190, 0.394, 0.247, 0.054])
education_field    = rng.choice(
    ["Life Sciences", "Medical", "Marketing", "Technical Degree",
     "Human Resources", "Other"],
    size=N, p=[0.403, 0.270, 0.110, 0.141, 0.033, 0.043])
env_satisfaction   = rng.choice([1, 2, 3, 4], size=N, p=[0.194, 0.190, 0.297, 0.319])
gender             = rng.choice(["Male", "Female"], size=N, p=[0.601, 0.399])
hourly_rate        = rng.integers(30, 100, size=N)
job_involvement    = rng.choice([1, 2, 3, 4], size=N, p=[0.054, 0.193, 0.600, 0.153])
job_level          = rng.choice([1, 2, 3, 4, 5], size=N, p=[0.305, 0.360, 0.176, 0.104, 0.055])
marital_status     = rng.choice(["Single", "Married", "Divorced"],
                                size=N, p=[0.320, 0.456, 0.224])
monthly_rate       = rng.integers(2094, 26999, size=N)
num_companies_worked = rng.choice(range(0, 10), size=N)
over18             = ["Y"] * N
overtime           = rng.choice(["Yes", "No"], size=N, p=[0.286, 0.714])
percent_salary_hike = rng.integers(11, 25, size=N)
relation_satisfaction = rng.choice([1, 2, 3, 4], size=N)
standard_hours     = [80] * N
stock_option_level = rng.choice([0, 1, 2, 3], size=N, p=[0.366, 0.435, 0.145, 0.054])
total_working_years = np.clip(years_at_company + rng.integers(0, 15, size=N), 0, 40)
training_times_last_year = rng.integers(0, 7, size=N)
work_life_balance  = rng.choice([1, 2, 3, 4], size=N, p=[0.054, 0.215, 0.609, 0.122])
years_in_current_role = np.clip(rng.integers(0, years_at_company + 1), 0, years_at_company)
years_since_last_promotion = np.clip(rng.integers(0, years_at_company + 1),
                                     0, years_at_company)
years_with_curr_manager = np.clip(rng.integers(0, years_at_company + 1),
                                  0, years_at_company)

# ── Employee Number ──────────────────────────────────────────────
employee_numbers = rng.choice(range(1, 2500), size=N, replace=False)

# ── Assemble DataFrame ───────────────────────────────────────────
df = pd.DataFrame({
    "Age":                     ages,
    "Attrition":               attrition_labels,
    "BusinessTravel":          business_travel,
    "DailyRate":               daily_rate,
    "Department":              departments,
    "DistanceFromHome":        distance_from_home,
    "Education":               education,
    "EducationField":          education_field,
    "EmployeeCount":           1,
    "EmployeeNumber":          employee_numbers,
    "EnvironmentSatisfaction": env_satisfaction,
    "Gender":                  gender,
    "HourlyRate":              hourly_rate,
    "JobInvolvement":          job_involvement,
    "JobLevel":                job_level,
    "JobRole":                 job_roles,
    "JobSatisfaction":         job_satisfaction,
    "MaritalStatus":           marital_status,
    "MonthlyIncome":           salaries,
    "MonthlyRate":             monthly_rate,
    "NumCompaniesWorked":      num_companies_worked,
    "Over18":                  over18,
    "OverTime":                overtime,
    "PercentSalaryHike":       percent_salary_hike,
    "PerformanceRating":       performance_rating,
    "RelationshipSatisfaction": relation_satisfaction,
    "StandardHours":           standard_hours,
    "StockOptionLevel":        stock_option_level,
    "TotalWorkingYears":       total_working_years,
    "TrainingTimesLastYear":   training_times_last_year,
    "WorkLifeBalance":         work_life_balance,
    "YearsAtCompany":          years_at_company,
    "YearsInCurrentRole":      years_in_current_role,
    "YearsSinceLastPromotion": years_since_last_promotion,
    "YearsWithCurrManager":    years_with_curr_manager,
})

# ── Save ─────────────────────────────────────────────────────────
out_path = Path(__file__).parent / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
out_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out_path, index=False)

attrition_pct = (df["Attrition"] == "Yes").sum() / N * 100
print(f"Dataset generated: {N} employees")
print(f"Attrition rate:    {attrition_pct:.1f}%")
print(f"Departments:       {df['Department'].value_counts().to_dict()}")
print(f"Avg salary:        ${df['MonthlyIncome'].mean():,.0f}")
print(f"Saved to:          {out_path}")
