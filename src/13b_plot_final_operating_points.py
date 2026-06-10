# src/13b_plot_final_operating_points.py

import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results/figures", exist_ok=True)

df = pd.read_csv("results/tables/v2_final_operating_point_comparison.csv")

plt.figure(figsize=(9, 6))

plt.scatter(
    df["average_false_positive_rate"],
    df["average_attack_recall"],
    s=80
)

for _, row in df.iterrows():
    label = row["operating_point"]
    plt.annotate(
        label,
        (row["average_false_positive_rate"], row["average_attack_recall"]),
        textcoords="offset points",
        xytext=(6, 4),
        ha="left",
        fontsize=8
    )

plt.xlabel("Average False Positive Rate")
plt.ylabel("Average Attack Recall")
plt.title("Version 2: Operating Point Tradeoff")
plt.tight_layout()
plt.savefig("results/figures/v2_final_operating_point_tradeoff.png", dpi=300)
plt.close()

print("Saved figure:")
print("results/figures/v2_final_operating_point_tradeoff.png")
# src/13b_plot_final_operating_points.py

import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results/figures", exist_ok=True)

df = pd.read_csv("results/tables/v2_final_operating_point_comparison.csv")

plt.figure(figsize=(9, 6))

plt.scatter(
    df["average_false_positive_rate"],
    df["average_attack_recall"],
    s=80
)

for _, row in df.iterrows():
    label = row["operating_point"]
    plt.annotate(
        label,
        (row["average_false_positive_rate"], row["average_attack_recall"]),
        textcoords="offset points",
        xytext=(6, 4),
        ha="left",
        fontsize=8
    )

plt.xlabel("Average False Positive Rate")
plt.ylabel("Average Attack Recall")
plt.title("Version 2: Operating Point Tradeoff")
plt.tight_layout()
plt.savefig("results/figures/v2_final_operating_point_tradeoff.png", dpi=300)
plt.close()

print("Saved figure:")
print("results/figures/v2_final_operating_point_tradeoff.png")