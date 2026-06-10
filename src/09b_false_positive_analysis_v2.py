# src/09b_false_positive_analysis_v2.py

import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results/tables", exist_ok=True)
os.makedirs("results/figures", exist_ok=True)

result_files = {
    "Naive Sequential": "results/tables/v2_naive_sequential_results.csv",
    "Random Replay": "results/tables/v2_random_replay_results.csv",
    "Uncertainty Replay": "results/tables/v2_uncertainty_replay_results.csv",
    "Hybrid Replay": "results/tables/v2_hybrid_replay_results.csv",
}

all_results = []

for method_name, path in result_files.items():
    df = pd.read_csv(path)
    df["method_label"] = method_name
    all_results.append(df)

results = pd.concat(all_results, ignore_index=True)

final_results = results[results["train_step"] == 6].copy()

summary = (
    final_results
    .groupby("method_label")
    .agg(
        average_false_positive_rate=("false_positive_rate", "mean"),
        max_false_positive_rate=("false_positive_rate", "max"),
        average_attack_recall=("attack_recall", "mean"),
        average_macro_f1=("macro_f1", "mean")
    )
    .reset_index()
    .sort_values("average_false_positive_rate")
)

print("\n==============================")
print("Version 2 Final-Step False Positive Summary")
print("==============================")
print(summary)

summary.to_csv("results/tables/v2_final_false_positive_summary.csv", index=False)

task_fpr = final_results.pivot_table(
    index="evaluated_on",
    columns="method_label",
    values="false_positive_rate"
).reset_index()

print("\n==============================")
print("Version 2 Final-Step Task-by-Task False Positive Rates")
print("==============================")
print(task_fpr)

task_fpr.to_csv("results/tables/v2_final_task_by_task_false_positive_rates.csv", index=False)

plt.figure(figsize=(8, 5))
plt.bar(summary["method_label"], summary["average_false_positive_rate"])
plt.xticks(rotation=25, ha="right")
plt.ylabel("Average False Positive Rate")
plt.title("Version 2: Average Final False Positive Rate by Method")
plt.tight_layout()
plt.savefig("results/figures/v2_average_final_false_positive_rate_by_method.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
plt.bar(summary["method_label"], summary["average_attack_recall"])
plt.xticks(rotation=25, ha="right")
plt.ylabel("Average Attack Recall")
plt.title("Version 2: Average Final Attack Recall by Method")
plt.tight_layout()
plt.savefig("results/figures/v2_average_final_attack_recall_by_method.png", dpi=300)
plt.close()

print("\nSaved figures:")
print("results/figures/v2_average_final_false_positive_rate_by_method.png")
print("results/figures/v2_average_final_attack_recall_by_method.png")