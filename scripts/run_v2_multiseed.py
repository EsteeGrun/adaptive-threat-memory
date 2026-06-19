#!/usr/bin/env python3
"""
Adaptive Threat Memory - Version 2 Multi-Seed Runner

What this adds:
1. Runs Naive Sequential, Random Replay, Uncertainty Replay, and Hybrid Replay.
2. Repeats the disjoint-normal experiment across multiple random seeds.
3. Reports mean +/- standard deviation for publication.
4. Runs paired t-tests against Random Replay.
5. Saves CSVs and publication-friendly figures.

Expected data:
Put UNSW-NB15 CSV files in data/raw/, for example:
    data/raw/UNSW_NB15_training-set.csv
    data/raw/UNSW_NB15_testing-set.csv

Run from repo root:
    python scripts/run_v2_multiseed.py --seeds 1 2 3 4 5
"""

from __future__ import annotations

import argparse
import warnings
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from scipy import sparse
from scipy.stats import ttest_rel

from sklearn.compose import ColumnTransformer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import matplotlib.pyplot as plt


warnings.filterwarnings("ignore")


TASKS: List[Tuple[str, List[str]]] = [
    ("Generic", ["Generic"]),
    ("Exploits", ["Exploits"]),
    ("Fuzzers", ["Fuzzers"]),
    ("DoS", ["DoS"]),
    ("Reconnaissance", ["Reconnaissance"]),
    ("Rare", ["Analysis", "Backdoor", "Shellcode", "Worms"]),
]


def find_data_files(data_dir: Path) -> List[Path]:
    """Find likely UNSW-NB15 CSV files."""
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory does not exist: {data_dir}")

    csvs = list(data_dir.rglob("*.csv"))
    likely = [
        p for p in csvs
        if "unsw" in p.name.lower()
        or "nb15" in p.name.lower()
        or "training-set" in p.name.lower()
        or "testing-set" in p.name.lower()
    ]

    if likely:
        return sorted(likely)

    if csvs:
        print("WARNING: No obvious UNSW files found. Using all CSV files under data_dir.")
        return sorted(csvs)

    raise FileNotFoundError(f"No CSV files found under {data_dir}")


def load_unsw(data_dir: Path) -> pd.DataFrame:
    """Load UNSW-NB15 files and concatenate them."""
    files = find_data_files(data_dir)
    print("Loading data files:")
    frames = []
    for p in files:
        print(f"  - {p}")
        frames.append(pd.read_csv(p, low_memory=False))

    df = pd.concat(frames, ignore_index=True)

    if "attack_cat" not in df.columns:
        raise ValueError("Expected column 'attack_cat' not found.")

    if "label" not in df.columns:
        raise ValueError("Expected column 'label' not found.")

    df["attack_cat"] = df["attack_cat"].astype(str).str.strip()
    df["label"] = pd.to_numeric(df["label"], errors="coerce").fillna(0).astype(int)

    # Remove obvious ID columns if present.
    for col in ["id", "ID"]:
        if col in df.columns:
            df = df.drop(columns=[col])

    print(f"Loaded shape: {df.shape}")
    print("Label counts:")
    print(df["label"].value_counts(dropna=False).to_string())
    print("Attack category counts:")
    print(df["attack_cat"].value_counts(dropna=False).head(20).to_string())

    return df


def build_disjoint_normal_tasks(
    df: pd.DataFrame,
    seed: int,
    test_size: float = 0.30,
) -> List[Dict]:
    """
    Build six tasks:
    T1: Normal chunk 1 vs Generic
    ...
    T6: Normal chunk 6 vs Rare attacks

    Normal traffic is partitioned into disjoint chunks.
    """
    rng = np.random.default_rng(seed)

    normal_mask = (df["label"] == 0) | (df["attack_cat"].str.lower() == "normal")
    normal_df = df.loc[normal_mask].copy()
    attack_df = df.loc[~normal_mask].copy()

    normal_df = normal_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    normal_chunks = np.array_split(normal_df, len(TASKS))

    tasks = []
    for idx, (task_name, categories) in enumerate(TASKS, start=1):
        task_normals = normal_chunks[idx - 1]
        task_attacks = attack_df[attack_df["attack_cat"].isin(categories)].copy()

        if task_attacks.empty:
            raise ValueError(
                f"No attack rows found for task {idx} {task_name}: {categories}. "
                "Check attack_cat spelling."
            )

        task_df = pd.concat([task_normals, task_attacks], ignore_index=True)
        task_df = task_df.sample(frac=1.0, random_state=seed + idx).reset_index(drop=True)

        y = task_df["label"].astype(int)
        X = task_df.drop(columns=["label", "attack_cat"])

        # Convert object columns to string for stable one-hot encoding.
        for col in X.select_dtypes(include=["object"]).columns:
            X[col] = X[col].astype(str).fillna("missing")

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            stratify=y,
            random_state=seed + idx,
        )

        tasks.append(
            {
                "task_id": idx,
                "task_name": task_name,
                "attack_categories": ",".join(categories),
                "X_train": X_train.reset_index(drop=True),
                "X_test": X_test.reset_index(drop=True),
                "y_train": y_train.reset_index(drop=True).to_numpy(),
                "y_test": y_test.reset_index(drop=True).to_numpy(),
            }
        )

    return tasks


def make_preprocessor(tasks: List[Dict]) -> ColumnTransformer:
    """Fit one preprocessing pipeline shared by all methods."""
    all_train_X = pd.concat([t["X_train"] for t in tasks], ignore_index=True)

    categorical_cols = all_train_X.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
    numeric_cols = [c for c in all_train_X.columns if c not in categorical_cols]

    try:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=True)
    except TypeError:
        ohe = OneHotEncoder(handle_unknown="ignore", sparse=True)

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(with_mean=False), numeric_cols),
            ("cat", ohe, categorical_cols),
        ],
        remainder="drop",
        sparse_threshold=0.3,
    )

    preprocessor.fit(all_train_X)
    return preprocessor


def transform_tasks(tasks: List[Dict], preprocessor: ColumnTransformer) -> List[Dict]:
    """Transform all tasks once per seed."""
    out = []
    for t in tasks:
        new_t = dict(t)
        new_t["X_train_t"] = preprocessor.transform(t["X_train"])
        new_t["X_test_t"] = preprocessor.transform(t["X_test"])
        out.append(new_t)
    return out


def select_class_balanced_indices(
    y: np.ndarray,
    rng: np.random.Generator,
    n_total: int,
    scores: np.ndarray | None = None,
) -> np.ndarray:
    """
    Select approximately class-balanced indices.

    If scores is None: random selection.
    If scores is provided: select highest-score examples within each class.
    For uncertainty replay, scores should be higher for more uncertain examples.
    """
    selected = []
    classes = [0, 1]
    n_per_class = max(1, n_total // 2)

    for cls in classes:
        cls_idx = np.where(y == cls)[0]
        if len(cls_idx) == 0:
            continue

        take = min(n_per_class, len(cls_idx))

        if scores is None:
            chosen = rng.choice(cls_idx, size=take, replace=False)
        else:
            ranked = cls_idx[np.argsort(scores[cls_idx])[::-1]]
            chosen = ranked[:take]

        selected.extend(chosen.tolist())

    # If we still need more examples, fill from remaining examples.
    if len(selected) < min(n_total, len(y)):
        remaining = np.setdiff1d(np.arange(len(y)), np.array(selected), assume_unique=False)
        need = min(n_total - len(selected), len(remaining))
        if need > 0:
            if scores is None:
                extra = rng.choice(remaining, size=need, replace=False)
            else:
                extra = remaining[np.argsort(scores[remaining])[::-1]][:need]
            selected.extend(extra.tolist())

    return np.array(selected, dtype=int)


def update_memory(
    X_current,
    y_current: np.ndarray,
    model: SGDClassifier,
    strategy: str,
    rng: np.random.Generator,
    add_per_task: int,
    max_memory: int,
    X_memory,
    y_memory: np.ndarray | None,
):
    """Update replay memory using random, uncertainty, or hybrid strategy."""
    if strategy == "none":
        return X_memory, y_memory

    if strategy == "random":
        idx = select_class_balanced_indices(y_current, rng, add_per_task, scores=None)

    elif strategy == "uncertainty":
        probs = model.predict_proba(X_current)[:, 1]
        uncertainty = 1.0 - np.abs(probs - 0.5) * 2.0
        idx = select_class_balanced_indices(y_current, rng, add_per_task, scores=uncertainty)

    elif strategy == "hybrid":
        half = add_per_task // 2

        idx_random = select_class_balanced_indices(y_current, rng, half, scores=None)

        probs = model.predict_proba(X_current)[:, 1]
        uncertainty = 1.0 - np.abs(probs - 0.5) * 2.0
        idx_uncertain = select_class_balanced_indices(y_current, rng, add_per_task - half, scores=uncertainty)

        idx = np.unique(np.concatenate([idx_random, idx_uncertain]))

        # If duplicates made the set too small, top up randomly.
        if len(idx) < min(add_per_task, len(y_current)):
            remaining = np.setdiff1d(np.arange(len(y_current)), idx, assume_unique=False)
            need = min(add_per_task - len(idx), len(remaining))
            if need > 0:
                extra = rng.choice(remaining, size=need, replace=False)
                idx = np.concatenate([idx, extra])

    else:
        raise ValueError(f"Unknown replay strategy: {strategy}")

    X_add = X_current[idx]
    y_add = y_current[idx]

    if X_memory is None:
        X_new = X_add
        y_new = y_add.copy()
    else:
        X_new = sparse.vstack([X_memory, X_add])
        y_new = np.concatenate([y_memory, y_add])

    # Enforce memory cap.
    if len(y_new) > max_memory:
        keep = rng.choice(np.arange(len(y_new)), size=max_memory, replace=False)
        X_new = X_new[keep]
        y_new = y_new[keep]

    return X_new, y_new


def evaluate_model(
    model: SGDClassifier,
    X_test,
    y_test: np.ndarray,
    threshold: float,
) -> Dict[str, float]:
    """Evaluate binary detector at a given threshold."""
    probs = model.predict_proba(X_test)[:, 1]
    pred = (probs >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_test, pred, labels=[0, 1]).ravel()

    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0

    return {
        "macro_f1": f1_score(y_test, pred, average="macro", zero_division=0),
        "attack_recall": recall_score(y_test, pred, pos_label=1, zero_division=0),
        "attack_precision": precision_score(y_test, pred, pos_label=1, zero_division=0),
        "accuracy": accuracy_score(y_test, pred),
        "false_positive_rate": fpr,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def run_method_for_seed(
    tasks: List[Dict],
    seed: int,
    method_name: str,
    replay_strategy: str,
    thresholds: List[float],
    memory_size: int,
    add_per_task: int,
    epochs_per_task: int,
) -> pd.DataFrame:
    """Train one method on one seed and return task-by-task metrics."""
    rng = np.random.default_rng(seed)

    model = SGDClassifier(
        loss="log_loss",
        penalty="l2",
        alpha=1e-4,
        max_iter=1,
        tol=None,
        random_state=seed,
        learning_rate="optimal",
    )

    X_memory = None
    y_memory = None
    rows = []

    classes = np.array([0, 1], dtype=int)
    first_fit = True

    for train_step, task in enumerate(tasks, start=1):
        X_current = task["X_train_t"]
        y_current = task["y_train"]

        if X_memory is not None and replay_strategy != "none":
            X_train = sparse.vstack([X_current, X_memory])
            y_train = np.concatenate([y_current, y_memory])
        else:
            X_train = X_current
            y_train = y_current

        # Train for several small epochs over current task + replay memory.
        for _ in range(epochs_per_task):
            order = rng.permutation(len(y_train))
            X_epoch = X_train[order]
            y_epoch = y_train[order]

            if first_fit:
                model.partial_fit(X_epoch, y_epoch, classes=classes)
                first_fit = False
            else:
                model.partial_fit(X_epoch, y_epoch)

        # Update memory after learning the task.
        X_memory, y_memory = update_memory(
            X_current=X_current,
            y_current=y_current,
            model=model,
            strategy=replay_strategy,
            rng=rng,
            add_per_task=add_per_task,
            max_memory=memory_size,
            X_memory=X_memory,
            y_memory=y_memory,
        )

        # Evaluate on all tasks after this training step.
        for threshold in thresholds:
            operating_point = method_name
            if method_name == "Hybrid Replay" and threshold != 0.50:
                operating_point = f"Hybrid Replay threshold {threshold:.2f}"

            for eval_task in tasks:
                metrics = evaluate_model(
                    model=model,
                    X_test=eval_task["X_test_t"],
                    y_test=eval_task["y_test"],
                    threshold=threshold,
                )

                rows.append(
                    {
                        "seed": seed,
                        "method": method_name,
                        "operating_point": operating_point,
                        "threshold": threshold,
                        "train_step": train_step,
                        "eval_task_id": eval_task["task_id"],
                        "eval_task_name": eval_task["task_name"],
                        **metrics,
                    }
                )

    return pd.DataFrame(rows)


def summarize_seed_results(task_metrics: pd.DataFrame, n_tasks: int) -> pd.DataFrame:
    """Convert task-by-task metrics into one row per seed/method/operating point."""
    rows = []

    group_cols = ["seed", "method", "operating_point", "threshold"]

    for keys, group in task_metrics.groupby(group_cols):
        seed, method, operating_point, threshold = keys

        final = group[group["train_step"] == n_tasks].copy()

        final_macro_f1 = final["macro_f1"].mean()
        final_attack_recall = final["attack_recall"].mean()
        final_attack_precision = final["attack_precision"].mean()
        final_accuracy = final["accuracy"].mean()
        final_fpr = final["false_positive_rate"].mean()

        forgetting_values = []
        forgetting_excluding_final_values = []

        for task_id in range(1, n_tasks + 1):
            task_curve = group[
                (group["eval_task_id"] == task_id)
                & (group["train_step"] >= task_id)
            ].sort_values("train_step")

            if task_curve.empty:
                continue

            best = task_curve["macro_f1"].max()
            final_value = task_curve[task_curve["train_step"] == n_tasks]["macro_f1"].iloc[0]
            forgetting = best - final_value
            forgetting_values.append(forgetting)

            if task_id < n_tasks:
                forgetting_excluding_final_values.append(forgetting)

        rows.append(
            {
                "seed": seed,
                "method": method,
                "operating_point": operating_point,
                "threshold": threshold,
                "avg_forgetting": float(np.mean(forgetting_values)),
                "avg_forgetting_excluding_final": float(np.mean(forgetting_excluding_final_values)),
                "final_macro_f1": final_macro_f1,
                "final_attack_recall": final_attack_recall,
                "final_attack_precision": final_attack_precision,
                "final_accuracy": final_accuracy,
                "final_false_positive_rate": final_fpr,
            }
        )

    return pd.DataFrame(rows)


def aggregate_results(seed_summary: pd.DataFrame) -> pd.DataFrame:
    """Create mean +/- std table."""
    metrics = [
        "avg_forgetting",
        "avg_forgetting_excluding_final",
        "final_macro_f1",
        "final_attack_recall",
        "final_attack_precision",
        "final_accuracy",
        "final_false_positive_rate",
    ]

    grouped = seed_summary.groupby(["method", "operating_point", "threshold"])[metrics]

    mean = grouped.mean().add_suffix("_mean")
    std = grouped.std(ddof=1).add_suffix("_sd")

    out = pd.concat([mean, std], axis=1).reset_index()
    return out


def paired_tests_vs_random(seed_summary: pd.DataFrame) -> pd.DataFrame:
    """Run paired t-tests against Random Replay across seeds."""
    baseline = "Random Replay"
    metrics = [
        "avg_forgetting",
        "avg_forgetting_excluding_final",
        "final_macro_f1",
        "final_attack_recall",
        "final_false_positive_rate",
    ]

    rows = []

    for metric in metrics:
        pivot = seed_summary.pivot_table(
            index="seed",
            columns="operating_point",
            values=metric,
            aggfunc="mean",
        )

        if baseline not in pivot.columns:
            continue

        for col in pivot.columns:
            if col == baseline:
                continue

            paired = pivot[[baseline, col]].dropna()
            if len(paired) < 2:
                continue

            stat, p = ttest_rel(paired[col], paired[baseline])

            rows.append(
                {
                    "metric": metric,
                    "comparison": f"{col} vs {baseline}",
                    "n_seeds": len(paired),
                    "mean_baseline_random": paired[baseline].mean(),
                    "mean_comparison": paired[col].mean(),
                    "mean_difference_comparison_minus_random": (paired[col] - paired[baseline]).mean(),
                    "t_statistic": stat,
                    "p_value": p,
                }
            )

    return pd.DataFrame(rows)


def save_plots(agg: pd.DataFrame, out_dir: Path) -> None:
    """Save simple publication-friendly bar plots with SD error bars."""
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    plot_specs = [
        ("avg_forgetting_mean", "avg_forgetting_sd", "Average Forgetting", "v2_multiseed_average_forgetting.png"),
        ("final_macro_f1_mean", "final_macro_f1_sd", "Final Macro-F1", "v2_multiseed_final_macro_f1.png"),
        ("final_attack_recall_mean", "final_attack_recall_sd", "Attack Recall", "v2_multiseed_attack_recall.png"),
        ("final_false_positive_rate_mean", "final_false_positive_rate_sd", "False Positive Rate", "v2_multiseed_false_positive_rate.png"),
    ]

    # Keep the most paper-relevant operating points.
    keep = [
        "Naive Sequential",
        "Uncertainty Replay",
        "Random Replay",
        "Hybrid Replay threshold 0.85",
        "Hybrid Replay threshold 0.75",
    ]

    data = agg[agg["operating_point"].isin(keep)].copy()
    data["operating_point"] = pd.Categorical(data["operating_point"], categories=keep, ordered=True)
    data = data.sort_values("operating_point")

    for mean_col, sd_col, ylabel, filename in plot_specs:
        plt.figure(figsize=(10, 6))
        plt.bar(
            data["operating_point"].astype(str),
            data[mean_col],
            yerr=data[sd_col],
            capsize=4,
        )
        plt.ylabel(ylabel)
        plt.xticks(rotation=25, ha="right")
        plt.title(f"{ylabel} by Method (Mean ± SD across seeds)")
        plt.tight_layout()
        plt.savefig(fig_dir / filename, dpi=300)
        plt.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=str, default="data/raw")
    parser.add_argument("--out-dir", type=str, default="results/v2_multiseed")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    parser.add_argument("--memory-size", type=int, default=6000)
    parser.add_argument("--add-per-task", type=int, default=1000)
    parser.add_argument("--epochs-per-task", type=int, default=3)
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = load_unsw(data_dir)

    all_task_metrics = []

    method_configs = [
        ("Naive Sequential", "none", [0.50]),
        ("Random Replay", "random", [0.50]),
        ("Uncertainty Replay", "uncertainty", [0.50]),
        ("Hybrid Replay", "hybrid", [0.50, 0.75, 0.85]),
    ]

    for seed in args.seeds:
        print("\n" + "=" * 80)
        print(f"SEED {seed}")
        print("=" * 80)

        raw_tasks = build_disjoint_normal_tasks(df, seed=seed)
        preprocessor = make_preprocessor(raw_tasks)
        tasks = transform_tasks(raw_tasks, preprocessor)

        for method_name, replay_strategy, thresholds in method_configs:
            print(f"Running {method_name} | replay={replay_strategy} | thresholds={thresholds}")

            method_metrics = run_method_for_seed(
                tasks=tasks,
                seed=seed,
                method_name=method_name,
                replay_strategy=replay_strategy,
                thresholds=thresholds,
                memory_size=args.memory_size,
                add_per_task=args.add_per_task,
                epochs_per_task=args.epochs_per_task,
            )

            all_task_metrics.append(method_metrics)

            # Save incrementally in case a long run is interrupted.
            partial = pd.concat(all_task_metrics, ignore_index=True)
            partial.to_csv(out_dir / "v2_multiseed_task_metrics_partial.csv", index=False)

    task_metrics = pd.concat(all_task_metrics, ignore_index=True)
    task_metrics.to_csv(out_dir / "v2_multiseed_task_metrics.csv", index=False)

    seed_summary = summarize_seed_results(task_metrics, n_tasks=len(TASKS))
    seed_summary.to_csv(out_dir / "v2_multiseed_seed_summary.csv", index=False)

    agg = aggregate_results(seed_summary)
    agg.to_csv(out_dir / "v2_multiseed_mean_std_summary.csv", index=False)

    tests = paired_tests_vs_random(seed_summary)
    tests.to_csv(out_dir / "v2_multiseed_paired_tests_vs_random.csv", index=False)

    save_plots(agg, out_dir)

    print("\nDONE. Saved files to:")
    print(out_dir)
    print("\nMean +/- SD summary:")
    pd.set_option("display.max_columns", 100)
    print(agg.to_string(index=False))

    print("\nPaired tests vs Random Replay:")
    print(tests.to_string(index=False))


if __name__ == "__main__":
    main()
