import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from database import DataManager
from analytics import AnalyticsEngine
from prediction import PredictionEngine

dm = DataManager()
ae = AnalyticsEngine(dm)
pe = PredictionEngine(dm)

print(f"Dataset: {len(dm.df)} rows, {len(dm.df.columns)} columns")
kpi = dm.get_kpi_summary()
print("KPI Summary:")
for k, v in kpi.items():
    print(f"  {k}: {v}")

print("\nTraining models...")
metrics = pe.train()
for name, m in metrics.items():
    acc = m.get("accuracy", "?")
    f1  = m.get("f1_score", "?")
    print(f"  {name}: Accuracy={acc}%  F1={f1}%")

print(f"Best model: {pe.best_model}")

# Test prediction - high risk profile
result = pe.predict({
    "Age": 25, "MonthlyIncome": 2500, "YearsAtCompany": 1,
    "PerformanceRating": 2, "JobSatisfaction": 1,
    "Department": "Sales", "JobRole": "Sales Representative"
}, employee_id="TEST01", employee_name="Test Climber")

print("\nPrediction result (high-risk profile):")
for k, v in result.items():
    print(f"  {k}: {v}")

# Test prediction - low risk profile
result2 = pe.predict({
    "Age": 45, "MonthlyIncome": 9000, "YearsAtCompany": 15,
    "PerformanceRating": 4, "JobSatisfaction": 4,
    "Department": "Research & Development", "JobRole": "Research Director"
}, employee_id="TEST02", employee_name="Senior Climber")

print("\nPrediction result (low-risk profile):")
for k, v in result2.items():
    print(f"  {k}: {v}")

print(f"\nHistory records saved: {len(dm.prediction_history)}")

# Analytics test
stats = ae.get_performance_stats()
print(f"\nPerformance stats: avg={stats.get('avg_performance')} attrition={stats.get('attrition_rate')}%")

ranking = ae.get_department_ranking()
print(f"Department ranking rows: {len(ranking)}")
print(ranking[["Department", "Avg_Performance", "Attrition_Rate_%"]].to_string(index=False))

print("\nFULL END-TO-END TEST PASSED")
