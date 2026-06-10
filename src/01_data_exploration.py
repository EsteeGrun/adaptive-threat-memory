# src/01_data_exploration.py

import pandas as pd

train_path = "data/raw/UNSW_NB15_training-set.csv"
test_path = "data/raw/UNSW_NB15_testing-set.csv"

train_df = pd.read_csv(train_path)
test_df = pd.read_csv(test_path)

print("Training shape:", train_df.shape)
print("Testing shape:", test_df.shape)

print("\nColumns:")
print(train_df.columns.tolist())

print("\nFirst 5 rows:")
print(train_df.head())

print("\nBinary label counts:")
print(train_df["label"].value_counts())

print("\nAttack category counts:")
print(train_df["attack_cat"].value_counts())