"""
database.py — Mountain Expedition Performance Intelligence Platform

DataManager: loads the IBM HR dataset, performs CRUD, validates inputs,
persists prediction history, and manages JSON settings.

Security features implemented:
  - Duplicate Employee ID check
  - Missing required field validation
  - Salary / age / score range validation
  - CSV corruption handling with try/except
  - Exception wrapping on all file I/O
"""

import os
import json
import pandas as pd
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────
#  PATHS
# ─────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
DATA_DIR    = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
MODELS_DIR  = BASE_DIR / "models"

CSV_PATH     = DATA_DIR / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
SETTINGS_PATH = DATA_DIR / "settings.json"
HISTORY_PATH  = DATA_DIR / "prediction_history.json"

# IBM dataset column → internal column mapping
COLUMN_MAP = {
    "EmployeeNumber":    "EmployeeID",
    "MonthlyIncome":     "MonthlyIncome",
    "PerformanceRating": "PerformanceRating",
    "JobSatisfaction":   "JobSatisfaction",
    "YearsAtCompany":    "YearsAtCompany",
    "Department":        "Department",
    "JobRole":           "JobRole",
    "Age":               "Age",
    "Attrition":         "Attrition",
}

REQUIRED_COLUMNS = [
    "EmployeeID", "Name", "Department", "JobRole",
    "MonthlyIncome", "YearsAtCompany", "PerformanceRating",
    "JobSatisfaction", "Age", "Attrition"
]

DEFAULT_SETTINGS = {
    "app_name":   "Mountain Expedition Performance Intelligence Platform",
    "theme":      "light",
    "csv_path":   str(CSV_PATH),
    "last_model": "Decision Tree",
    "auto_save":  True,
    "show_tooltips": True,
}


# ════════════════════════════════════════════════════════════════════
#  CLASS: DataManager
# ════════════════════════════════════════════════════════════════════
class DataManager:
    """
    Central data access layer.

    Responsibilities:
      - Load / save the employee CSV
      - Provide CRUD operations on an in-memory DataFrame
      - Validate inputs (security layer)
      - Load / save prediction history JSON
      - Load / save app settings JSON
    """

    def __init__(self):
        # ── In-memory store ─────────────────────────────────────────
        self.df: pd.DataFrame        = pd.DataFrame()
        self.settings: dict          = {}
        self.prediction_history: list = []  # List data structure

        # ── Counters ────────────────────────────────────────────────
        self._next_manual_id = 2000  # IDs for manually added employees

        # ── Load everything ─────────────────────────────────────────
        self._ensure_dirs()
        self.load_settings()
        self.load_csv()
        self.load_prediction_history()

    # ── Directory Setup ─────────────────────────────────────────────

    def _ensure_dirs(self):
        for d in (DATA_DIR, REPORTS_DIR, MODELS_DIR):
            d.mkdir(parents=True, exist_ok=True)

    # ── CSV Loading ─────────────────────────────────────────────────

    def load_csv(self) -> bool:
        """Load the IBM HR dataset CSV. Returns True on success."""
        path = Path(self.settings.get("csv_path", str(CSV_PATH)))
        if not path.exists():
            # Try the default path
            if CSV_PATH.exists():
                path = CSV_PATH
            else:
                self.df = pd.DataFrame(columns=REQUIRED_COLUMNS)
                return False

        try:
            raw = pd.read_csv(path)
        except Exception as e:
            print(f"[DataManager] CSV load error: {e}")
            self.df = pd.DataFrame(columns=REQUIRED_COLUMNS)
            return False

        self.df = self._normalize_columns(raw)
        self._coerce_types()
        return True

    def _normalize_columns(self, raw: pd.DataFrame) -> pd.DataFrame:
        """Map IBM column names to internal names and add missing columns."""
        df = raw.copy()

        # Rename EmployeeNumber → EmployeeID
        if "EmployeeNumber" in df.columns and "EmployeeID" not in df.columns:
            df.rename(columns={"EmployeeNumber": "EmployeeID"}, inplace=True)

        # Add a Name column if missing (IBM dataset has no Name)
        if "Name" not in df.columns:
            first_names = [
                "James","Mary","John","Patricia","Robert","Jennifer","Michael",
                "Linda","William","Barbara","David","Elizabeth","Richard","Susan",
                "Joseph","Jessica","Thomas","Sarah","Charles","Karen","Christopher",
                "Lisa","Daniel","Nancy","Matthew","Betty","Anthony","Margaret",
                "Mark","Sandra","Donald","Ashley","Steven","Emily","Paul","Dorothy",
                "Andrew","Kimberly","Kenneth","Carol","George","Michelle","Joshua",
                "Amanda","Kevin","Melissa","Brian","Deborah","Edward","Stephanie"
            ]
            last_names = [
                "Smith","Johnson","Williams","Brown","Jones","Garcia","Miller",
                "Davis","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez",
                "Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin",
                "Lee","Perez","Thompson","White","Harris","Sanchez","Clark",
                "Ramirez","Lewis","Robinson","Walker","Young","Allen","King",
                "Wright","Scott","Torres","Nguyen","Hill","Flores","Green",
                "Adams","Nelson","Baker","Hall","Rivera","Campbell","Mitchell",
                "Carter","Roberts"
            ]
            import random
            random.seed(42)
            n = len(df)
            df["Name"] = [
                f"{random.choice(first_names)} {random.choice(last_names)}"
                for _ in range(n)
            ]

        # Ensure all required columns exist
        for col in REQUIRED_COLUMNS:
            if col not in df.columns:
                df[col] = None

        return df[REQUIRED_COLUMNS + [c for c in df.columns
                                      if c not in REQUIRED_COLUMNS]]

    def _coerce_types(self):
        """Coerce columns to expected dtypes, handling errors gracefully."""
        numeric_cols = ["MonthlyIncome", "YearsAtCompany",
                        "PerformanceRating", "JobSatisfaction", "Age", "EmployeeID"]
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors="coerce")

        # Fill NaN PerformanceRating / JobSatisfaction with median
        for col in ["PerformanceRating", "JobSatisfaction"]:
            if col in self.df.columns:
                med = self.df[col].median()
                self.df[col] = self.df[col].fillna(med if pd.notna(med) else 3)
                self.df[col] = self.df[col].astype(int).clip(1, 4)

        # Attrition → "Yes" / "No"
        if "Attrition" in self.df.columns:
            self.df["Attrition"] = self.df["Attrition"].fillna("No").str.strip()

        # EmployeeID → string
        self.df["EmployeeID"] = self.df["EmployeeID"].fillna(0).astype(int).astype(str)

    def save_csv(self) -> bool:
        """Persist the current DataFrame back to CSV."""
        try:
            self.df.to_csv(
                self.settings.get("csv_path", str(CSV_PATH)),
                index=False
            )
            return True
        except Exception as e:
            print(f"[DataManager] CSV save error: {e}")
            return False

    # ── VALIDATION (Security Layer) ──────────────────────────────────

    def validate_employee_input(self, data: dict, is_update: bool = False) -> list:
        """
        Validate employee input dict. Returns list of error strings (empty = OK).

        Checks:
          - Required fields not empty
          - Duplicate EmployeeID (skipped on update)
          - Salary numeric and in range
          - Age in range 18-70
          - Performance/Satisfaction in range 1-4
          - Years at company 0-50
        """
        errors = []

        # Required field check
        required = ["EmployeeID", "Name", "Department", "JobRole",
                    "MonthlyIncome", "YearsAtCompany", "PerformanceRating",
                    "JobSatisfaction", "Age"]
        for field in required:
            val = data.get(field, "")
            if val is None or str(val).strip() == "":
                errors.append(f"'{field}' is required and cannot be empty.")

        if errors:
            return errors  # Return early — remaining checks need values

        # Duplicate EmployeeID
        if not is_update:
            eid = str(data["EmployeeID"]).strip()
            if eid in self.df["EmployeeID"].astype(str).values:
                errors.append(
                    f"Employee ID '{eid}' already exists. Use a unique ID.")

        # Salary validation
        try:
            salary = float(data["MonthlyIncome"])
            if salary < 0:
                errors.append("Salary (Monthly Income) cannot be negative.")
            elif salary > 500_000:
                errors.append("Salary seems too high (max 500,000).")
        except (ValueError, TypeError):
            errors.append("Salary must be a valid number.")

        # Age validation
        try:
            age = int(data["Age"])
            if not (18 <= age <= 70):
                errors.append("Age must be between 18 and 70.")
        except (ValueError, TypeError):
            errors.append("Age must be a whole number (18-70).")

        # Performance Rating
        try:
            pr = int(data["PerformanceRating"])
            if not (1 <= pr <= 4):
                errors.append("Performance Rating must be 1, 2, 3, or 4.")
        except (ValueError, TypeError):
            errors.append("Performance Rating must be 1, 2, 3, or 4.")

        # Job Satisfaction
        try:
            js = int(data["JobSatisfaction"])
            if not (1 <= js <= 4):
                errors.append("Job Satisfaction must be 1, 2, 3, or 4.")
        except (ValueError, TypeError):
            errors.append("Job Satisfaction must be 1, 2, 3, or 4.")

        # Years At Company
        try:
            yac = int(data["YearsAtCompany"])
            if not (0 <= yac <= 50):
                errors.append("Years At Company must be between 0 and 50.")
        except (ValueError, TypeError):
            errors.append("Years At Company must be a whole number (0-50).")

        return errors

    # ── CRUD Operations ──────────────────────────────────────────────

    def add_employee(self, data: dict) -> tuple[bool, str]:
        """
        Add a new employee row to the DataFrame.
        Returns (success: bool, message: str).
        """
        errors = self.validate_employee_input(data, is_update=False)
        if errors:
            return False, "\n".join(errors)

        try:
            new_row = {col: None for col in self.df.columns}
            new_row.update({
                "EmployeeID":      str(data["EmployeeID"]).strip(),
                "Name":            str(data["Name"]).strip(),
                "Department":      str(data["Department"]).strip(),
                "JobRole":         str(data["JobRole"]).strip(),
                "MonthlyIncome":   float(data["MonthlyIncome"]),
                "YearsAtCompany":  int(data["YearsAtCompany"]),
                "PerformanceRating": int(data["PerformanceRating"]),
                "JobSatisfaction": int(data["JobSatisfaction"]),
                "Age":             int(data["Age"]),
                "Attrition":       data.get("Attrition", "No"),
            })
            new_df = pd.DataFrame([new_row])
            self.df = pd.concat([self.df, new_df], ignore_index=True)
            return True, f"Climber '{data['Name']}' added to the expedition."
        except Exception as e:
            return False, f"Failed to add employee: {e}"

    def update_employee(self, employee_id: str, data: dict) -> tuple[bool, str]:
        """Update an existing employee row by EmployeeID."""
        mask = self.df["EmployeeID"].astype(str) == str(employee_id).strip()
        if not mask.any():
            return False, f"Employee ID '{employee_id}' not found."

        errors = self.validate_employee_input(data, is_update=True)
        if errors:
            return False, "\n".join(errors)

        try:
            idx = self.df[mask].index[0]
            for field, col in [
                ("Name",            "Name"),
                ("Department",      "Department"),
                ("JobRole",         "JobRole"),
                ("MonthlyIncome",   "MonthlyIncome"),
                ("YearsAtCompany",  "YearsAtCompany"),
                ("PerformanceRating","PerformanceRating"),
                ("JobSatisfaction", "JobSatisfaction"),
                ("Age",             "Age"),
                ("Attrition",       "Attrition"),
            ]:
                if field in data:
                    self.df.at[idx, col] = data[field]
            return True, f"Climber '{employee_id}' updated successfully."
        except Exception as e:
            return False, f"Failed to update employee: {e}"

    def delete_employee(self, employee_id: str) -> tuple[bool, str]:
        """Delete an employee row by EmployeeID."""
        mask = self.df["EmployeeID"].astype(str) == str(employee_id).strip()
        if not mask.any():
            return False, f"Employee ID '{employee_id}' not found."

        name = self.df[mask]["Name"].values[0] if "Name" in self.df.columns else employee_id
        self.df = self.df[~mask].reset_index(drop=True)
        return True, f"Climber '{name}' removed from the expedition."

    def search_employees(self, query: str) -> pd.DataFrame:
        """
        Search by Employee ID, Name, or Department (case-insensitive).
        Returns a filtered DataFrame.
        """
        if not query or not query.strip():
            return self.df.copy()

        q = query.strip().lower()
        mask = (
            self.df["EmployeeID"].astype(str).str.lower().str.contains(q, na=False) |
            self.df["Name"].astype(str).str.lower().str.contains(q, na=False) |
            self.df["Department"].astype(str).str.lower().str.contains(q, na=False) |
            self.df["JobRole"].astype(str).str.lower().str.contains(q, na=False)
        )
        return self.df[mask].copy()

    def get_employee(self, employee_id: str) -> dict | None:
        """Return a single employee as a dict, or None if not found."""
        mask = self.df["EmployeeID"].astype(str) == str(employee_id).strip()
        if not mask.any():
            return None
        row = self.df[mask].iloc[0]
        return row.to_dict()

    # ── Prediction History ───────────────────────────────────────────

    def load_prediction_history(self):
        """Load prediction history from JSON."""
        try:
            if HISTORY_PATH.exists():
                with open(HISTORY_PATH, "r", encoding="utf-8") as f:
                    self.prediction_history = json.load(f)
            else:
                self.prediction_history = []
        except Exception as e:
            print(f"[DataManager] History load error: {e}")
            self.prediction_history = []

    def save_prediction(self, employee_id: str, employee_name: str,
                        prediction: str, confidence: float, model_used: str):
        """
        Append a prediction record to history and save to JSON.

        JSON format:
        {
            "employee":    "E100",
            "name":        "John Smith",
            "prediction":  "Leave",
            "confidence":  89.5,
            "model":       "Decision Tree",
            "timestamp":   "2025-01-01 10:30:00"
        }
        """
        record = {
            "employee":   str(employee_id),
            "name":       str(employee_name),
            "prediction": str(prediction),
            "confidence": round(float(confidence), 2),
            "model":      str(model_used),
            "timestamp":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.prediction_history.append(record)   # List operation
        self._write_history()

    def _write_history(self):
        try:
            with open(HISTORY_PATH, "w", encoding="utf-8") as f:
                json.dump(self.prediction_history, f, indent=2)
        except Exception as e:
            print(f"[DataManager] History save error: {e}")

    def clear_prediction_history(self):
        self.prediction_history = []
        self._write_history()

    # ── Settings ────────────────────────────────────────────────────

    def load_settings(self):
        """Load settings from JSON, fall back to defaults."""
        try:
            if SETTINGS_PATH.exists():
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                self.settings = {**DEFAULT_SETTINGS, **loaded}
            else:
                self.settings = DEFAULT_SETTINGS.copy()
                self.save_settings()
        except Exception as e:
            print(f"[DataManager] Settings load error: {e}")
            self.settings = DEFAULT_SETTINGS.copy()

    def save_settings(self):
        """Persist settings to JSON."""
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"[DataManager] Settings save error: {e}")

    def update_setting(self, key: str, value):
        self.settings[key] = value
        self.save_settings()

    # ── Convenience Accessors ────────────────────────────────────────

    def get_departments(self) -> list:
        if "Department" not in self.df.columns or self.df.empty:
            return []
        return sorted(self.df["Department"].dropna().unique().tolist())

    def get_kpi_summary(self) -> dict:
        """Return a summary dict of top-level KPIs for the dashboard."""
        if self.df.empty:
            return {
                "total_employees":    0,
                "avg_performance":    0,
                "attrition_rate":     0,
                "avg_salary":         0,
                "dept_count":         0,
                "top_dept":           "N/A",
                "summit_progress":    0,
            }

        total      = len(self.df)
        attrition  = (self.df["Attrition"] == "Yes").sum() if "Attrition" in self.df else 0
        attr_rate  = round(attrition / total * 100, 1) if total else 0
        avg_perf   = round(self.df["PerformanceRating"].mean(), 2) if "PerformanceRating" in self.df else 0
        avg_salary = round(self.df["MonthlyIncome"].mean(), 2) if "MonthlyIncome" in self.df else 0

        # Top department by avg performance
        top_dept = "N/A"
        if "Department" in self.df.columns and "PerformanceRating" in self.df.columns:
            dept_perf = self.df.groupby("Department")["PerformanceRating"].mean()
            if not dept_perf.empty:
                top_dept = dept_perf.idxmax()

        # Summit progress = (avg_perf / 4) * 100
        summit_pct = round((avg_perf / 4) * 100, 1)

        return {
            "total_employees":  total,
            "avg_performance":  avg_perf,
            "attrition_rate":   attr_rate,
            "avg_salary":       round(avg_salary, 2),
            "dept_count":       len(self.get_departments()),
            "top_dept":         top_dept,
            "summit_progress":  summit_pct,
        }

    def get_page(self, page: int = 0, page_size: int = 100) -> pd.DataFrame:
        """Return a slice of the DataFrame for paginated display."""
        start = page * page_size
        end   = start + page_size
        return self.df.iloc[start:end].copy()

    def export_csv(self, path: str, subset: pd.DataFrame = None) -> bool:
        """Export DataFrame (or subset) to a CSV file."""
        try:
            target = subset if subset is not None else self.df
            target.to_csv(path, index=False)
            return True
        except Exception as e:
            print(f"[DataManager] Export CSV error: {e}")
            return False
