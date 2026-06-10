# src/19b_prepare_llm_analyst_summary_prompts.py

import os
import json
import pandas as pd

os.makedirs("results/llm_prompts", exist_ok=True)
os.makedirs("report", exist_ok=True)

input_path = "results/tables/v2_rule_based_analyst_summaries.csv"

df = pd.read_csv(input_path)

print("Loaded rule-based analyst summaries:", df.shape)

system_message = (
    "You are a careful SOC analyst. Write concise, factual alert summaries. "
    "Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. "
    "Use plain language suitable for a security operations analyst."
)

prompt_rows = []

for _, row in df.iterrows():
    alert_id = row["alert_id"]

    user_prompt = f"""
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: {row["alert_id"]}
- Case type for evaluation: {row["case_type"]}
- Evaluated task: {row["evaluated_on"]}
- True category in dataset: {row["attack_category"]}
- Model attack score: {row["attack_probability"]:.4f}
- Protocol: {row["proto"]}
- Service: {row["service"]}
- State: {row["state"]}

Model explanation:
- Top attack-pushing features: {row["top_attack_features"]}
- Top normal-pushing features: {row["top_normal_features"]}

Rule-based baseline summary:
{row["analyst_summary"]}

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
""".strip()

    prompt_record = {
        "alert_id": alert_id,
        "system": system_message,
        "user": user_prompt,
        "case_type": row["case_type"],
        "evaluated_on": row["evaluated_on"],
        "attack_category": row["attack_category"],
        "attack_probability": row["attack_probability"],
        "top_attack_features": row["top_attack_features"],
        "top_normal_features": row["top_normal_features"],
    }

    prompt_rows.append(prompt_record)

jsonl_path = "results/llm_prompts/v2_llm_analyst_summary_prompts.jsonl"

with open(jsonl_path, "w") as f:
    for record in prompt_rows:
        f.write(json.dumps(record) + "\n")

markdown_lines = []
markdown_lines.append("# LLM Analyst Summary Prompts")
markdown_lines.append("")
markdown_lines.append("These prompts are designed to generate SOC-style analyst summaries from local alert explanations.")
markdown_lines.append("")
markdown_lines.append("The prompts instruct the LLM to separate model evidence from confirmed malicious behavior.")
markdown_lines.append("")

for record in prompt_rows:
    markdown_lines.append("---")
    markdown_lines.append("")
    markdown_lines.append(f"## {record['alert_id']}")
    markdown_lines.append("")
    markdown_lines.append("### System Message")
    markdown_lines.append("")
    markdown_lines.append(record["system"])
    markdown_lines.append("")
    markdown_lines.append("### User Prompt")
    markdown_lines.append("")
    markdown_lines.append("```text")
    markdown_lines.append(record["user"])
    markdown_lines.append("```")
    markdown_lines.append("")

md_path = "report/llm_analyst_summary_prompts.md"

with open(md_path, "w") as f:
    f.write("\n".join(markdown_lines))

print("\nSaved:")
print(jsonl_path)
print(md_path)

print("\nPreview first prompt:")
print(prompt_rows[0]["user"])