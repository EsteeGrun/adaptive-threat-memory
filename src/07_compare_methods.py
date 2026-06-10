# src/07_compare_methods.py

import pandas as pd
import os

os.makedirs("results/tables", exist_ok=True)

files = {
    "naive_sequential_sgd": "results/tables/naive_sequential_forgetting.csv",
    "random_replay_sgd": "results/tables/random_replay_forgetting.csv",
    "uncertainty_replay_sgd": "results/tables/uncertainty_replay_forgetting.csv",
}

all_forgetting = []

for method, path in files.items():
    df = pd.read_csv(path)
    all_forgetting.append(df)

forgetting_df = pd.concat(all_forgetting, ignore_index=True)

summary = (
    forgetting_df
    .groupby("method")
    .agg(
        average_forgetting=("forgetting", "mean"),
        max_forgetting=("forgetting", "max"),
        min_forgetting=("forgetting", "min"),
        average_final_macro_f1=("final_macro_f1", "mean")
    )
    .reset_index()
    .sort_values("average_forgetting")
)

print("\n==============================")
print("Method Comparison")
print("==============================")
print(summary)

summary.to_csv("results/tables/method_comparison_summary.csv", index=False)

print("\nSaved to results/tables/method_comparison_summary.csv")

print("\n==============================")
print("Task-by-task Forgetting")
print("==============================")

task_table = forgetting_df.pivot_table(
    index="task",
    columns="method",
    values="forgetting"
).reset_index()

print(task_table)

task_table.to_csv("results/tables/task_by_task_forgetting_comparison.csv", index=False)

print("\nSaved to results/tables/task_by_task_forgetting_comparison.csv")