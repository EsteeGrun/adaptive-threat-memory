# src/03b_task_stream_disjoint_normal.py

import os
import pandas as pd
import numpy as np

# -----------------------------
# 1. Load data
# -----------------------------

train_path = "data/raw/UNSW_NB15_training-set.csv"
test_path = "data/raw/UNSW_NB15_testing-set.csv"

train_df = pd.read_csv(train_path)
test_df = pd.read_csv(test_path)

df = pd.concat([train_df, test_df], ignore_index=True)

print("Full dataset shape:", df.shape)

print("\nAttack category counts:")
print(df["attack_cat"].value_counts())

# -----------------------------
# 2. Separate normal and attack data
# -----------------------------

normal_df = df[df["attack_cat"] == "Normal"].copy()
attack_df = df[df["attack_cat"] != "Normal"].copy()

print("\nNormal examples:", normal_df.shape)
print("Attack examples:", attack_df.shape)

# Shuffle normal examples before splitting into chunks
normal_df = normal_df.sample(frac=1, random_state=42).reset_index(drop=True)

normal_chunk_indices = np.array_split(normal_df.index.to_numpy(), 6)

normal_chunks = [
    normal_df.loc[idx].copy().reset_index(drop=True)
    for idx in normal_chunk_indices
]

for i, chunk in enumerate(normal_chunks, start=1):
    print(f"Normal chunk {i} shape:", chunk.shape)
# -----------------------------
# 3. Define attack groups
# -----------------------------

task_attack_definitions = {
    "task_1_generic": ["Generic"],
    "task_2_exploits": ["Exploits"],
    "task_3_fuzzers": ["Fuzzers"],
    "task_4_dos": ["DoS"],
    "task_5_reconnaissance": ["Reconnaissance"],
    "task_6_rare_attacks": ["Analysis", "Backdoor", "Shellcode", "Worms"],
}

# -----------------------------
# 4. Create disjoint-normal tasks
# -----------------------------

output_dir = "data/processed/tasks_disjoint_normal"
os.makedirs(output_dir, exist_ok=True)

for i, (task_name, attack_categories) in enumerate(task_attack_definitions.items()):
    normal_part = normal_chunks[i].copy()

    attack_part = attack_df[attack_df["attack_cat"].isin(attack_categories)].copy()

    task_df = pd.concat([normal_part, attack_part], ignore_index=True)

    # Shuffle the task dataset
    task_df = task_df.sample(frac=1, random_state=42).reset_index(drop=True)

    # Binary label:
    # 0 = Normal
    # 1 = Attack
    task_df["label"] = (task_df["attack_cat"] != "Normal").astype(int)

    output_path = f"{output_dir}/{task_name}.csv"
    task_df.to_csv(output_path, index=False)

    print("\n==============================")
    print(task_name)
    print("==============================")
    print("Normal chunk:", i + 1)
    print("Attack categories:", attack_categories)
    print("Shape:", task_df.shape)
    print("Label counts:")
    print(task_df["label"].value_counts())
    print("Attack category counts:")
    print(task_df["attack_cat"].value_counts())
    print("Saved to:", output_path)

print("\nDone. Disjoint-normal task stream saved to:")
print(output_dir)