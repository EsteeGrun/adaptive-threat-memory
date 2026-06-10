# src/08_plot_results.py

import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results/figures", exist_ok=True)

summary = pd.read_csv("results/tables/method_comparison_summary.csv")
task_table = pd.read_csv("results/tables/task_by_task_forgetting_comparison.csv")

# -----------------------------
# Plot 1: Average Forgetting
# -----------------------------

plt.figure(figsize=(8, 5))
plt.bar(summary["method"], summary["average_forgetting"])
plt.xticks(rotation=30, ha="right")
plt.ylabel("Average Forgetting")
plt.title("Average Forgetting by Continual Learning Method")
plt.tight_layout()
plt.savefig("results/figures/average_forgetting_by_method.png", dpi=300)
plt.close()

# -----------------------------
# Plot 2: Average Final Macro F1
# -----------------------------

plt.figure(figsize=(8, 5))
plt.bar(summary["method"], summary["average_final_macro_f1"])
plt.xticks(rotation=30, ha="right")
plt.ylabel("Average Final Macro F1")
plt.title("Average Final Macro F1 by Method")
plt.tight_layout()
plt.savefig("results/figures/average_final_macro_f1_by_method.png", dpi=300)
plt.close()

# -----------------------------
# Plot 3: Task-by-task forgetting
# -----------------------------

plot_df = task_table.set_index("task")

plt.figure(figsize=(10, 6))
for method in plot_df.columns:
    plt.plot(plot_df.index, plot_df[method], marker="o", label=method)

plt.xticks(rotation=30, ha="right")
plt.ylabel("Forgetting")
plt.title("Task-by-Task Forgetting Comparison")
plt.legend()
plt.tight_layout()
plt.savefig("results/figures/task_by_task_forgetting.png", dpi=300)
plt.close()

print("Saved figures:")
print("results/figures/average_forgetting_by_method.png")
print("results/figures/average_final_macro_f1_by_method.png")
print("results/figures/task_by_task_forgetting.png")