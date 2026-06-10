# src/08b_plot_results_v2.py

import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results/figures", exist_ok=True)

summary = pd.read_csv("results/tables/v2_method_comparison_summary.csv")
task_table = pd.read_csv("results/tables/v2_task_by_task_forgetting_comparison.csv")

label_map = {
    "naive_sequential_sgd": "Naive Sequential",
    "random_replay_sgd": "Random Replay",
    "uncertainty_replay_sgd": "Uncertainty Replay",
    "hybrid_replay_sgd": "Hybrid Replay",
}
summary["method_label"] = summary["method"].map(label_map)

# Plot 1: Average Forgetting

plt.figure(figsize=(8, 5))
plt.bar(summary["method_label"], summary["average_forgetting"])
plt.xticks(rotation=25, ha="right")
plt.ylabel("Average Forgetting")
plt.title("Version 2: Average Forgetting by Method")
plt.tight_layout()
plt.savefig("results/figures/v2_average_forgetting_by_method.png", dpi=300)
plt.close()

# Plot 2: Average Final Macro F1

plt.figure(figsize=(8, 5))
plt.bar(summary["method_label"], summary["average_final_macro_f1"])
plt.xticks(rotation=25, ha="right")
plt.ylabel("Average Final Macro F1")
plt.title("Version 2: Average Final Macro F1 by Method")
plt.tight_layout()
plt.savefig("results/figures/v2_average_final_macro_f1_by_method.png", dpi=300)
plt.close()

# Plot 3: Task-by-task forgetting

renamed = task_table.rename(columns=label_map)
plot_df = renamed.set_index("task")

plt.figure(figsize=(10, 6))
for method in plot_df.columns:
    plt.plot(plot_df.index, plot_df[method], marker="o", label=method)

plt.xticks(rotation=30, ha="right")
plt.ylabel("Forgetting")
plt.title("Version 2: Task-by-Task Forgetting")
plt.legend()
plt.tight_layout()
plt.savefig("results/figures/v2_task_by_task_forgetting.png", dpi=300)
plt.close()

print("Saved figures:")
print("results/figures/v2_average_forgetting_by_method.png")
print("results/figures/v2_average_final_macro_f1_by_method.png")
print("results/figures/v2_task_by_task_forgetting.png")