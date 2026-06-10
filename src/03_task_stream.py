# src/03_task_stream.py

import pandas as pd
import os

# -----------------------------
# 1. Load data
# -----------------------------

train_path = "data/raw/UNSW_NB15_training-set.csv"
test_path = "data/raw/UNSW_NB15_testing-set.csv"

train_df = pd.read_csv(train_path)
test_df = pd.read_csv(test_path)

# Combine train and test for task creation.
# Later we will split each task into train/test subsets.
df = pd.concat([train_df, test_df], ignore_index=True)

print("Full dataset shape:", df.shape)

print("\nAttack category counts:")
print(df["attack_cat"].value_counts())

# -----------------------------
# 2. Define sequential tasks
# -----------------------------

task_definitions = {
    "task_1_generic": ["Normal", "Generic"],
    "task_2_exploits": ["Normal", "Exploits"],
    "task_3_fuzzers": ["Normal", "Fuzzers"],
    "task_4_dos": ["Normal", "DoS"],
    "task_5_reconnaissance": ["Normal", "Reconnaissance"],
    "task_6_rare_attacks": ["Normal", "Analysis", "Backdoor", "Shellcode", "Worms"],
}

# -----------------------------
# 3. Create task datasets
# -----------------------------

os.makedirs("data/processed/tasks", exist_ok=True)

for task_name, categories in task_definitions.items():
    task_df = df[df["attack_cat"].isin(categories)].copy()

    # For each task, keep binary label:
    # 0 = Normal
    # 1 = Attack
    task_df["label"] = (task_df["attack_cat"] != "Normal").astype(int)

    output_path = f"data/processed/tasks/{task_name}.csv"
    task_df.to_csv(output_path, index=False)

    print("\n==============================")
    print(task_name)
    print("==============================")
    print("Categories:", categories)
    print("Shape:", task_df.shape)
    print("Label counts:")
    print(task_df["label"].value_counts())
    print("Attack category counts:")
    print(task_df["attack_cat"].value_counts())
    print("Saved to:", output_path)