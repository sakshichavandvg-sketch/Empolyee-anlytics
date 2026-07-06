"""
employee.py — Mountain Expedition Performance Intelligence Platform

OOP Module demonstrating:
  - Encapsulation  : Employee class with private attributes + @property accessors
  - Inheritance    : Manager inherits from Employee
  - Method Override: Manager.get_role_display() overrides Employee.get_role_display()

Data Structures demonstrated:
  - List       : Department.employee_list
  - Dictionary : Department.metrics
  - Set        : Department.employee_ids
"""


# ════════════════════════════════════════════════════════════════════
#  CLASS: Employee  (Climber)
# ════════════════════════════════════════════════════════════════════
class Employee:
    """
    Represents a single employee (Climber) in the expedition.

    Encapsulation: all core attributes are stored as private (_name-mangled)
    and exposed through @property descriptors with validation.
    """

    # Valid department choices
    DEPARTMENTS = ["HR", "IT", "Sales", "Finance", "Marketing",
                   "Research & Development", "Operations", "Legal"]

    # Valid job role choices
    JOB_ROLES = [
        "Sales Executive", "Research Scientist", "Laboratory Technician",
        "Manufacturing Director", "Healthcare Representative",
        "Manager", "Sales Representative", "Research Director",
        "Human Resources", "Software Engineer", "Data Analyst",
        "Marketing Analyst", "Financial Analyst", "Operations Manager"
    ]

    def __init__(self,
                 employee_id: str,
                 name: str,
                 department: str,
                 job_role: str,
                 salary: float,
                 years_at_company: int,
                 performance_score: int,
                 job_satisfaction: int,
                 age: int,
                 attrition: str = "No"):
        # ── Private attributes (Encapsulation) ──────────────────────
        self.__employee_id    = None
        self.__name           = None
        self.__department     = None
        self.__job_role       = None
        self.__salary         = None
        self.__years_at_company = None
        self.__performance_score = None
        self.__job_satisfaction  = None
        self.__age            = None
        self.__attrition      = None

        # Use setters so validation runs on construction too
        self.employee_id      = employee_id
        self.name             = name
        self.department       = department
        self.job_role         = job_role
        self.salary           = salary
        self.years_at_company = years_at_company
        self.performance_score = performance_score
        self.job_satisfaction  = job_satisfaction
        self.age              = age
        self.attrition        = attrition

    # ── Properties (Getters & Setters) ──────────────────────────────

    @property
    def employee_id(self):
        return self.__employee_id

    @employee_id.setter
    def employee_id(self, value: str):
        if not str(value).strip():
            raise ValueError("Employee ID cannot be empty.")
        self.__employee_id = str(value).strip()

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value: str):
        if not str(value).strip():
            raise ValueError("Name cannot be empty.")
        self.__name = str(value).strip()

    @property
    def department(self):
        return self.__department

    @department.setter
    def department(self, value: str):
        self.__department = str(value).strip()

    @property
    def job_role(self):
        return self.__job_role

    @job_role.setter
    def job_role(self, value: str):
        self.__job_role = str(value).strip()

    @property
    def salary(self):
        return self.__salary

    @salary.setter
    def salary(self, value):
        try:
            v = float(value)
        except (TypeError, ValueError):
            raise ValueError("Salary must be a numeric value.")
        if v < 0:
            raise ValueError("Salary cannot be negative.")
        if v > 10_000_000:
            raise ValueError("Salary value seems unrealistically high.")
        self.__salary = round(v, 2)

    @property
    def years_at_company(self):
        return self.__years_at_company

    @years_at_company.setter
    def years_at_company(self, value):
        try:
            v = int(value)
        except (TypeError, ValueError):
            raise ValueError("Years At Company must be an integer.")
        if v < 0 or v > 50:
            raise ValueError("Years At Company must be between 0 and 50.")
        self.__years_at_company = v

    @property
    def performance_score(self):
        return self.__performance_score

    @performance_score.setter
    def performance_score(self, value):
        try:
            v = int(value)
        except (TypeError, ValueError):
            raise ValueError("Performance Score must be an integer.")
        if v < 1 or v > 4:
            raise ValueError("Performance Score must be between 1 and 4.")
        self.__performance_score = v

    @property
    def job_satisfaction(self):
        return self.__job_satisfaction

    @job_satisfaction.setter
    def job_satisfaction(self, value):
        try:
            v = int(value)
        except (TypeError, ValueError):
            raise ValueError("Job Satisfaction must be an integer.")
        if v < 1 or v > 4:
            raise ValueError("Job Satisfaction must be between 1 and 4.")
        self.__job_satisfaction = v

    @property
    def age(self):
        return self.__age

    @age.setter
    def age(self, value):
        try:
            v = int(value)
        except (TypeError, ValueError):
            raise ValueError("Age must be an integer.")
        if v < 18 or v > 70:
            raise ValueError("Age must be between 18 and 70.")
        self.__age = v

    @property
    def attrition(self):
        return self.__attrition

    @attrition.setter
    def attrition(self, value: str):
        v = str(value).strip()
        if v not in ("Yes", "No"):
            v = "No"
        self.__attrition = v

    # ── Methods ─────────────────────────────────────────────────────

    def get_role_display(self) -> str:
        """Returns a formatted role string (overridden in Manager)."""
        return f"{self.__job_role} @ {self.__department}"

    def get_altitude(self) -> int:
        """Returns the employee's altitude (performance score × 25)."""
        return self.__performance_score * 25  # scale 1-4 → 25-100

    def get_expedition_summary(self) -> dict:
        """Returns a dictionary summary of all employee attributes."""
        return {
            "Employee ID":       self.__employee_id,
            "Name":              self.__name,
            "Department":        self.__department,
            "Job Role":          self.__job_role,
            "Salary":            self.__salary,
            "Years At Company":  self.__years_at_company,
            "Performance Score": self.__performance_score,
            "Job Satisfaction":  self.__job_satisfaction,
            "Age":               self.__age,
            "Attrition":         self.__attrition,
            "Altitude":          self.get_altitude(),
        }

    def to_dict(self) -> dict:
        """Serialize the employee to a flat dictionary for DataFrame storage."""
        return {
            "EmployeeID":       self.__employee_id,
            "Name":             self.__name,
            "Department":       self.__department,
            "JobRole":          self.__job_role,
            "MonthlyIncome":    self.__salary,
            "YearsAtCompany":   self.__years_at_company,
            "PerformanceRating": self.__performance_score,
            "JobSatisfaction":  self.__job_satisfaction,
            "Age":              self.__age,
            "Attrition":        self.__attrition,
        }

    def __repr__(self):
        return (f"Employee(id={self.__employee_id!r}, name={self.__name!r}, "
                f"dept={self.__department!r}, perf={self.__performance_score})")

    def __str__(self):
        return (f"[{self.__employee_id}] {self.__name} — "
                f"{self.__department} | Performance: {self.__performance_score}/4 "
                f"| Altitude: {self.get_altitude()}m")


# ════════════════════════════════════════════════════════════════════
#  CLASS: Manager  (Expedition Leader) — Inherits from Employee
# ════════════════════════════════════════════════════════════════════
class Manager(Employee):
    """
    A Manager is an Employee who leads an expedition team.

    Inheritance  : Extends Employee with manager-specific attributes.
    Method Override: get_role_display() returns a richer string.
    """

    def __init__(self,
                 employee_id: str,
                 name: str,
                 department: str,
                 job_role: str,
                 salary: float,
                 years_at_company: int,
                 performance_score: int,
                 job_satisfaction: int,
                 age: int,
                 attrition: str = "No",
                 team_size: int = 0,
                 base_camp: str = "Base Camp Alpha"):
        # Call parent constructor
        super().__init__(employee_id, name, department, job_role, salary,
                         years_at_company, performance_score,
                         job_satisfaction, age, attrition)
        self.__team_size   = max(0, int(team_size))
        self.__base_camp   = str(base_camp).strip()

    # ── Extra Properties ────────────────────────────────────────────

    @property
    def team_size(self):
        return self.__team_size

    @team_size.setter
    def team_size(self, value):
        self.__team_size = max(0, int(value))

    @property
    def base_camp(self):
        return self.__base_camp

    @base_camp.setter
    def base_camp(self, value):
        self.__base_camp = str(value).strip()

    # ── Overridden Method ────────────────────────────────────────────

    def get_role_display(self) -> str:
        """OVERRIDES Employee.get_role_display() — includes team size."""
        return (f"🏔️ Expedition Leader | {self.job_role} @ {self.department} "
                f"| Team: {self.__team_size} climbers | Camp: {self.__base_camp}")

    def get_leadership_score(self) -> float:
        """Calculate a leadership effectiveness score."""
        if self.__team_size == 0:
            return 0.0
        return round((self.performance_score / 4.0) * 100.0, 1)

    def __repr__(self):
        return (f"Manager(id={self.employee_id!r}, name={self.name!r}, "
                f"team_size={self.__team_size})")

    def __str__(self):
        return (f"[LEADER] {self.name} — {self.department} | "
                f"Team: {self.__team_size} climbers | "
                f"Leadership Score: {self.get_leadership_score()}%")


# ════════════════════════════════════════════════════════════════════
#  CLASS: Department  (Expedition Team)
# ════════════════════════════════════════════════════════════════════
class Department:
    """
    Represents a department / expedition team.

    Data Structures:
      - employee_ids   : set()  — fast membership testing, no duplicates
      - metrics        : dict() — named KPI metrics
      - employee_list  : list() — ordered record for display
    """

    def __init__(self, name: str):
        self.__name         = str(name).strip()
        # ── Data Structures ─────────────────────────────────────────
        self.employee_ids   : set  = set()           # Set
        self.metrics        : dict = {}              # Dictionary
        self.employee_list  : list = []              # List

    @property
    def name(self):
        return self.__name

    def add_employee(self, emp: Employee):
        """Add an employee to this expedition team."""
        if emp.employee_id not in self.employee_ids:
            self.employee_ids.add(emp.employee_id)      # Set operation
            self.employee_list.append(emp)              # List operation
            self._recalculate_metrics()

    def remove_employee(self, employee_id: str):
        """Remove an employee from this expedition team."""
        if employee_id in self.employee_ids:
            self.employee_ids.discard(employee_id)      # Set operation
            self.employee_list = [e for e in self.employee_list  # List comp
                                  if e.employee_id != employee_id]
            self._recalculate_metrics()

    def _recalculate_metrics(self):
        """Recompute dictionary of KPI metrics."""
        if not self.employee_list:
            self.metrics = {}
            return

        perf_scores  = [e.performance_score for e in self.employee_list]
        salaries     = [e.salary            for e in self.employee_list]
        attrition_ct = sum(1 for e in self.employee_list if e.attrition == "Yes")

        self.metrics = {                                # Dict operation
            "headcount":       len(self.employee_list),
            "avg_performance": round(sum(perf_scores) / len(perf_scores), 2),
            "avg_salary":      round(sum(salaries) / len(salaries), 2),
            "attrition_count": attrition_ct,
            "attrition_rate":  round(attrition_ct / len(self.employee_list) * 100, 1),
            "avg_altitude":    round(sum(e.get_altitude() for e in self.employee_list)
                                     / len(self.employee_list), 1),
            "summit_readiness": round(
                sum(perf_scores) / (len(perf_scores) * 4) * 100, 1),
        }

    def get_top_climbers(self, n: int = 3) -> list:
        """Return top n performers sorted by performance score."""
        return sorted(self.employee_list,
                      key=lambda e: e.performance_score,
                      reverse=True)[:n]

    def get_avalanche_risk(self) -> str:
        """Return risk level string based on attrition rate."""
        rate = self.metrics.get("attrition_rate", 0)
        if rate < 10:
            return "Low Risk"
        elif rate < 20:
            return "Moderate Risk"
        elif rate < 30:
            return "High Risk"
        else:
            return "Critical Risk"

    def __len__(self):
        return len(self.employee_list)

    def __repr__(self):
        return (f"Department(name={self.__name!r}, "
                f"headcount={len(self.employee_list)})")

    def __str__(self):
        return (f"🏔️ Expedition Team: {self.__name} | "
                f"Climbers: {len(self.employee_list)} | "
                f"Avg Altitude: {self.metrics.get('avg_altitude', 0)}m | "
                f"Avalanche Risk: {self.get_avalanche_risk()}")


# ════════════════════════════════════════════════════════════════════
#  QUICK SELF-TEST
# ════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # Demonstrate Encapsulation
    e1 = Employee("E001", "Alice Chen", "IT", "Software Engineer",
                  75000, 5, 4, 3, 32)
    print("=== Encapsulation Demo ===")
    print(e1)
    print("Altitude:", e1.get_altitude(), "m")

    # Demonstrate Inheritance & Override
    m1 = Manager("M001", "Bob Singh", "Sales", "Manager",
                 120000, 10, 3, 4, 45, team_size=12)
    print("\n=== Inheritance & Override Demo ===")
    print(m1.get_role_display())   # Overridden in Manager
    print(m1)

    # Demonstrate Department with all 3 data structures
    dept = Department("IT")
    dept.add_employee(e1)
    print("\n=== Department Demo (List / Dict / Set) ===")
    print(dept)
    print("Employee IDs (Set):",  dept.employee_ids)
    print("Metrics (Dict):",      dept.metrics)
    print("Employee List (List):", dept.employee_list)
