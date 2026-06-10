# src/04_naive_sequential_training.py

import os
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, f1_score, recall_score, precision_score, confusion_matrix
from sklearn.utils.class_weight import compute_sample_weight


# -----------------------------
# 1. Define task files
# -----------------------------

task_files = [
    ("task_1_generic", "data/processed/tasks_disjoint_normal/task_1_generic.csv"),
    ("task_2_exploits", "data/processed/tasks_disjoint_normal/task_2_exploits.csv"),
    ("task_3_fuzzers", "data/processed/tasks_disjoint_normal/task_3_fuzzers.csv"),
    ("task_4_dos", "data/processed/tasks_disjoint_normal/task_4_dos.csv"),
    ("task_5_reconnaissance", "data/processed/tasks_disjoint_normal/task_5_reconnaissance.csv"),
    ("task_6_rare_attacks", "data/processed/tasks_disjoint_normal/task_6_rare_attacks.csv"),
]

target = "label"
drop_cols = ["id", "attack_cat", target]

os.makedirs("results/tables", exist_ok=True)


# -----------------------------
# 2. Load and split each task
# -----------------------------

task_data = {}

for task_name, file_path in task_files:
    df = pd.read_csv(file_path)

    X = df.drop(columns=drop_cols)
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y
    )

    task_data[task_name] = {
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
    }

    print(f"{task_name}:")
    print("  Train:", X_train.shape, "Test:", X_test.shape)
    print("  Train label counts:")
    print(y_train.value_counts().to_dict())
    print()


# -----------------------------
# 3. Fit one shared preprocessor
# -----------------------------
# Important:
# SGDClassifier learns incrementally, but the feature columns must stay the same.
# So we fit the encoder/scaler once using all task training data.

all_X_train = pd.concat(
    [task_data[name]["X_train"] for name, _ in task_files],
    ignore_index=True
)

categorical_cols = all_X_train.select_dtypes(include=["object"]).columns.tolist()
numeric_cols = all_X_train.select_dtypes(exclude=["object"]).columns.tolist()

print("Categorical columns:", categorical_cols)
print("Number of numeric columns:", len(numeric_cols))

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
        ("num", StandardScaler(with_mean=False), numeric_cols),
    ]
)

preprocessor.fit(all_X_train)


# -----------------------------
# 4. Initialize continual model
# -----------------------------
# SGDClassifier supports partial_fit, so it can learn task-by-task.

model = SGDClassifier(
    loss="log_loss",
    random_state=42,
    max_iter=1,
    learning_rate="optimal",
    penalty="l2"
)

classes = np.array([0, 1])


# -----------------------------
# 5. Sequential training and evaluation
# -----------------------------

all_results = []
performance_matrix = {}

for train_step, (current_task_name, _) in enumerate(task_files, start=1):
    print("\n======================================")
    print(f"Training step {train_step}: {current_task_name}")
    print("======================================")

    X_train = task_data[current_task_name]["X_train"]
    y_train = task_data[current_task_name]["y_train"]

    X_train_transformed = preprocessor.transform(X_train)

    # Use sample weights to reduce imbalance effects.
    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)

    if train_step == 1:
        model.partial_fit(
            X_train_transformed,
            y_train,
            classes=classes,
            sample_weight=sample_weights
        )
    else:
        model.partial_fit(
            X_train_transformed,
            y_train,
            sample_weight=sample_weights
        )

    # Evaluate on all tasks after this training step.
    for eval_task_name, _ in task_files:
        X_test = task_data[eval_task_name]["X_test"]
        y_test = task_data[eval_task_name]["y_test"]

        X_test_transformed = preprocessor.transform(X_test)
        preds = model.predict(X_test_transformed)

        acc = accuracy_score(y_test, preds)
        macro_f1 = f1_score(y_test, preds, average="macro")
        attack_recall = recall_score(y_test, preds, zero_division=0)
        precision = precision_score(y_test, preds, zero_division=0)

        cm = confusion_matrix(y_test, preds)
        tn, fp, fn, tp = cm.ravel()
        false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else 0

        result = {
            "method": "naive_sequential_sgd",
            "train_step": train_step,
            "trained_on": current_task_name,
            "evaluated_on": eval_task_name,
            "accuracy": acc,
            "macro_f1": macro_f1,
            "attack_recall": attack_recall,
            "precision": precision,
            "false_positive_rate": false_positive_rate,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "true_positives": tp,
        }

        all_results.append(result)

        performance_matrix[(train_step, eval_task_name)] = macro_f1

        print(
            f"Eval on {eval_task_name}: "
            f"Acc={acc:.4f}, MacroF1={macro_f1:.4f}, "
            f"Recall={attack_recall:.4f}, FPR={false_positive_rate:.4f}"
        )


# -----------------------------
# 6. Save detailed results
# -----------------------------

results_df = pd.DataFrame(all_results)
results_path = "results/tables/v2_naive_sequential_results.csv"
results_df.to_csv(results_path, index=False)

print("\nSaved detailed results to:", results_path)


# -----------------------------
# 7. Compute forgetting
# -----------------------------
# For each task, forgetting = best previous macro F1 - final macro F1.
# We only compute this for tasks that were seen before the final step.

final_step = len(task_files)
forgetting_rows = []

for task_name, _ in task_files:
    task_history = results_df[results_df["evaluated_on"] == task_name]

    best_macro_f1 = task_history["macro_f1"].max()
    final_macro_f1 = task_history[task_history["train_step"] == final_step]["macro_f1"].values[0]

    forgetting = best_macro_f1 - final_macro_f1

    forgetting_rows.append({
        "method": "naive_sequential_sgd",
        "task": task_name,
        "best_macro_f1": best_macro_f1,
        "final_macro_f1": final_macro_f1,
        "forgetting": forgetting
    })

forgetting_df = pd.DataFrame(forgetting_rows)
forgetting_path = "results/tables/v2_naive_sequential_forgetting.csv"
forgetting_df.to_csv(forgetting_path, index=False)

print("\nSaved forgetting results to:", forgetting_path)
print("\nForgetting summary:")
print(forgetting_df)

print("\nAverage forgetting:", forgetting_df["forgetting"].mean())