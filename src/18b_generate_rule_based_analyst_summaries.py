# src/18b_generate_rule_based_analyst_summaries.py

import os
import pandas as pd

os.makedirs("results/tables", exist_ok=True)
os.makedirs("report", exist_ok=True)

# -----------------------------
# 1. Load local alert files
# -----------------------------

summary_path = "results/tables/v2_random_replay_local_alert_summary.csv"
contrib_path = "results/tables/v2_random_replay_local_alert_feature_contributions.csv"

summary_df = pd.read_csv(summary_path)
contrib_df = pd.read_csv(contrib_path)

print("Loaded alert summary:", summary_df.shape)
print("Loaded feature contributions:", contrib_df.shape)


# -----------------------------
# 2. Helper functions
# -----------------------------

def confidence_label(probability):
    if probability >= 0.95:
        return "high"
    elif probability >= 0.80:
        return "moderate"
    else:
        return "low"


def alert_type_label(row):
    if row["case_type"] == "true_positive":
        return "confirmed attack-like alert"
    elif row["case_type"] == "false_positive":
        return "false-positive alert candidate"
    else:
        return "suspicious alert"


def format_feature_list(features):
    if len(features) == 0:
        return "no dominant features identified"

    if len(features) == 1:
        return f"`{features[0]}`"

    return ", ".join([f"`{f}`" for f in features[:-1]]) + f", and `{features[-1]}`"


def feature_family_interpretation(features):
    text_parts = []

    timing_features = {"sjit", "djit", "sinpkt", "dinpkt", "rate", "dur"}
    ttl_features = {"sttl", "dttl", "ct_state_ttl"}
    state_features = {"state_FIN", "state_INT", "state_CON", "state_REQ"}
    volume_features = {"sbytes", "dbytes", "spkts", "dpkts", "smean", "dmean"}
    loss_features = {"sloss", "dloss"}
    connection_count_features = {
        "ct_dst_sport_ltm",
        "ct_src_dport_ltm",
        "ct_dst_ltm",
        "ct_src_ltm",
        "ct_dst_src_ltm",
        "ct_srv_dst",
        "ct_srv_src",
    }
    service_features = {
        "service_dns",
        "service_smtp",
        "service_http",
        "service_ftp",
        "service_ftp-data",
        "service_-",
    }

    feature_set = set(features)

    if feature_set & timing_features:
        text_parts.append("timing or jitter behavior")
    if feature_set & ttl_features:
        text_parts.append("TTL/state-count behavior")
    if feature_set & state_features:
        text_parts.append("connection-state behavior")
    if feature_set & volume_features:
        text_parts.append("packet or byte-volume behavior")
    if feature_set & loss_features:
        text_parts.append("packet-loss behavior")
    if feature_set & connection_count_features:
        text_parts.append("short-term connection-count behavior")
    if feature_set & service_features:
        text_parts.append("service/protocol behavior")

    if len(text_parts) == 0:
        return "mixed network-flow behavior"

    if len(text_parts) == 1:
        return text_parts[0]

    return ", ".join(text_parts[:-1]) + ", and " + text_parts[-1]


def recommended_action(row, top_attack_features, top_normal_features):
    if row["case_type"] == "true_positive":
        return (
            "Review as a likely malicious or attack-like flow. Prioritize inspection of the "
            "top attack-pushing fields and compare them against surrounding flows from the same "
            "source, destination, service, and time window."
        )

    if row["case_type"] == "false_positive":
        return (
            "Review as a likely false alarm candidate. The model strongly associated this normal "
            "flow with attack-like behavior, so this case is useful for threshold tuning, calibration, "
            "and false-positive reduction."
        )

    return (
        "Review the alert context and compare the contributing features against recent benign "
        "and malicious traffic patterns."
    )


def generate_analyst_summary(row, top_attack, top_normal):
    alert_id = row["alert_id"]
    task = row["evaluated_on"]
    category = row["attack_category"]
    probability = row["attack_probability"]
    confidence = confidence_label(probability)
    alert_type = alert_type_label(row)

    top_attack_features = top_attack["clean_feature"].head(5).tolist()
    top_normal_features = top_normal["clean_feature"].head(5).tolist()

    attack_feature_text = format_feature_list(top_attack_features)
    normal_feature_text = format_feature_list(top_normal_features)

    family_text = feature_family_interpretation(top_attack_features)
    action = recommended_action(row, top_attack_features, top_normal_features)

    summary = (
        f"{alert_id} is a {confidence}-confidence {alert_type} from `{task}`. "
        f"The model predicted Attack with score {probability:.4f}. "
        f"The underlying category is `{category}`. "
        f"The strongest attack-pushing features were {attack_feature_text}, suggesting that "
        f"the model focused on {family_text}. "
        f"The strongest normal-pushing features were {normal_feature_text}. "
        f"{action}"
    )

    short_summary = (
        f"{alert_id}: {confidence}-confidence Attack prediction. "
        f"Top attack drivers: {', '.join(top_attack_features)}."
    )

    return summary, short_summary


# -----------------------------
# 3. Generate summaries
# -----------------------------

analyst_rows = []

for _, row in summary_df.iterrows():
    alert_id = row["alert_id"]

    alert_contrib = contrib_df[contrib_df["alert_id"] == alert_id].copy()

    top_attack = (
        alert_contrib[alert_contrib["direction"] == "pushes_toward_attack"]
        .sort_values("contribution", ascending=False)
        .head(10)
    )

    top_normal = (
        alert_contrib[alert_contrib["direction"] == "pushes_toward_normal"]
        .sort_values("contribution", ascending=True)
        .head(10)
    )

    full_summary, short_summary = generate_analyst_summary(
        row=row,
        top_attack=top_attack,
        top_normal=top_normal
    )

    analyst_rows.append({
        "alert_id": alert_id,
        "case_type": row["case_type"],
        "evaluated_on": row["evaluated_on"],
        "true_label": row["true_label"],
        "attack_category": row["attack_category"],
        "attack_probability": row["attack_probability"],
        "proto": row["proto"],
        "service": row["service"],
        "state": row["state"],
        "top_attack_features": ", ".join(top_attack["clean_feature"].head(5).tolist()),
        "top_normal_features": ", ".join(top_normal["clean_feature"].head(5).tolist()),
        "short_summary": short_summary,
        "analyst_summary": full_summary,
    })


analyst_df = pd.DataFrame(analyst_rows)

output_csv = "results/tables/v2_rule_based_analyst_summaries.csv"
analyst_df.to_csv(output_csv, index=False)

print("\nSaved analyst summaries to:")
print(output_csv)


# -----------------------------
# 4. Create markdown report
# -----------------------------

report_lines = []

report_lines.append("# Rule-Based Analyst Summaries")
report_lines.append("")
report_lines.append("Model: Version 2 Random Replay SGD")
report_lines.append("")
report_lines.append(
    "This report converts local alert explanations into SOC-style analyst summaries."
)
report_lines.append("")
report_lines.append(
    "These summaries are rule-based, not LLM-generated. They provide a reproducible baseline before adding an LLM layer."
)
report_lines.append("")
report_lines.append(
    "Each summary uses the alert score, task, true category, top attack-pushing features, top normal-pushing features, and a suggested review action."
)
report_lines.append("")

for _, row in analyst_df.iterrows():
    report_lines.append("---")
    report_lines.append("")
    report_lines.append(f"## {row['alert_id']} — {row['case_type']}")
    report_lines.append("")
    report_lines.append(f"- Task: `{row['evaluated_on']}`")
    report_lines.append(f"- True category: `{row['attack_category']}`")
    report_lines.append(f"- Attack score: `{row['attack_probability']:.4f}`")
    report_lines.append(f"- Proto/service/state: `{row['proto']}` / `{row['service']}` / `{row['state']}`")
    report_lines.append("")
    report_lines.append("### Short Summary")
    report_lines.append("")
    report_lines.append(row["short_summary"])
    report_lines.append("")
    report_lines.append("### Analyst Summary")
    report_lines.append("")
    report_lines.append(row["analyst_summary"])
    report_lines.append("")

report_path = "report/rule_based_analyst_summaries.md"

with open(report_path, "w") as f:
    f.write("\n".join(report_lines))

print("\nSaved markdown report to:")
print(report_path)


# -----------------------------
# 5. Print selected summaries
# -----------------------------

print("\n==============================")
print("Rule-Based Analyst Summaries")
print("==============================")

for _, row in analyst_df.iterrows():
    print("\n" + row["alert_id"], "-", row["case_type"])
    print(row["short_summary"])
    print(row["analyst_summary"])

print("\nDone.")