import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

EXPERIMENT_NAME = "heart-failure-classification"

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment(EXPERIMENT_NAME)

df = pd.read_csv("heart_failure_clinical_records_dataset.csv")
X = df.drop(columns=["DEATH_EVENT", "time"])
y = df["DEATH_EVENT"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

CONFIGS = [
    ("rf_baseline", "RandomForest", RandomForestClassifier,
     {"n_estimators": 200, "class_weight": "balanced"}, False),
    ("rf_depth5", "RandomForest", RandomForestClassifier,
     {"n_estimators": 100, "max_depth": 5, "class_weight": "balanced"}, False),
    ("rf_deep", "RandomForest", RandomForestClassifier,
     {"n_estimators": 300, "max_depth": 8, "min_samples_leaf": 3,
      "class_weight": "balanced"}, False),
    ("logreg_scaled", "LogisticRegression", LogisticRegression,
     {"C": 1.0, "max_iter": 1000, "class_weight": "balanced"}, True),
    ("gboost", "GradientBoosting", GradientBoostingClassifier,
     {"n_estimators": 100, "learning_rate": 0.05, "max_depth": 2}, False),
]

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
results = []

for run_name, model_type, model_class, params, scale in CONFIGS:
    estimator = model_class(random_state=42, **params)
    model = make_pipeline(StandardScaler(), estimator) if scale else estimator

    with mlflow.start_run(run_name=run_name):
        mlflow.log_param("model_type", model_type)
        mlflow.log_param("random_state", 42)
        mlflow.log_params(params)

        cv_f1 = cross_val_score(clone(model), X_train, y_train, cv=cv, scoring="f1")

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        metrics = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred),
            "recall": recall_score(y_test, y_pred),
            "f1_score": f1_score(y_test, y_pred),
            "f1_macro": f1_score(y_test, y_pred, average="macro"),
            "cv_f1_mean": cv_f1.mean(),
            "cv_f1_std": cv_f1.std(),
        }
        mlflow.log_metrics(metrics)

        mlflow.log_text(classification_report(y_test, y_pred), "classification_report.txt")
        mlflow.sklearn.log_model(
            model,
            name="model",
            serialization_format="cloudpickle",
            input_example=X_train.head(3),
        )

    results.append((run_name, metrics))
    print(f"{run_name:15s} accuracy={metrics['accuracy']:.3f} "
          f"f1={metrics['f1_score']:.3f} cv_f1={metrics['cv_f1_mean']:.3f}")

print("\nDone. Start the UI with: mlflow ui --backend-store-uri sqlite:///mlflow.db")
