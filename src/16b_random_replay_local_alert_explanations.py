# src/16b_random_replay_local_alert_explanations.py

import os
import pandas as pd
import numpy as np

from scipy import sparse

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import confusion_matrix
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
threshold = 0.50

os.makedirs("results/tables", exist_ok=True)
os.makedirs("report", exist_ok=True)

rng = np.random.default_rng(random_state)


# -----------------------------
# 2. Load and split task data
# -----------------------------

task_data = {}

for task_name, file_path in task_files:
    df = pd.read_csv(file_path)

    X = df.drop(columns=drop_cols)
    y = df[target]

    # Keep original labels/categories for explanation reports
    metadata = df[["attack_cat", "label"]].copy()

    X_train, X_test, y_train, y_test, meta_train, meta_test = train_test_split(
        X,
        y,
        metadata,
        test_size=0.30,
        random_state=random_state,
        stratify=y
    )

    task_data[task_name] = {
        "X_train": X_train.reset_index(drop=True),
        "X_test": X_test.reset_index(drop=True),
        "y_train": y_train.reset_index(drop=True),
        "y_test": y_test.reset_index(drop=True),
        "meta_test": meta_test.reset_index(drop=True),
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
# 6. Helper functions for local explanations
# -----------------------------

feature_names = preprocessor.get_feature_names_out()
coefficients = model.coef_[0]
intercept = model.intercept_[0]


def clean_feature_name(feature_name):
    name = feature_name

    if name.startswith("cat__"):
        name = name.replace("cat__", "", 1)

    if name.startswith("num__"):
        name = name.replace("num__", "", 1)

    return name


def get_original_feature(clean_name):
    for col in categorical_cols:
        if clean_name.startswith(col + "_"):
            return col
    return clean_name


def row_contributions(transformed_row):
    """
    For a linear model, local contribution = transformed feature value * coefficient.
    """
    if sparse.issparse(transformed_row):
        contrib = transformed_row.multiply(coefficients).toarray().ravel()
        values = transformed_row.toarray().ravel()
    else:
        values = np.asarray(transformed_row).ravel()
        contrib = values * coefficients

    return values, contrib


def explain_one_alert(alert_id, task_name, row_index, raw_row, true_label, attack_category, probability, transformed_row, top_n=10):
    values, contrib = row_contributions(transformed_row)

    local_df = pd.DataFrame({
        "alert_id": alert_id,
        "evaluated_on": task_name,
        "feature": feature_names,
        "clean_feature": [clean_feature_name(f) for f in feature_names],
        "value": values,
        "coefficient": coefficients,
        "contribution": contrib,
    })

    local_df["original_feature"] = local_df["clean_feature"].apply(get_original_feature)
    local_df["abs_contribution"] = local_df["contribution"].abs()

    top_attack = (
        local_df[local_df["contribution"] > 0]
        .sort_values("contribution", ascending=False)
        .head(top_n)
        .copy()
    )

    top_normal = (
        local_df[local_df["contribution"] < 0]
        .sort_values("contribution", ascending=True)
        .head(top_n)
        .copy()
    )

    summary = {
        "alert_id": alert_id,
        "evaluated_on": task_name,
        "row_index": row_index,
        "true_label": true_label,
        "attack_category": attack_category,
        "predicted_label": 1,
        "attack_probability": probability,
        "intercept": intercept,
        "proto": raw_row.get("proto", None),
        "service": raw_row.get("service", None),
        "state": raw_row.get("state", None),
        "dur": raw_row.get("dur", None),
        "sbytes": raw_row.get("sbytes", None),
        "dbytes": raw_row.get("dbytes", None),
        "rate": raw_row.get("rate", None),
        "sttl": raw_row.get("sttl", None),
        "dttl": raw_row.get("dttl", None),
    }

    return summary, top_attack, top_normal


# -----------------------------
# 7. Select individual suspicious alerts
# -----------------------------
# For each task:
# - choose the highest-probability true positive, if available
# - choose the highest-probability false positive, if available
#
# This gives both:
# - correctly detected attacks
# - benign traffic that the model mistakenly flagged

alert_summaries = []
all_local_rows = []
markdown_sections = []

alert_counter = 1

print("\n==============================")
print("Selecting suspicious alerts")
print("==============================")

for task_name, _ in task_files:
    X_test = task_data[task_name]["X_test"]
    y_test = task_data[task_name]["y_test"]
    meta_test = task_data[task_name]["meta_test"]

    X_test_transformed = preprocessor.transform(X_test)

    probs = model.predict_proba(X_test_transformed)[:, 1]
    preds = (probs >= threshold).astype(int)

    cm = confusion_matrix(y_test, preds, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()

    print(f"\n{task_name}")
    print(f"TN={tn}, FP={fp}, FN={fn}, TP={tp}")

    eval_df = pd.DataFrame({
        "row_index": np.arange(len(X_test)),
        "true_label": y_test.values,
        "predicted_label": preds,
        "attack_probability": probs,
        "attack_category": meta_test["attack_cat"].values,
    })

    predicted_attack = eval_df[eval_df["predicted_label"] == 1].copy()

    true_positives = predicted_attack[predicted_attack["true_label"] == 1].copy()
    false_positives = predicted_attack[predicted_attack["true_label"] == 0].copy()

    selected_cases = []

    if len(true_positives) > 0:
        selected_cases.append(
            ("true_positive", true_positives.sort_values("attack_probability", ascending=False).head(1))
        )

    if len(false_positives) > 0:
        selected_cases.append(
            ("false_positive", false_positives.sort_values("attack_probability", ascending=False).head(1))
        )

    for case_type, case_df in selected_cases:
        row = case_df.iloc[0]
        row_index = int(row["row_index"])

        raw_row = X_test.iloc[row_index]
        transformed_row = X_test_transformed[row_index]

        alert_id = f"alert_{alert_counter:03d}"

        summary, top_attack, top_normal = explain_one_alert(
            alert_id=alert_id,
            task_name=task_name,
            row_index=row_index,
            raw_row=raw_row,
            true_label=int(row["true_label"]),
            attack_category=row["attack_category"],
            probability=float(row["attack_probability"]),
            transformed_row=transformed_row,
            top_n=10
        )

        summary["case_type"] = case_type
        alert_summaries.append(summary)

        top_attack["case_type"] = case_type
        top_attack["direction"] = "pushes_toward_attack"

        top_normal["case_type"] = case_type
        top_normal["direction"] = "pushes_toward_normal"

        all_local_rows.append(top_attack)
        all_local_rows.append(top_normal)

        markdown_sections.append({
            "summary": summary,
            "top_attack": top_attack,
            "top_normal": top_normal,
        })

        print(
            f"Selected {alert_id}: {case_type}, "
            f"category={summary['attack_category']}, "
            f"prob={summary['attack_probability']:.4f}"
        )

        alert_counter += 1


# -----------------------------
# 8. Save CSV outputs
# -----------------------------

summary_df = pd.DataFrame(alert_summaries)

if len(all_local_rows) > 0:
    local_explanations_df = pd.concat(all_local_rows, ignore_index=True)
else:
    local_explanations_df = pd.DataFrame()

summary_df.to_csv(
    "results/tables/v2_random_replay_local_alert_summary.csv",
    index=False
)

local_explanations_df.to_csv(
    "results/tables/v2_random_replay_local_alert_feature_contributions.csv",
    index=False
)

print("\nSaved local alert summary to:")
print("results/tables/v2_random_replay_local_alert_summary.csv")

print("\nSaved local feature contributions to:")
print("results/tables/v2_random_replay_local_alert_feature_contributions.csv")


# -----------------------------
# 9. Create markdown report
# -----------------------------

report_lines = []

report_lines.append("# Local Alert Explanations")
report_lines.append("")
report_lines.append("Model: Version 2 Random Replay SGD")
report_lines.append("")
report_lines.append("These explanations are coefficient-based local explanations for a linear model.")
report_lines.append("For each alert, contribution = transformed feature value × model coefficient.")
report_lines.append("")
report_lines.append("Positive contributions push the prediction toward Attack.")
report_lines.append("Negative contributions push the prediction toward Normal.")
report_lines.append("")
report_lines.append("These are model-specific explanations, not causal explanations.")
report_lines.append("")

for section in markdown_sections:
    summary = section["summary"]
    top_attack = section["top_attack"]
    top_normal = section["top_normal"]

    report_lines.append("---")
    report_lines.append("")
    report_lines.append(f"## {summary['alert_id']} — {summary['case_type']}")
    report_lines.append("")
    report_lines.append(f"- Evaluated on: `{summary['evaluated_on']}`")
    report_lines.append(f"- True label: `{summary['true_label']}`")
    report_lines.append(f"- Attack category: `{summary['attack_category']}`")
    report_lines.append(f"- Predicted label: `Attack`")
    report_lines.append(f"- Attack probability: `{summary['attack_probability']:.4f}`")
    report_lines.append("")
    report_lines.append("### Raw network-flow fields")
    report_lines.append("")
    report_lines.append(f"- proto: `{summary['proto']}`")
    report_lines.append(f"- service: `{summary['service']}`")
    report_lines.append(f"- state: `{summary['state']}`")
    report_lines.append(f"- dur: `{summary['dur']}`")
    report_lines.append(f"- sbytes: `{summary['sbytes']}`")
    report_lines.append(f"- dbytes: `{summary['dbytes']}`")
    report_lines.append(f"- rate: `{summary['rate']}`")
    report_lines.append(f"- sttl: `{summary['sttl']}`")
    report_lines.append(f"- dttl: `{summary['dttl']}`")
    report_lines.append("")

    report_lines.append("### Top features pushing toward Attack")
    report_lines.append("")
    report_lines.append("| Feature | Original Feature | Value | Coefficient | Contribution |")
    report_lines.append("|---|---|---:|---:|---:|")

    for _, r in top_attack.iterrows():
        report_lines.append(
            f"| {r['clean_feature']} | {r['original_feature']} | "
            f"{r['value']:.4f} | {r['coefficient']:.4f} | {r['contribution']:.4f} |"
        )

    report_lines.append("")
    report_lines.append("### Top features pushing toward Normal")
    report_lines.append("")
    report_lines.append("| Feature | Original Feature | Value | Coefficient | Contribution |")
    report_lines.append("|---|---|---:|---:|---:|")

    for _, r in top_normal.iterrows():
        report_lines.append(
            f"| {r['clean_feature']} | {r['original_feature']} | "
            f"{r['value']:.4f} | {r['coefficient']:.4f} | {r['contribution']:.4f} |"
        )

    report_lines.append("")
    report_lines.append("### Analyst-style interpretation")
    report_lines.append("")

    top_attack_features = top_attack["clean_feature"].head(5).tolist()

    if summary["case_type"] == "true_positive":
        report_lines.append(
            "This alert was correctly classified as an attack. "
            "The strongest model-specific evidence came from features such as "
            + ", ".join([f"`{f}`" for f in top_attack_features])
            + "."
        )
    else:
        report_lines.append(
            "This alert was a false positive: the model classified normal traffic as attack. "
            "The strongest attack-pushing features were "
            + ", ".join([f"`{f}`" for f in top_attack_features])
            + ". This type of case is useful for studying analyst workload and false-alarm behavior."
        )

    report_lines.append("")

report_path = "report/local_alert_explanations.md"

with open(report_path, "w") as f:
    f.write("\n".join(report_lines))

print("\nSaved markdown report to:")
print(report_path)


# -----------------------------
# 10. Print alert summaries
# -----------------------------

print("\n==============================")
print("Selected Local Alerts")
print("==============================")

print(summary_df[
    [
        "alert_id",
        "case_type",
        "evaluated_on",
        "true_label",
        "attack_category",
        "attack_probability",
        "proto",
        "service",
        "state",
        "sbytes",
        "dbytes",
        "sttl",
        "dttl",
    ]
])

print("\nDone.")