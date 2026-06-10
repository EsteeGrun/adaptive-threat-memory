# src/14b_random_replay_memory_ablation.py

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
# 1. Setup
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

memory_sizes = [1000, 3000, 6000, 10000]
examples_per_task_to_add = 1000
random_state = 42

os.makedirs("results/tables", exist_ok=True)
os.makedirs("results/figures", exist_ok=True)


# -----------------------------
# 2. Load and split task data once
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

    print(f"{task_name}: train={X_train.shape}, test={X_test.shape}")


# -----------------------------
# 3. Fit shared preprocessor
# -----------------------------

all_X_train = pd.concat(
    [task_data[name]["X_train"] for name, _ in task_files],
    ignore_index=True
)

categorical_cols = all_X_train.select_dtypes(include=["object"]).columns.tolist()
numeric_cols = all_X_train.select_dtypes(exclude=["object"]).columns.tolist()

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
        ("num", StandardScaler(with_mean=False), numeric_cols),
    ]
)

preprocessor.fit(all_X_train)

classes = np.array([0, 1])


# -----------------------------
# 4. Memory update helper
# -----------------------------

def update_memory_random(
    memory_X,
    memory_y,
    new_X,
    new_y,
    examples_to_add,
    max_memory_size,
    rng,
    random_state
):
    """
    Random replay memory.
    Adds balanced random examples from the current task,
    then trims total memory to max_memory_size.
    """

    new_data = new_X.copy()
    new_data["_label"] = new_y.values

    normal_examples = new_data[new_data["_label"] == 0]
    attack_examples = new_data[new_data["_label"] == 1]

    half = examples_to_add // 2

    normal_sample = normal_examples.sample(
        n=min(half, len(normal_examples)),
        random_state=random_state
    )

    attack_sample = attack_examples.sample(
        n=min(examples_to_add - len(normal_sample), len(attack_examples)),
        random_state=random_state
    )

    selected = pd.concat([normal_sample, attack_sample], ignore_index=True)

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
# 5. Run one experiment
# -----------------------------

def run_random_replay_experiment(memory_size):
    print("\n======================================")
    print(f"Running Random Replay with memory_size={memory_size}")
    print("======================================")

    rng = np.random.default_rng(random_state + memory_size)

    memory_X = pd.DataFrame()
    memory_y = pd.Series(dtype=int)

    model = SGDClassifier(
        loss="log_loss",
        random_state=random_state,
        max_iter=1,
        learning_rate="optimal",
        penalty="l2"
    )

    all_results = []

    for train_step, (current_task_name, _) in enumerate(task_files, start=1):
        current_X_train = task_data[current_task_name]["X_train"]
        current_y_train = task_data[current_task_name]["y_train"]

        if len(memory_X) > 0:
            train_X = pd.concat([current_X_train, memory_X], ignore_index=True)
            train_y = pd.concat([current_y_train, memory_y], ignore_index=True)
        else:
            train_X = current_X_train
            train_y = current_y_train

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

        memory_X, memory_y = update_memory_random(
            memory_X=memory_X,
            memory_y=memory_y,
            new_X=current_X_train,
            new_y=current_y_train,
            examples_to_add=examples_per_task_to_add,
            max_memory_size=memory_size,
            rng=rng,
            random_state=random_state
        )

        print(
            f"Step {train_step}, trained on {current_task_name}, "
            f"memory={len(memory_X)}"
        )

        for eval_task_name, _ in task_files:
            X_test = task_data[eval_task_name]["X_test"]
            y_test = task_data[eval_task_name]["y_test"]

            X_test_transformed = preprocessor.transform(X_test)
            preds = model.predict(X_test_transformed)

            acc = accuracy_score(y_test, preds)
            macro_f1 = f1_score(y_test, preds, average="macro")
            attack_recall = recall_score(y_test, preds, zero_division=0)
            precision = precision_score(y_test, preds, zero_division=0)

            cm = confusion_matrix(y_test, preds, labels=[0, 1])
            tn, fp, fn, tp = cm.ravel()

            false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else 0

            all_results.append({
                "method": "random_replay_sgd",
                "memory_size": memory_size,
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
            })

    results_df = pd.DataFrame(all_results)

    final_step = len(task_files)

    forgetting_rows = []

    for task_name, _ in task_files:
        task_history = results_df[results_df["evaluated_on"] == task_name]

        best_macro_f1 = task_history["macro_f1"].max()
        final_macro_f1 = task_history[
            task_history["train_step"] == final_step
        ]["macro_f1"].values[0]

        forgetting = best_macro_f1 - final_macro_f1

        forgetting_rows.append({
            "method": "random_replay_sgd",
            "memory_size": memory_size,
            "task": task_name,
            "best_macro_f1": best_macro_f1,
            "final_macro_f1": final_macro_f1,
            "forgetting": forgetting
        })

    forgetting_df = pd.DataFrame(forgetting_rows)

    final_results = results_df[results_df["train_step"] == final_step]

    summary = {
        "method": "random_replay_sgd",
        "memory_size": memory_size,
        "average_forgetting": forgetting_df["forgetting"].mean(),
        "max_forgetting": forgetting_df["forgetting"].max(),
        "average_final_macro_f1": final_results["macro_f1"].mean(),
        "average_attack_recall": final_results["attack_recall"].mean(),
        "average_false_positive_rate": final_results["false_positive_rate"].mean(),
        "average_precision": final_results["precision"].mean(),
        "average_accuracy": final_results["accuracy"].mean(),
    }

    print("\nSummary for memory_size =", memory_size)
    print(summary)

    return results_df, forgetting_df, summary


# -----------------------------
# 6. Run all memory sizes
# -----------------------------

all_results = []
all_forgetting = []
all_summaries = []

for memory_size in memory_sizes:
    results_df, forgetting_df, summary = run_random_replay_experiment(memory_size)

    all_results.append(results_df)
    all_forgetting.append(forgetting_df)
    all_summaries.append(summary)

all_results_df = pd.concat(all_results, ignore_index=True)
all_forgetting_df = pd.concat(all_forgetting, ignore_index=True)
summary_df = pd.DataFrame(all_summaries)

all_results_df.to_csv(
    "results/tables/v2_random_replay_memory_ablation_results.csv",
    index=False
)

all_forgetting_df.to_csv(
    "results/tables/v2_random_replay_memory_ablation_forgetting.csv",
    index=False
)

summary_df.to_csv(
    "results/tables/v2_random_replay_memory_ablation_summary.csv",
    index=False
)

print("\n==============================")
print("Memory Ablation Summary")
print("==============================")
print(summary_df)

print("\nSaved:")
print("results/tables/v2_random_replay_memory_ablation_results.csv")
print("results/tables/v2_random_replay_memory_ablation_forgetting.csv")
print("results/tables/v2_random_replay_memory_ablation_summary.csv")


# -----------------------------
# 7. Plot memory-size tradeoffs
# -----------------------------

plt.figure(figsize=(8, 5))
plt.plot(summary_df["memory_size"], summary_df["average_forgetting"], marker="o")
plt.xlabel("Replay Memory Size")
plt.ylabel("Average Forgetting")
plt.title("Random Replay: Memory Size vs Forgetting")
plt.tight_layout()
plt.savefig("results/figures/v2_random_replay_memory_size_vs_forgetting.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(summary_df["memory_size"], summary_df["average_final_macro_f1"], marker="o", label="Macro F1")
plt.plot(summary_df["memory_size"], summary_df["average_attack_recall"], marker="o", label="Attack Recall")
plt.plot(summary_df["memory_size"], summary_df["average_false_positive_rate"], marker="o", label="False Positive Rate")
plt.xlabel("Replay Memory Size")
plt.ylabel("Score")
plt.title("Random Replay: Memory Size Tradeoffs")
plt.legend()
plt.tight_layout()
plt.savefig("results/figures/v2_random_replay_memory_size_tradeoffs.png", dpi=300)
plt.close()

print("\nSaved figures:")
print("results/figures/v2_random_replay_memory_size_vs_forgetting.png")
print("results/figures/v2_random_replay_memory_size_tradeoffs.png")