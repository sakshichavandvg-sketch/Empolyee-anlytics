"""
prediction.py — Mountain Expedition Performance Intelligence Platform

PredictionEngine: Full ML pipeline for employee attrition prediction.

Features:
  - Data preprocessing (missing values, label encoding, normalization)
  - Logistic Regression + Decision Tree training
  - Model comparison table (accuracy, precision, recall, F1)
  - predict() → result + confidence
  - Model persistence via joblib
  - Prediction history stored via DataManager
"""

import os
import warnings
import numpy as np
import pandas as pd
import joblib
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
from datetime import datetime

warnings.filterwarnings("ignore")
matplotlib.use("TkAgg")

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score, confusion_matrix)
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

# ── Paths ──────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
MODELS_DIR = BASE_DIR / "models"

C = {
    "primary":       "#1B3A6B",
    "primary_light": "#2D5AA0",
    "secondary":     "#5BA4CF",
    "success":       "#2D6A4F",
    "success_light": "#40916C",
    "warning":       "#E9A219",
    "danger":        "#C0392B",
    "bg":            "#F5F7FA",
    "card":          "#FFFFFF",
    "text":          "#1A2B4A",
    "muted":         "#5A6A7E",
    "border":        "#D1DCE8",
}

# Features used for training
FEATURE_COLS = [
    "Age", "MonthlyIncome", "YearsAtCompany",
    "PerformanceRating", "JobSatisfaction",
    "Department_enc", "JobRole_enc",
]

TARGET_COL = "Attrition_bin"


# ════════════════════════════════════════════════════════════════════
#  CLASS: PredictionEngine
# ════════════════════════════════════════════════════════════════════
class PredictionEngine:
    """
    Handles ML training, evaluation, and single-record prediction
    for employee attrition (Avalanche Risk) detection.
    """

    def __init__(self, data_manager):
        self.dm           = data_manager
        self.models       = {}          # Dict: model_name → trained model
        self.scalers      = {}          # Dict: model_name → scaler
        self.label_encoders = {}        # Dict: col → LabelEncoder
        self.metrics      = {}          # Dict: model_name → metric dict
        self.best_model   = None        # str: name of best model
        self.is_trained   = False
        self.feature_names = []         # List of feature names used

        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        self._try_load_models()

    # ── Preprocessing ────────────────────────────────────────────────

    def _preprocess(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
        """
        Full preprocessing pipeline:
         1. Drop rows with missing target
         2. Encode target: Yes→1, No→0
         3. Label-encode categorical columns
         4. Select feature columns
         5. Fill missing values with median
        Returns (X, y).
        """
        df = df.copy()

        # 1. Target engineering
        if "Attrition" not in df.columns:
            raise ValueError("Dataset missing 'Attrition' column.")
        df[TARGET_COL] = df["Attrition"].map({"Yes": 1, "No": 0})
        df = df.dropna(subset=[TARGET_COL])
        y = df[TARGET_COL].astype(int)

        # 2. Label encoding for categorical columns
        for col, enc_col in [("Department", "Department_enc"),
                              ("JobRole",    "JobRole_enc")]:
            if col in df.columns:
                le = LabelEncoder()
                df[enc_col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
            else:
                df[enc_col] = 0

        # 3. Numeric coercion
        for col in ["Age", "MonthlyIncome", "YearsAtCompany",
                    "PerformanceRating", "JobSatisfaction"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            else:
                df[col] = 0

        # 4. Select features
        available = [f for f in FEATURE_COLS if f in df.columns]
        self.feature_names = available
        X = df[available].copy()

        # 5. Impute missing values with median
        imputer = SimpleImputer(strategy="median")
        X = pd.DataFrame(imputer.fit_transform(X), columns=available)

        return X, y

    # ── Training ─────────────────────────────────────────────────────

    def train(self, callback=None) -> dict:
        """
        Train Logistic Regression and Decision Tree models.
        Returns metrics dict. Calls callback(msg) for progress updates.
        """
        def _log(msg):
            if callback:
                callback(msg)
            print(f"[PredictionEngine] {msg}")

        df = self.dm.df.copy()
        if df.empty:
            _log("No data available for training.")
            return {}

        _log("Preparing expedition data...")
        try:
            X, y = self._preprocess(df)
        except Exception as e:
            _log(f"Preprocessing failed: {e}")
            return {}

        if len(y.unique()) < 2:
            _log("Dataset has only one class — cannot train.")
            return {}

        _log("Splitting into training/test sets (80/20)...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.20, random_state=42, stratify=y)

        model_defs = {
            "Logistic Regression": LogisticRegression(
                max_iter=1000, random_state=42, class_weight="balanced"),
            "Decision Tree": DecisionTreeClassifier(
                max_depth=8, random_state=42, class_weight="balanced",
                min_samples_split=10, min_samples_leaf=5),
        }

        self.metrics = {}
        best_f1 = -1

        for name, model in model_defs.items():
            _log(f"Training {name}...")
            try:
                scaler = StandardScaler()
                X_tr_s = scaler.fit_transform(X_train)
                X_te_s = scaler.transform(X_test)

                model.fit(X_tr_s, y_train)
                y_pred = model.predict(X_te_s)

                acc  = accuracy_score(y_test, y_pred)
                prec = precision_score(y_test, y_pred, zero_division=0)
                rec  = recall_score(y_test, y_pred, zero_division=0)
                f1   = f1_score(y_test, y_pred, zero_division=0)
                cm   = confusion_matrix(y_test, y_pred)

                self.metrics[name] = {
                    "accuracy":   round(acc  * 100, 2),
                    "precision":  round(prec * 100, 2),
                    "recall":     round(rec  * 100, 2),
                    "f1_score":   round(f1   * 100, 2),
                    "confusion_matrix": cm.tolist(),
                    "trained_on": len(X_train),
                    "tested_on":  len(X_test),
                }
                self.models[name]  = model
                self.scalers[name] = scaler

                _log(f"  OK {name}: Accuracy={acc*100:.1f}% | F1={f1*100:.1f}%")

                if f1 > best_f1:
                    best_f1 = f1
                    self.best_model = name

            except Exception as e:
                _log(f"  FAIL {name} failed: {e}")
                self.metrics[name] = {"error": str(e)}

        self.is_trained = True
        self.dm.update_setting("last_model", self.best_model)
        _log(f"\nBest Model: {self.best_model} (F1={best_f1*100:.1f}%)")
        self._save_models()
        return self.metrics

    # ── Prediction ───────────────────────────────────────────────────

    def predict(self, input_data: dict,
                model_name: str = None,
                employee_id: str = "Unknown",
                employee_name: str = "Unknown") -> dict:
        """
        Predict attrition for a single employee.

        input_data keys expected:
          Age, MonthlyIncome, YearsAtCompany,
          PerformanceRating, JobSatisfaction,
          Department, JobRole

        Returns dict with: prediction, confidence, risk_level, model_used
        """
        if not self.is_trained:
            return {"error": "Models not trained. Please train first."}

        model_name = model_name or self.best_model
        if model_name not in self.models:
            return {"error": f"Model '{model_name}' not found."}

        try:
            # Build feature row
            row = {}
            for col in ["Age", "MonthlyIncome", "YearsAtCompany",
                        "PerformanceRating", "JobSatisfaction"]:
                row[col] = float(input_data.get(col, 0))

            for col, enc_col in [("Department", "Department_enc"),
                                  ("JobRole",    "JobRole_enc")]:
                le = self.label_encoders.get(col)
                raw = str(input_data.get(col, ""))
                if le and raw in le.classes_:
                    row[enc_col] = le.transform([raw])[0]
                elif le and len(le.classes_) > 0:
                    # Unknown category → use most common class index
                    row[enc_col] = 0
                else:
                    row[enc_col] = 0

            X = pd.DataFrame([row])[self.feature_names]
            X_scaled = self.scalers[model_name].transform(X)

            pred     = self.models[model_name].predict(X_scaled)[0]
            prob     = self.models[model_name].predict_proba(X_scaled)[0]
            conf     = round(max(prob) * 100, 1)
            leave_prob = round(prob[1] * 100, 1) if len(prob) > 1 else conf

            if pred == 1:
                prediction  = "Leave"
                result_text = "⚠️ Avalanche Risk Detected"
                result_sub  = "Employee Likely to Leave (Attrition Risk)"
                risk_level  = ("Critical Risk" if leave_prob >= 80 else
                               "High Risk"     if leave_prob >= 60 else
                               "Moderate Risk")
            else:
                prediction  = "Stay"
                result_text = "✅ Safe Route Identified"
                result_sub  = "Employee Likely to Stay (Low Attrition Risk)"
                risk_level  = "Low Risk"

            # Persist to history
            self.dm.save_prediction(
                employee_id, employee_name, prediction, leave_prob, model_name)

            return {
                "prediction":   prediction,
                "result_text":  result_text,
                "result_sub":   result_sub,
                "confidence":   conf,
                "leave_prob":   leave_prob,
                "risk_level":   risk_level,
                "model_used":   model_name,
            }

        except Exception as e:
            return {"error": f"Prediction failed: {e}"}

    # ── Model Persistence ────────────────────────────────────────────

    def _save_models(self):
        try:
            for name, model in self.models.items():
                fname = name.lower().replace(" ", "_")
                joblib.dump(model, MODELS_DIR / f"{fname}_model.pkl")
                joblib.dump(self.scalers[name], MODELS_DIR / f"{fname}_scaler.pkl")
            joblib.dump(self.label_encoders, MODELS_DIR / "label_encoders.pkl")
            joblib.dump(self.feature_names,  MODELS_DIR / "feature_names.pkl")
            print("[PredictionEngine] Models saved.")
        except Exception as e:
            print(f"[PredictionEngine] Save error: {e}")

    def _try_load_models(self):
        """Attempt to load pre-trained models from disk."""
        try:
            le_path = MODELS_DIR / "label_encoders.pkl"
            fn_path = MODELS_DIR / "feature_names.pkl"
            if not le_path.exists():
                return

            self.label_encoders = joblib.load(le_path)
            self.feature_names  = joblib.load(fn_path)

            for name in ["Logistic Regression", "Decision Tree"]:
                fname = name.lower().replace(" ", "_")
                m_path = MODELS_DIR / f"{fname}_model.pkl"
                s_path = MODELS_DIR / f"{fname}_scaler.pkl"
                if m_path.exists() and s_path.exists():
                    self.models[name]  = joblib.load(m_path)
                    self.scalers[name] = joblib.load(s_path)

            if self.models:
                self.is_trained = True
                self.best_model = self.dm.settings.get(
                    "last_model", list(self.models.keys())[0])
                print(f"[PredictionEngine] Loaded models: {list(self.models.keys())}")
        except Exception as e:
            print(f"[PredictionEngine] Model load error: {e}")

    # ── Visualization Helpers ────────────────────────────────────────

    def get_metrics_dataframe(self) -> pd.DataFrame:
        """Return model metrics as a DataFrame for the comparison table."""
        if not self.metrics:
            return pd.DataFrame()
        rows = []
        for name, m in self.metrics.items():
            if "error" in m:
                rows.append({"Model": name, "Status": "Error",
                             "Accuracy %": "—", "Precision %": "—",
                             "Recall %": "—", "F1 Score %": "—"})
            else:
                rows.append({
                    "Model":        name,
                    "Accuracy %":   m.get("accuracy",  0),
                    "Precision %":  m.get("precision", 0),
                    "Recall %":     m.get("recall",    0),
                    "F1 Score %":   m.get("f1_score",  0),
                    "Train Set":    m.get("trained_on", 0),
                    "Test Set":     m.get("tested_on",  0),
                })
        df = pd.DataFrame(rows)
        return df

    def plot_confusion_matrices(self) -> plt.Figure:
        """Plot confusion matrices for both models side by side."""
        fig, axes = plt.subplots(1, len(self.metrics), figsize=(10, 4),
                                 tight_layout=True)
        fig.patch.set_facecolor(C["bg"])

        if len(self.metrics) == 1:
            axes = [axes]

        for ax, (name, m) in zip(axes, self.metrics.items()):
            if "confusion_matrix" not in m:
                ax.text(0.5, 0.5, "N/A", ha="center", va="center")
                ax.axis("off")
                continue

            cm = np.array(m["confusion_matrix"])
            im = ax.imshow(cm, interpolation="nearest",
                           cmap=plt.cm.Blues)
            ax.set_title(f"{name}\nConfusion Matrix",
                         color=C["primary"], fontsize=10, fontweight="bold")

            classes = ["Stay (Safe)", "Leave (Risk)"]
            tick_marks = np.arange(len(classes))
            ax.set_xticks(tick_marks)
            ax.set_yticks(tick_marks)
            ax.set_xticklabels(classes, fontsize=8)
            ax.set_yticklabels(classes, fontsize=8)
            ax.set_ylabel("True Label", color=C["muted"], fontsize=8)
            ax.set_xlabel("Predicted Label", color=C["muted"], fontsize=8)

            thresh = cm.max() / 2.0
            for i in range(cm.shape[0]):
                for j in range(cm.shape[1]):
                    ax.text(j, i, str(cm[i, j]),
                            ha="center", va="center", fontsize=11,
                            fontweight="bold",
                            color="white" if cm[i, j] > thresh else C["text"])

            ax.set_facecolor(C["card"])
            for spine in ax.spines.values():
                spine.set_color(C["border"])

        return fig

    def plot_model_comparison_bar(self) -> plt.Figure:
        """Bar chart comparing model metrics."""
        df = self.get_metrics_dataframe()
        if df.empty:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.text(0.5, 0.5, "No metrics yet — Train models first.",
                    ha="center", va="center", color=C["muted"])
            ax.axis("off")
            fig.patch.set_facecolor(C["bg"])
            return fig

        metric_cols = ["Accuracy %", "Precision %", "Recall %", "F1 Score %"]
        available   = [c for c in metric_cols if c in df.columns]
        models      = df["Model"].tolist()
        x           = np.arange(len(available))
        width       = 0.35

        fig, ax = plt.subplots(figsize=(9, 5), tight_layout=True)
        fig.patch.set_facecolor(C["bg"])
        ax.set_facecolor(C["card"])

        bar_colors = [C["primary"], C["success"]]
        for i, (model, color) in enumerate(zip(models, bar_colors)):
            row = df[df["Model"] == model].iloc[0]
            vals = [float(row.get(c, 0)) for c in available]
            bars = ax.bar(x + i * width, vals, width,
                          label=model, color=color,
                          edgecolor="white", linewidth=0.8)
            for bar in bars:
                h = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2, h + 0.3,
                        f"{h:.1f}%", ha="center", va="bottom",
                        fontsize=8, fontweight="bold", color=C["text"])

        ax.set_xlabel("Metric", color=C["muted"], fontsize=9)
        ax.set_ylabel("Score (%)", color=C["muted"], fontsize=9)
        ax.set_title("🏆 Model Comparison — Logistic Regression vs Decision Tree\n"
                     "(Summit Survival Predictor Performance)",
                     color=C["primary"], fontsize=11, fontweight="bold")
        ax.set_xticks(x + width / 2)
        ax.set_xticklabels(available, fontsize=9)
        ax.set_ylim(0, 115)
        ax.legend(fontsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(C["border"])
        ax.spines["bottom"].set_color(C["border"])
        ax.tick_params(colors=C["muted"])

        # Best model annotation
        if self.best_model:
            best_row = df[df["Model"] == self.best_model].iloc[0]
            ann_text = (f"🏆 Best Model: {self.best_model}\n"
                        f"Accuracy: {best_row.get('Accuracy %', 0):.1f}%  "
                        f"F1: {best_row.get('F1 Score %', 0):.1f}%")
            ax.annotate(ann_text, xy=(0.98, 0.97), xycoords="axes fraction",
                        ha="right", va="top", fontsize=9, fontweight="bold",
                        color=C["success"],
                        bbox=dict(boxstyle="round,pad=0.4",
                                  facecolor=C["card"],
                                  edgecolor=C["success"],
                                  linewidth=1.5))
        return fig
