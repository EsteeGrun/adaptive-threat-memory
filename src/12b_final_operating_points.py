# src/12b_final_operating_points.py

import pandas as pd
import os

os.makedirs("results/tables", exist_ok=True)

# Load Version 2 method summaries
method_summary = pd.read_csv("results/tables/v2_method_comparison_summary.csv")
fpr_summary = pd.read_csv("results/tables/v2_final_false_positive_summary.csv")
threshold_summary = pd.read_csv("results/tables/v2_hybrid_threshold_summary.csv")

# Clean method names
method_name_map = {
    "naive_sequential_sgd": "Naive Sequential",
    "random_replay_sgd": "Random Replay",
    "uncertainty_replay_sgd": "Uncertainty Replay",
    "hybrid_replay_sgd": "Hybrid Replay"
}

method_summary["method_label"] = method_summary["method"].map(method_name_map)

# Merge forgetting/Macro F1 with recall/FPR
merged = pd.merge(
    method_summary,
    fpr_summary,
    on="method_label",
    how="inner"
)

base_table = merged[
    [
        "method_label",
        "average_forgetting",
        "average_final_macro_f1",
        "average_attack_recall",
        "average_false_positive_rate"
    ]
].copy()

base_table = base_table.rename(columns={
    "method_label": "operating_point",
    "average_final_macro_f1": "average_macro_f1"
})

base_table["threshold"] = "default"

# Add selected Hybrid thresholds
selected_thresholds = threshold_summary[
    threshold_summary["threshold"].isin([0.75, 0.85, 0.90])
].copy()

threshold_table = selected_thresholds[
    [
        "threshold",
        "average_macro_f1",
        "average_attack_recall",
        "average_false_positive_rate"
    ]
].copy()

threshold_table["operating_point"] = threshold_table["threshold"].apply(
    lambda x: f"Hybrid Replay threshold {x:.2f}"
)

# Hybrid threshold tuning uses the same forgetting as Hybrid Replay
hybrid_forgetting = base_table.loc[
    base_table["operating_point"] == "Hybrid Replay",
    "average_forgetting"
].values[0]

threshold_table["average_forgetting"] = hybrid_forgetting

threshold_table = threshold_table[
    [
        "operating_point",
        "threshold",
        "average_forgetting",
        "average_macro_f1",
        "average_attack_recall",
        "average_false_positive_rate"
    ]
]

base_table = base_table[
    [
        "operating_point",
        "threshold",
        "average_forgetting",
        "average_macro_f1",
        "average_attack_recall",
        "average_false_positive_rate"
    ]
]

final_table = pd.concat([base_table, threshold_table], ignore_index=True)

final_table = final_table.sort_values(
    by=["average_false_positive_rate", "average_macro_f1"],
    ascending=[True, False]
)

print("\n==============================")
print("Final Operating Point Comparison")
print("==============================")
print(final_table)

final_table.to_csv(
    "results/tables/v2_final_operating_point_comparison.csv",
    index=False
)

print("\nSaved to results/tables/v2_final_operating_point_comparison.csv")