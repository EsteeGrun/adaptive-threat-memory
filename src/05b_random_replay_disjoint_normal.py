# src/05_replay_sequential_training.py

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
# 2. Replay buffer settings
# -----------------------------

memory_size = 6000
examples_per_task_to_add = 1000
random_state = 42

rng = np.random.default_rng(random_state)

memory_X = pd.DataFrame()
memory_y = pd.Series(dtype=int)


# -----------------------------
# 3. Load and split each task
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
    print("  Train label counts:")
    print(y_train.value_counts().to_dict())
    print()


# -----------------------------
# 4. Fit one shared preprocessor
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
# 5. Initialize continual model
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
# 6. Helper: update replay memory
# -----------------------------

def update_memory(memory_X, memory_y, new_X, new_y, examples_to_add, max_memory_size):
    """
    Random replay memory.
    Adds examples from the current task, then trims memory to max size.
    Keeps a balanced sample from the current task when possible.
    """

    new_data = new_X.copy()
    new_data["_label"] = new_y.values

    # Try to add half normal and half attack examples.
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

    # If memory is too large, randomly trim it.
    if len(updated_X) > max_memory_size:
        keep_indices = rng.choice(len(updated_X), size=max_memory_size, replace=False)
        updated_X = updated_X.iloc[keep_indices].reset_index(drop=True)
        updated_y = updated_y.iloc[keep_indices].reset_index(drop=True)

    return updated_X.reset_index(drop=True), updated_y.reset_index(drop=True)


# -----------------------------
# 7. Sequential training with replay
# -----------------------------

all_results = []

for train_step, (current_task_name, _) in enumerate(task_files, start=1):
    print("\n======================================")
    print(f"Training step {train_step}: {current_task_name}")
    print("======================================")

    current_X_train = task_data[current_task_name]["X_train"]
    current_y_train = task_data[current_task_name]["y_train"]

    # Combine current task with replay memory.
    if len(memory_X) > 0:
        train_X = pd.concat([current_X_train, memory_X], ignore_index=True)
        train_y = pd.concat([current_y_train, memory_y], ignore_index=True)
        print(f"Using replay memory: {len(memory_X)} examples")
    else:
        train_X = current_X_train
        train_y = current_y_train
        print("No replay memory yet.")

    print("Training data size:", train_X.shape)
    print("Training label counts:", train_y.value_counts().to_dict())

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

    # Update replay memory after training on current task.
    memory_X, memory_y = update_memory(
        memory_X=memory_X,
        memory_y=memory_y,
        new_X=current_X_train,
        new_y=current_y_train,
        examples_to_add=examples_per_task_to_add,
        max_memory_size=memory_size
    )

    print("Updated memory size:", len(memory_X))
    print("Memory label counts:", memory_y.value_counts().to_dict())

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
            "method": "random_replay_sgd",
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
            "memory_size": len(memory_X),
        }

        all_results.append(result)

        print(
            f"Eval on {eval_task_name}: "
            f"Acc={acc:.4f}, MacroF1={macro_f1:.4f}, "
            f"Recall={attack_recall:.4f}, FPR={false_positive_rate:.4f}"
        )


# -----------------------------
# 8. Save detailed results
# -----------------------------

results_df = pd.DataFrame(all_results)
results_path = "results/tables/v2_random_replay_results.csv"
results_df.to_csv(results_path, index=False)

print("\nSaved detailed results to:", results_path)


# -----------------------------
# 9. Compute forgetting
# -----------------------------

final_step = len(task_files)
forgetting_rows = []

for task_name, _ in task_files:
    task_history = results_df[results_df["evaluated_on"] == task_name]

    best_macro_f1 = task_history["macro_f1"].max()
    final_macro_f1 = task_history[task_history["train_step"] == final_step]["macro_f1"].values[0]

    forgetting = best_macro_f1 - final_macro_f1

    forgetting_rows.append({
        "method": "random_replay_sgd",
        "task": task_name,
        "best_macro_f1": best_macro_f1,
        "final_macro_f1": final_macro_f1,
        "forgetting": forgetting
    })

forgetting_df = pd.DataFrame(forgetting_rows)
forgetting_path = "results/tables/v2_random_replay_forgetting.csv"
forgetting_df.to_csv(forgetting_path, index=False)

print("\nSaved forgetting results to:", forgetting_path)
print("\nForgetting summary:")
print(forgetting_df)

print("\nAverage forgetting:", forgetting_df["forgetting"].mean())