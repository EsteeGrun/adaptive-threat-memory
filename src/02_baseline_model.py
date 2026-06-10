# src/02_baseline_model.py

import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    recall_score,
    precision_score,
    confusion_matrix,
    classification_report
)

# -----------------------------
# 1. Load data
# -----------------------------

train_path = "data/raw/UNSW_NB15_training-set.csv"
test_path = "data/raw/UNSW_NB15_testing-set.csv"

train_df = pd.read_csv(train_path)
test_df = pd.read_csv(test_path)

print("Training shape:", train_df.shape)
print("Testing shape:", test_df.shape)

# -----------------------------
# 2. Define target and features
# -----------------------------

target = "label"

# Drop id because it is just an identifier.
# Drop attack_cat for now because we are doing binary classification.
drop_cols = ["id", "attack_cat", target]

X_train = train_df.drop(columns=drop_cols)
y_train = train_df[target]

X_test = test_df.drop(columns=drop_cols)
y_test = test_df[target]

# -----------------------------
# 3. Identify column types
# -----------------------------

categorical_cols = X_train.select_dtypes(include=["object"]).columns.tolist()
numeric_cols = X_train.select_dtypes(exclude=["object"]).columns.tolist()

print("\nCategorical columns:", categorical_cols)
print("Number of numeric columns:", len(numeric_cols))

# -----------------------------
# 4. Preprocessing
# -----------------------------

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
        ("num", StandardScaler(), numeric_cols),
    ]
)

# -----------------------------
# 5. Model 1: Logistic Regression
# -----------------------------

log_reg_model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ]
)

print("\nTraining Logistic Regression...")
log_reg_model.fit(X_train, y_train)

log_preds = log_reg_model.predict(X_test)

print("\n==============================")
print("Logistic Regression Results")
print("==============================")
print("Accuracy:", accuracy_score(y_test, log_preds))
print("Macro F1:", f1_score(y_test, log_preds, average="macro"))
print("Attack Recall:", recall_score(y_test, log_preds))
print("Precision:", precision_score(y_test, log_preds))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, log_preds))
print("\nClassification Report:")
print(classification_report(y_test, log_preds))

# -----------------------------
# 6. Model 2: Random Forest
# -----------------------------

rf_model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight="balanced",
            n_jobs=-1
        ))
    ]
)

print("\nTraining Random Forest...")
rf_model.fit(X_train, y_train)

rf_preds = rf_model.predict(X_test)

print("\n==============================")
print("Random Forest Results")
print("==============================")
print("Accuracy:", accuracy_score(y_test, rf_preds))
print("Macro F1:", f1_score(y_test, rf_preds, average="macro"))
print("Attack Recall:", recall_score(y_test, rf_preds))
print("Precision:", precision_score(y_test, rf_preds))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, rf_preds))
print("\nClassification Report:")
print(classification_report(y_test, rf_preds))

# -----------------------------
# 7. Save results
# -----------------------------

results = pd.DataFrame([
    {
        "model": "Logistic Regression",
        "accuracy": accuracy_score(y_test, log_preds),
        "macro_f1": f1_score(y_test, log_preds, average="macro"),
        "attack_recall": recall_score(y_test, log_preds),
        "precision": precision_score(y_test, log_preds),
    },
    {
        "model": "Random Forest",
        "accuracy": accuracy_score(y_test, rf_preds),
        "macro_f1": f1_score(y_test, rf_preds, average="macro"),
        "attack_recall": recall_score(y_test, rf_preds),
        "precision": precision_score(y_test, rf_preds),
    }
])

results.to_csv("results/tables/baseline_results.csv", index=False)

print("\nSaved results to results/tables/baseline_results.csv")
print(results)