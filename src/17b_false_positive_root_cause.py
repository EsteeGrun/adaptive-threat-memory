# src/17b_false_positive_root_cause.py

import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results/tables", exist_ok=True)
os.makedirs("results/figures", exist_ok=True)
os.makedirs("report", exist_ok=True)

# -----------------------------
# 1. Load local alert explanations
# -----------------------------

path = "results/tables/v2_random_replay_local_alert_feature_contributions.csv"

df = pd.read_csv(path)

print("Loaded local explanation rows:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

# -----------------------------
# 2. Keep attack-pushing features only
# -----------------------------
# These are the features that pushed the model toward Attack.

attack_push = df[df["direction"] == "pushes_toward_attack"].copy()

true_positive_attack_push = attack_push[
    attack_push["case_type"] == "true_positive"
].copy()

false_positive_attack_push = attack_push[
    attack_push["case_type"] == "false_positive"
].copy()

print("\nAttack-pushing rows:", attack_push.shape)
print("True-positive attack-pushing rows:", true_positive_attack_push.shape)
print("False-positive attack-pushing rows:", false_positive_attack_push.shape)

# -----------------------------
# 3. Summarize by clean encoded feature
# -----------------------------

def summarize_features(input_df, label):
    summary = (
        input_df
        .groupby(["clean_feature", "original_feature"])
        .agg(
            count=("clean_feature", "count"),
            mean_contribution=("contribution", "mean"),
            total_contribution=("contribution", "sum"),
            max_contribution=("contribution", "max"),
            mean_abs_contribution=("abs_contribution", "mean"),
        )
        .reset_index()
        .sort_values(["count", "total_contribution"], ascending=[False, False])
    )

    summary["case_group"] = label
    return summary

tp_summary = summarize_features(true_positive_attack_push, "true_positive")
fp_summary = summarize_features(false_positive_attack_push, "false_positive")

tp_summary.to_csv(
    "results/tables/v2_true_positive_attack_pushing_features.csv",
    index=False
)

fp_summary.to_csv(
    "results/tables/v2_false_positive_attack_pushing_features.csv",
    index=False
)

print("\n==============================")
print("Top attack-pushing features in TRUE POSITIVES")
print("==============================")
print(tp_summary.head(20))

print("\n==============================")
print("Top attack-pushing features in FALSE POSITIVES")
print("==============================")
print(fp_summary.head(20))

# -----------------------------
# 4. Compare true positives vs false positives
# -----------------------------

tp_comp = tp_summary.rename(columns={
    "count": "tp_count",
    "mean_contribution": "tp_mean_contribution",
    "total_contribution": "tp_total_contribution",
    "max_contribution": "tp_max_contribution",
    "mean_abs_contribution": "tp_mean_abs_contribution",
})

fp_comp = fp_summary.rename(columns={
    "count": "fp_count",
    "mean_contribution": "fp_mean_contribution",
    "total_contribution": "fp_total_contribution",
    "max_contribution": "fp_max_contribution",
    "mean_abs_contribution": "fp_mean_abs_contribution",
})

comparison = pd.merge(
    tp_comp[
        [
            "clean_feature",
            "original_feature",
            "tp_count",
            "tp_mean_contribution",
            "tp_total_contribution",
        ]
    ],
    fp_comp[
        [
            "clean_feature",
            "original_feature",
            "fp_count",
            "fp_mean_contribution",
            "fp_total_contribution",
        ]
    ],
    on=["clean_feature", "original_feature"],
    how="outer"
).fillna(0)

comparison["count_difference_fp_minus_tp"] = (
    comparison["fp_count"] - comparison["tp_count"]
)

comparison["total_contribution_difference_fp_minus_tp"] = (
    comparison["fp_total_contribution"] - comparison["tp_total_contribution"]
)

comparison["appears_in_false_positives_only"] = (
    (comparison["fp_count"] > 0) & (comparison["tp_count"] == 0)
)

comparison["appears_in_true_positives_only"] = (
    (comparison["tp_count"] > 0) & (comparison["fp_count"] == 0)
)

comparison["appears_in_both"] = (
    (comparison["tp_count"] > 0) & (comparison["fp_count"] > 0)
)

comparison = comparison.sort_values(
    ["fp_count", "fp_total_contribution"],
    ascending=[False, False]
)

comparison.to_csv(
    "results/tables/v2_tp_vs_fp_attack_pushing_feature_comparison.csv",
    index=False
)

print("\n==============================")
print("Features most associated with FALSE POSITIVE attack-push")
print("==============================")
print(
    comparison[
        [
            "clean_feature",
            "original_feature",
            "tp_count",
            "fp_count",
            "tp_total_contribution",
            "fp_total_contribution",
            "appears_in_false_positives_only",
            "appears_in_both",
        ]
    ].head(25)
)

# -----------------------------
# 5. Summarize by original feature group
# -----------------------------

def summarize_groups(input_df, label):
    group_summary = (
        input_df
        .groupby("original_feature")
        .agg(
            count=("original_feature", "count"),
            mean_contribution=("contribution", "mean"),
            total_contribution=("contribution", "sum"),
            max_contribution=("contribution", "max"),
            mean_abs_contribution=("abs_contribution", "mean"),
        )
        .reset_index()
        .sort_values(["count", "total_contribution"], ascending=[False, False])
    )

    group_summary["case_group"] = label
    return group_summary

tp_group_summary = summarize_groups(true_positive_attack_push, "true_positive")
fp_group_summary = summarize_groups(false_positive_attack_push, "false_positive")

tp_group_summary.to_csv(
    "results/tables/v2_true_positive_attack_pushing_feature_groups.csv",
    index=False
)

fp_group_summary.to_csv(
    "results/tables/v2_false_positive_attack_pushing_feature_groups.csv",
    index=False
)

print("\n==============================")
print("Top original feature groups in TRUE POSITIVES")
print("==============================")
print(tp_group_summary.head(20))

print("\n==============================")
print("Top original feature groups in FALSE POSITIVES")
print("==============================")
print(fp_group_summary.head(20))

# -----------------------------
# 6. Plot false-positive root-cause features
# -----------------------------

top_fp_features = fp_summary.head(15).copy()
top_fp_features = top_fp_features.sort_values("total_contribution", ascending=True)

plt.figure(figsize=(10, 7))
plt.barh(top_fp_features["clean_feature"], top_fp_features["total_contribution"])
plt.xlabel("Total Attack-Pushing Contribution")
plt.title("False Positives: Top Attack-Pushing Features")
plt.tight_layout()
plt.savefig(
    "results/figures/v2_false_positive_top_attack_pushing_features.png",
    dpi=300
)
plt.close()

top_fp_groups = fp_group_summary.head(15).copy()
top_fp_groups = top_fp_groups.sort_values("total_contribution", ascending=True)

plt.figure(figsize=(10, 7))
plt.barh(top_fp_groups["original_feature"], top_fp_groups["total_contribution"])
plt.xlabel("Total Attack-Pushing Contribution")
plt.title("False Positives: Top Attack-Pushing Feature Groups")
plt.tight_layout()
plt.savefig(
    "results/figures/v2_false_positive_top_attack_pushing_feature_groups.png",
    dpi=300
)
plt.close()

# -----------------------------
# 7. Create markdown report
# -----------------------------

report_lines = []

report_lines.append("# False Positive Root-Cause Analysis")
report_lines.append("")
report_lines.append("Model: Version 2 Random Replay SGD")
report_lines.append("")
report_lines.append("This analysis uses the local alert explanations to identify which features repeatedly pushed normal traffic toward the Attack class.")
report_lines.append("")
report_lines.append("The analysis compares attack-pushing feature contributions in:")
report_lines.append("")
report_lines.append("- true positives: real attacks correctly classified as attacks")
report_lines.append("- false positives: normal flows incorrectly classified as attacks")
report_lines.append("")
report_lines.append("These are model-specific explanations, not causal claims.")
report_lines.append("")

report_lines.append("## Top Attack-Pushing Features in False Positives")
report_lines.append("")
report_lines.append("| Feature | Original Feature | Count | Total Contribution | Mean Contribution |")
report_lines.append("|---|---|---:|---:|---:|")

for _, r in fp_summary.head(15).iterrows():
    report_lines.append(
        f"| {r['clean_feature']} | {r['original_feature']} | "
        f"{int(r['count'])} | {r['total_contribution']:.4f} | {r['mean_contribution']:.4f} |"
    )

report_lines.append("")
report_lines.append("## Top Original Feature Groups in False Positives")
report_lines.append("")
report_lines.append("| Original Feature | Count | Total Contribution | Mean Contribution |")
report_lines.append("|---|---:|---:|---:|")

for _, r in fp_group_summary.head(15).iterrows():
    report_lines.append(
        f"| {r['original_feature']} | "
        f"{int(r['count'])} | {r['total_contribution']:.4f} | {r['mean_contribution']:.4f} |"
    )

report_lines.append("")
report_lines.append("## Features Shared by True Positives and False Positives")
report_lines.append("")
shared = comparison[comparison["appears_in_both"]].head(15)

if len(shared) > 0:
    report_lines.append("| Feature | Original Feature | TP Count | FP Count | TP Total Contribution | FP Total Contribution |")
    report_lines.append("|---|---|---:|---:|---:|---:|")

    for _, r in shared.iterrows():
        report_lines.append(
            f"| {r['clean_feature']} | {r['original_feature']} | "
            f"{int(r['tp_count'])} | {int(r['fp_count'])} | "
            f"{r['tp_total_contribution']:.4f} | {r['fp_total_contribution']:.4f} |"
        )
else:
    report_lines.append("No shared attack-pushing features were found in the selected local explanations.")

report_lines.append("")
report_lines.append("## Interpretation")
report_lines.append("")
report_lines.append("False positives occur when normal flows contain feature patterns that the trained model associates with attacks.")
report_lines.append("Features that repeatedly appear in false positives are useful candidates for error analysis, threshold tuning, and analyst review.")
report_lines.append("")
report_lines.append("In a SOC setting, this type of analysis can help identify why a model generates false alarms and which feature patterns may require calibration, additional training data, or more careful alert triage.")
report_lines.append("")

report_path = "report/false_positive_root_cause_analysis.md"

with open(report_path, "w") as f:
    f.write("\n".join(report_lines))

print("\nSaved markdown report to:")
print(report_path)

print("\nSaved figures:")
print("results/figures/v2_false_positive_top_attack_pushing_features.png")
print("results/figures/v2_false_positive_top_attack_pushing_feature_groups.png")

print("\nDone.")