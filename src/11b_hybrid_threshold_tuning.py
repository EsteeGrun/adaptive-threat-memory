# src/11b_hybrid_threshold_tuning.py

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score, f1_score, recall_score, precision_score, confusion_matrix
from sklearn.utils.class_weight import compute_sample_weight


# -----------------------------
# 1. Define Version 2 task files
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
os.makedirs("results/figures", exist_ok=True)

memory_size = 6000
examples_per_task_to_add = 1000
random_state = 42

rng = np.random.default_rng(random_state)

memory_X = pd.DataFrame()
memory_y = pd.Series(dtype=int)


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
        random_state=random_state,
        stratify=y
    )

    task_data[task_name] = {
        "X_train": X_train.reset_index(drop=True),
        "X_test": X_test.reset_index(drop=True),
        "y_train": y_train.reset_index(drop=True),
        "y_test": y_test.reset_index(drop=True),
    }

    print(f"{task_name}:")
    print("  Train:", X_train.shape, "Test:", X_test.shape)
    print("  Train label counts:", y_train.value_counts().to_dict())
    print()


# -----------------------------
# 3. Fit shared preprocessor
# -----------------------------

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
# 4. Initialize model
# -----------------------------

model = SGDClassifier(
    loss="log_loss",
    random_state=random_state,
    max_iter=1,
    learning_rate="optimal",
    penalty="l2"
)

classes = np.array([0, 1])


# -----------------------------
# 5. Helper functions
# -----------------------------

def balanced_random_sample(new_X, new_y, n_samples):
    temp = new_X.copy()
    temp["_label"] = new_y.values

    normal_examples = temp[temp["_label"] == 0]
    attack_examples = temp[temp["_label"] == 1]

    half = n_samples // 2

    normal_sample = normal_examples.sample(
        n=min(half, len(normal_examples)),
        random_state=random_state
    )

    attack_sample = attack_examples.sample(
        n=min(n_samples - len(normal_sample), len(attack_examples)),
        random_state=random_state
    )

    selected = pd.concat([normal_sample, attack_sample], ignore_index=True)

    selected_y = selected["_label"].astype(int)
    selected_X = selected.drop(columns=["_label"])

    return selected_X, selected_y


def balanced_uncertainty_sample(model, preprocessor, new_X, new_y, n_samples):
    new_X = new_X.reset_index(drop=True)
    new_y = new_y.reset_index(drop=True)

    X_transformed = preprocessor.transform(new_X)

    probs = model.predict_proba(X_transformed)[:, 1]
    uncertainty = np.abs(probs - 0.5)

    temp = new_X.copy()
    temp["_label"] = new_y.values
    temp["_uncertainty"] = uncertainty

    normal_candidates = temp[temp["_label"] == 0].sort_values("_uncertainty")
    attack_candidates = temp[temp["_label"] == 1].sort_values("_uncertainty")

    half = n_samples // 2

    selected_normal = normal_candidates.head(min(half, len(normal_candidates)))
    selected_attack = attack_candidates.head(min(n_samples - len(selected_normal), len(attack_candidates)))

    selected = pd.concat([selected_normal, selected_attack], ignore_index=True)

    selected_y = selected["_label"].astype(int)
    selected_X = selected.drop(columns=["_label", "_uncertainty"])

    return selected_X, selected_y


def update_memory_hybrid(
    model,
    preprocessor,
    memory_X,
    memory_y,
    new_X,
    new_y,
    examples_to_add,
    max_memory_size
):
    random_n = examples_to_add // 2
    uncertain_n = examples_to_add - random_n

    random_X, random_y = balanced_random_sample(
        new_X=new_X,
        new_y=new_y,
        n_samples=random_n
    )

    uncertain_X, uncertain_y = balanced_uncertainty_sample(
        model=model,
        preprocessor=preprocessor,
        new_X=new_X,
        new_y=new_y,
        n_samples=uncertain_n
    )

    selected_X = pd.concat([random_X, uncertain_X], ignore_index=True)
    selected_y = pd.concat([random_y, uncertain_y], ignore_index=True)

    selected = selected_X.copy()
    selected["_label"] = selected_y.values
    selected = selected.drop_duplicates().reset_index(drop=True)

    selected_y = selected["_label"].astype(int)
    selected_X = selected.drop(columns=["_label"])

    updated_X = pd.concat([memory_X, selected_X], ignore_index=True)
    updated_y = pd.concat([memory_y, selected_y], ignore_index=True)

    if len(updated_X) > max_memory_size:
        keep_indices = rng.choice(len(updated_X), size=max_memory_size, replace=False)
        updated_X = updated_X.iloc[keep_indices].reset_index(drop=True)
        updated_y = updated_y.iloc[keep_indices].reset_index(drop=True)

    return updated_X.reset_index(drop=True), updated_y.reset_index(drop=True)


# -----------------------------
# 6. Train Hybrid Replay through all tasks
# -----------------------------

print("\n==============================")
print("Training Hybrid Replay final model")
print("==============================")

for train_step, (current_task_name, _) in enumerate(task_files, start=1):
    print(f"\nTraining step {train_step}: {current_task_name}")

    current_X_train = task_data[current_task_name]["X_train"]
    current_y_train = task_data[current_task_name]["y_train"]

    if len(memory_X) > 0:
        train_X = pd.concat([current_X_train, memory_X], ignore_index=True)
        train_y = pd.concat([current_y_train, memory_y], ignore_index=True)
        print(f"Using hybrid replay memory: {len(memory_X)} examples")
    else:
        train_X = current_X_train
        train_y = current_y_train
        print("No replay memory yet.")

    X_train_transformed = preprocessor.transform(train_X)
    sample_weights = compute_sample_weight(class_weight="balanced", y=train_y)

    if train_step == 1:
        model.partial_fit(
            X_train_transformed,
            train_y,
            classes=classes,
            sample_weight=sample_weights
        )
    else:
        model.partial_fit(
            X_train_transformed,
            train_y,
            sample_weight=sample_weights
        )

    memory_X, memory_y = update_memory_hybrid(
        model=model,
        preprocessor=preprocessor,
        memory_X=memory_X,
        memory_y=memory_y,
        new_X=current_X_train,
        new_y=current_y_train,
        examples_to_add=examples_per_task_to_add,
        max_memory_size=memory_size
    )

    print("Updated memory size:", len(memory_X))
    print("Memory label counts:", memory_y.value_counts().to_dict())


# -----------------------------
# 7. Threshold tuning on final model
# -----------------------------

thresholds = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]

all_threshold_results = []

print("\n==============================")
print("Threshold tuning results")
print("==============================")

for threshold in thresholds:
    task_rows = []

    for eval_task_name, _ in task_files:
        X_test = task_data[eval_task_name]["X_test"]
        y_test = task_data[eval_task_name]["y_test"]

        X_test_transformed = preprocessor.transform(X_test)

        probs = model.predict_proba(X_test_transformed)[:, 1]
        preds = (probs >= threshold).astype(int)

        acc = accuracy_score(y_test, preds)
        macro_f1 = f1_score(y_test, preds, average="macro")
        attack_recall = recall_score(y_test, preds, zero_division=0)
        precision = precision_score(y_test, preds, zero_division=0)

        cm = confusion_matrix(y_test, preds, labels=[0, 1])
        tn, fp, fn, tp = cm.ravel()

        false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else 0

        row = {
            "method": "hybrid_replay_sgd",
            "threshold": threshold,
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

        all_threshold_results.append(row)
        task_rows.append(row)

    task_df = pd.DataFrame(task_rows)

    print(
        f"Threshold {threshold:.2f}: "
        f"Avg MacroF1={task_df['macro_f1'].mean():.4f}, "
        f"Avg Recall={task_df['attack_recall'].mean():.4f}, "
        f"Avg FPR={task_df['false_positive_rate'].mean():.4f}, "
        f"Avg Precision={task_df['precision'].mean():.4f}"
    )


# -----------------------------
# 8. Save threshold results
# -----------------------------

threshold_results = pd.DataFrame(all_threshold_results)
threshold_results.to_csv(
    "results/tables/v2_hybrid_threshold_task_results.csv",
    index=False
)

summary = (
    threshold_results
    .groupby("threshold")
    .agg(
        average_macro_f1=("macro_f1", "mean"),
        average_attack_recall=("attack_recall", "mean"),
        average_false_positive_rate=("false_positive_rate", "mean"),
        average_precision=("precision", "mean"),
        average_accuracy=("accuracy", "mean")
    )
    .reset_index()
)

summary.to_csv(
    "results/tables/v2_hybrid_threshold_summary.csv",
    index=False
)

print("\nSaved threshold task results to:")
print("results/tables/v2_hybrid_threshold_task_results.csv")

print("\nSaved threshold summary to:")
print("results/tables/v2_hybrid_threshold_summary.csv")

print("\n==============================")
print("Threshold Summary")
print("==============================")
print(summary)


# -----------------------------
# 9. Find useful operating points
# -----------------------------

print("\n==============================")
print("Candidate thresholds")
print("==============================")

candidates = summary[
    (summary["average_attack_recall"] >= 0.80) &
    (summary["average_false_positive_rate"] <= 0.10)
]

if len(candidates) > 0:
    print("Thresholds with recall >= 0.80 and FPR <= 0.10:")
    print(candidates)
else:
    print("No threshold achieved both recall >= 0.80 and FPR <= 0.10.")

best_macro = summary.sort_values("average_macro_f1", ascending=False).head(1)
best_fpr = summary.sort_values("average_false_positive_rate", ascending=True).head(1)

print("\nBest threshold by Macro F1:")
print(best_macro)

print("\nLowest FPR threshold:")
print(best_fpr)


# -----------------------------
# 10. Plot threshold tradeoffs
# -----------------------------

plt.figure(figsize=(8, 5))
plt.plot(summary["threshold"], summary["average_attack_recall"], marker="o", label="Attack Recall")
plt.plot(summary["threshold"], summary["average_false_positive_rate"], marker="o", label="False Positive Rate")
plt.plot(summary["threshold"], summary["average_macro_f1"], marker="o", label="Macro F1")
plt.xlabel("Decision Threshold")
plt.ylabel("Score")
plt.title("Hybrid Replay Threshold Tradeoff")
plt.legend()
plt.tight_layout()
plt.savefig("results/figures/v2_hybrid_threshold_tradeoff.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(summary["average_false_positive_rate"], summary["average_attack_recall"], marker="o")
for _, row in summary.iterrows():
    plt.annotate(
        f"{row['threshold']:.2f}",
        (row["average_false_positive_rate"], row["average_attack_recall"])
    )
plt.xlabel("Average False Positive Rate")
plt.ylabel("Average Attack Recall")
plt.title("Hybrid Replay Recall vs False Positive Tradeoff")
plt.tight_layout()
plt.savefig("results/figures/v2_hybrid_recall_vs_fpr.png", dpi=300)
plt.close()

print("\nSaved figures:")
print("results/figures/v2_hybrid_threshold_tradeoff.png")
print("results/figures/v2_hybrid_recall_vs_fpr.png")