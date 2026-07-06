# AI-Based Employee Performance and Attrition Prediction System
## Mountain Expedition Performance Intelligence Platform (MEPIP)

This is a complete Python desktop application built with Tkinter, Pandas, Matplotlib, and Scikit-Learn. The UI follows a "Mountain Expedition" corporate metaphor where employees are climbers, departments are expedition teams, and performance is measured in altitude gained toward a corporate summit.

---

## 🚀 Features

- **Dashboard**: Expedition Command Center with KPI cards and summit progress.
- **Employee Management**: Climber Registry for full CRUD operations.
- **Analytics**: Altitude Intelligence Hub with comprehensive charts and visualizations.
- **Machine Learning**: Summit Survival Predictor using Logistic Regression and Decision Trees to predict attrition risk.
- **Reports**: Expedition Logs with CSV and PDF export capabilities.
- **Security**: Input validation, duplicate ID checks, and error handling.

---

## 🛠️ Prerequisites

Before running the application, ensure you have Python 3.9 or higher installed. You also need to install the required Python packages.

Open your terminal (or command prompt) and run:

```bash
pip install pandas matplotlib scikit-learn reportlab joblib numpy pillow
```

---

## 📥 Dataset Setup

This application uses the **IBM HR Analytics Employee Attrition & Performance** dataset. 

A synthetic version of this dataset has been generated for you in `data/WA_Fn-UseC_-HR-Employee-Attrition.csv`. The application will run out of the box using this data.

**For a real-world project experience (e.g., for university presentations):**
1. Download the real dataset from [Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset).
2. Rename the downloaded file to exactly `WA_Fn-UseC_-HR-Employee-Attrition.csv`.
3. Replace the file in the `data/` folder with the real dataset.

---

## 🏃 How to Run

1. Open your terminal or command prompt.
2. Navigate to the project directory:
   ```bash
   cd "c:\Users\user\OneDrive\Desktop\Project\Python\Empolyee anlytics"
   ```
3. Run the main application file:
   ```bash
   python main.py
   ```

---

## 📂 Project Structure

- `main.py`: The root application entry point. Handles the splash screen and sidebar navigation.
- `dashboard.py`: Contains all 6 major GUI modules (Dashboard, Employees, Analytics, Prediction, Reports, Settings).
- `analytics.py`: The analytics engine that generates all Matplotlib charts.
- `prediction.py`: The machine learning pipeline (preprocessing, training, predicting, model comparison).
- `database.py`: The data management layer (CRUD, CSV/JSON loading and saving, input validation).
- `employee.py`: Object-Oriented Programming (OOP) module defining Employee, Manager, and Department classes.
- `utils.py`: Shared utilities, theme colors, widget factories, and the dual-label dictionary.
- `generate_ibm_dataset.py`: A script to generate a synthetic IBM-style dataset.
- `data/`: Contains the CSV dataset, settings JSON, and prediction history JSON.
- `models/`: Stores the trained machine learning models (joblib format).
- `reports/`: The default output directory for exported CSV and PDF reports.

---

## 🎓 Academic Concepts Demonstrated

- **Object-Oriented Programming (OOP):** Encapsulation (`Employee` class), Inheritance (`Manager` inherits from `Employee`), and Method Overriding (`get_role_display()`).
- **Data Structures:** Use of `list` (ordered employee records), `dict` (KPI metrics), and `set` (fast duplicate detection for employee IDs).
- **Machine Learning:** End-to-end pipeline covering data preprocessing, model training (Logistic Regression, Decision Tree), evaluation (Accuracy, Precision, Recall, F1-Score, Confusion Matrix), model selection, and persistence.
- **Security & Validation:** Checks for duplicate employee IDs, numeric range constraints (salary, age, ratings), and missing required fields. File I/O exception handling.
