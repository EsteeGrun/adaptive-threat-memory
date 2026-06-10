# src/15b_random_replay_feature_importance.py

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import SGDClassifier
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

memory_size = 6000
examples_per_task_to_add = 1000
random_state = 42

os.makedirs("results/tables", exist_ok=True)
os.makedirs("results/figures", exist_ok=True)

rng = np.random.default_rng(random_state)


# -----------------------------
# 2. Load and split task data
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

print("\nCategorical columns:", categorical_cols)
print("Number of numeric columns:", len(numeric_cols))

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
        ("num", StandardScaler(with_mean=False), numeric_cols),
    ]
)

preprocessor.fit(all_X_train)


# -----------------------------
# 4. Replay memory helper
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
# 5. Train final Random Replay model
# -----------------------------

memory_X = pd.DataFrame()
memory_y = pd.Series(dtype=int)

model = SGDClassifier(
    loss="log_loss",
    random_state=random_state,
    max_iter=1,
    learning_rate="optimal",
    penalty="l2"
)

classes = np.array([0, 1])

print("\n==============================")
print("Training final Random Replay model")
print("==============================")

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
        f"Step {train_step}: trained on {current_task_name}, "
        f"memory size={len(memory_X)}"
    )


# -----------------------------
# 6. Extract feature names and coefficients
# -----------------------------

feature_names = preprocessor.get_feature_names_out()
coefficients = model.coef_[0]

importance_df = pd.DataFrame({
    "feature": feature_names,
    "coefficient": coefficients,
})

importance_df["abs_coefficient"] = importance_df["coefficient"].abs()

importance_df["direction"] = np.where(
    importance_df["coefficient"] > 0,
    "pushes_toward_attack",
    "pushes_toward_normal"
)


# Clean feature names
def clean_feature_name(feature_name):
    name = feature_name

    if name.startswith("cat__"):
        name = name.replace("cat__", "", 1)

    if name.startswith("num__"):
        name = name.replace("num__", "", 1)

    return name


importance_df["clean_feature"] = importance_df["feature"].apply(clean_feature_name)


# Identify original feature group
def get_original_feature(clean_name):
    for col in categorical_cols:
        if clean_name.startswith(col + "_"):
            return col
    return clean_name


importance_df["original_feature"] = importance_df["clean_feature"].apply(get_original_feature)


# -----------------------------
# 7. Save full and top feature tables
# -----------------------------

importance_df = importance_df.sort_values("abs_coefficient", ascending=False)

importance_df.to_csv(
    "results/tables/v2_random_replay_all_feature_coefficients.csv",
    index=False
)

top_attack = (
    importance_df[importance_df["coefficient"] > 0]
    .sort_values("coefficient", ascending=False)
    .head(20)
)

top_normal = (
    importance_df[importance_df["coefficient"] < 0]
    .sort_values("coefficient", ascending=True)
    .head(20)
)

top_attack.to_csv(
    "results/tables/v2_random_replay_top_attack_features.csv",
    index=False
)

top_normal.to_csv(
    "results/tables/v2_random_replay_top_normal_features.csv",
    index=False
)

# Aggregate by original feature
group_importance = (
    importance_df
    .groupby("original_feature")
    .agg(
        total_abs_coefficient=("abs_coefficient", "sum"),
        max_abs_coefficient=("abs_coefficient", "max"),
        mean_coefficient=("coefficient", "mean"),
        n_encoded_features=("feature", "count")
    )
    .reset_index()
    .sort_values("total_abs_coefficient", ascending=False)
)

group_importance.to_csv(
    "results/tables/v2_random_replay_feature_group_importance.csv",
    index=False
)


# -----------------------------
# 8. Print key results
# -----------------------------

print("\n==============================")
print("Top features pushing toward ATTACK")
print("==============================")
print(top_attack[["clean_feature", "coefficient", "original_feature"]])

print("\n==============================")
print("Top features pushing toward NORMAL")
print("==============================")
print(top_normal[["clean_feature", "coefficient", "original_feature"]])

print("\n==============================")
print("Top original feature groups")
print("==============================")
print(group_importance.head(20))


# -----------------------------
# 9. Plot top features
# -----------------------------

plot_attack = top_attack.sort_values("coefficient", ascending=True)
plt.figure(figsize=(10, 7))
plt.barh(plot_attack["clean_feature"], plot_attack["coefficient"])
plt.xlabel("Coefficient")
plt.title("Random Replay: Top Features Pushing Toward Attack")
plt.tight_layout()
plt.savefig("results/figures/v2_random_replay_top_attack_features.png", dpi=300)
plt.close()

plot_normal = top_normal.sort_values("coefficient", ascending=False)
plt.figure(figsize=(10, 7))
plt.barh(plot_normal["clean_feature"], plot_normal["coefficient"])
plt.xlabel("Coefficient")
plt.title("Random Replay: Top Features Pushing Toward Normal")
plt.tight_layout()
plt.savefig("results/figures/v2_random_replay_top_normal_features.png", dpi=300)
plt.close()

plot_group = group_importance.head(20).sort_values("total_abs_coefficient", ascending=True)
plt.figure(figsize=(10, 7))
plt.barh(plot_group["original_feature"], plot_group["total_abs_coefficient"])
plt.xlabel("Total Absolute Coefficient")
plt.title("Random Replay: Top Original Feature Groups")
plt.tight_layout()
plt.savefig("results/figures/v2_random_replay_feature_group_importance.png", dpi=300)
plt.close()

print("\nSaved tables:")
print("results/tables/v2_random_replay_all_feature_coefficients.csv")
print("results/tables/v2_random_replay_top_attack_features.csv")
print("results/tables/v2_random_replay_top_normal_features.csv")
print("results/tables/v2_random_replay_feature_group_importance.csv")

print("\nSaved figures:")
print("results/figures/v2_random_replay_top_attack_features.png")
print("results/figures/v2_random_replay_top_normal_features.png")
print("results/figures/v2_random_replay_feature_group_importance.png")