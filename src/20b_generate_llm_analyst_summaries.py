# src/20b_generate_llm_analyst_summaries.py

import os
import json
import time
import pandas as pd

from openai import OpenAI


# -----------------------------
# 1. Setup
# -----------------------------

prompt_path = "results/llm_prompts/v2_llm_analyst_summary_prompts.jsonl"

output_csv = "results/tables/v2_llm_generated_analyst_summaries.csv"
output_md = "report/llm_generated_analyst_summaries.md"

os.makedirs("results/tables", exist_ok=True)
os.makedirs("report", exist_ok=True)

model_name = os.environ.get("OPENAI_MODEL", "gpt-5.5")

api_key = os.environ.get("OPENAI_API_KEY")

if not api_key or api_key == "paste-your-api-key-here":
    raise RuntimeError(
        "OPENAI_API_KEY is missing or still set to the placeholder. "
        "Run: export OPENAI_API_KEY='your-real-api-key-here'"
    )

client = OpenAI(api_key=api_key)


# -----------------------------
# 2. Load prompt records
# -----------------------------

records = []

with open(prompt_path, "r") as f:
    for line in f:
        records.append(json.loads(line))

print(f"Loaded {len(records)} prompt records.")
print(f"Using model: {model_name}")


# -----------------------------
# 3. Generate LLM summaries
# -----------------------------

generated_rows = []

for i, record in enumerate(records, start=1):
    alert_id = record["alert_id"]

    print(f"\nGenerating summary {i}/{len(records)}: {alert_id}")

    instructions = record["system"]
    user_prompt = record["user"]

    try:
        response = client.responses.create(
            model=model_name,
            instructions=instructions,
            input=user_prompt,
        )

        generated_text = response.output_text.strip()

    except Exception as e:
        generated_text = f"ERROR: {e}"
        print(generated_text)

    generated_rows.append({
        "alert_id": alert_id,
        "case_type": record["case_type"],
        "evaluated_on": record["evaluated_on"],
        "attack_category": record["attack_category"],
        "attack_probability": record["attack_probability"],
        "top_attack_features": record["top_attack_features"],
        "top_normal_features": record["top_normal_features"],
        "llm_generated_summary": generated_text,
    })

    time.sleep(0.5)


# -----------------------------
# 4. Save CSV output
# -----------------------------

generated_df = pd.DataFrame(generated_rows)

generated_df.to_csv(output_csv, index=False)

print("\nSaved CSV:")
print(output_csv)


# -----------------------------
# 5. Save Markdown report
# -----------------------------

lines = []

lines.append("# LLM-Generated Analyst Summaries")
lines.append("")
lines.append(f"Model: `{model_name}`")
lines.append("")
lines.append("These summaries were generated from structured local alert explanations.")
lines.append("")
lines.append(
    "The prompt instructs the LLM to distinguish model evidence from confirmed malicious behavior."
)
lines.append("")
lines.append(
    "These outputs should be treated as analyst-assistance text, not as independent proof of malicious activity."
)
lines.append("")

for _, row in generated_df.iterrows():
    lines.append("---")
    lines.append("")
    lines.append(f"## {row['alert_id']} — {row['case_type']}")
    lines.append("")
    lines.append(f"- Task: `{row['evaluated_on']}`")
    lines.append(f"- Dataset category: `{row['attack_category']}`")
    lines.append(f"- Model attack score: `{row['attack_probability']:.4f}`")
    lines.append(f"- Top attack-pushing features: `{row['top_attack_features']}`")
    lines.append(f"- Top normal-pushing features: `{row['top_normal_features']}`")
    lines.append("")
    lines.append("### LLM Summary")
    lines.append("")
    lines.append(row["llm_generated_summary"])
    lines.append("")

with open(output_md, "w") as f:
    f.write("\n".join(lines))

print("\nSaved Markdown report:")
print(output_md)


# -----------------------------
# 6. Print preview
# -----------------------------

print("\n==============================")
print("LLM-Generated Analyst Summaries Preview")
print("==============================")

for _, row in generated_df.head(4).iterrows():
    print("\n" + row["alert_id"], "-", row["case_type"])
    print(row["llm_generated_summary"])

print("\nDone.")