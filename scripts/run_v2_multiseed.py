#!/usr/bin/env python3
"""
Adaptive Threat Memory - Official-Split Replay Benchmark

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
import hashlib
import json
import platform
from importlib.metadata import version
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


TASKS: List[Tuple[str, List[str]]] = [
    ("Generic", ["Generic"]),
    ("Exploits", ["Exploits"]),
    ("Fuzzers", ["Fuzzers"]),
    ("DoS", ["DoS"]),
    ("Reconnaissance", ["Reconnaissance"]),
    ("Rare", ["Analysis", "Backdoor", "Shellcode", "Worms"]),
]


def read_unsw(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    df["attack_cat"] = df["attack_cat"].astype(str).str.strip()
    if not df["label"].isin([0, 1]).all():
        raise ValueError(f"Non-binary or missing labels in {path}")
    return df.drop(columns=["id", "ID"], errors="ignore")


def isolate_official_splits(train: pd.DataFrame, test: pd.DataFrame):
    """Prevent exact duplicate feature rows crossing train/validation/test."""
    features = train.columns.drop(["attack_cat", "label"])
    train_keys = pd.util.hash_pandas_object(train[features], index=False)
    test_keys = pd.util.hash_pandas_object(test[features], index=False)
    train_unique = train.loc[~train_keys.duplicated()].reset_index(drop=True)
    test_disjoint = test.loc[~test_keys.isin(train_keys)].reset_index(drop=True)
    return train_unique, test_disjoint


def partition_tasks(df: pd.DataFrame, seed: int):
    normal_mask = df["label"] == 0
    normal_df = df.loc[normal_mask].copy()
    attack_df = df.loc[~normal_mask].copy()

    normal_df = normal_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    normal_chunks = np.array_split(np.arange(len(normal_df)), len(TASKS))

    tasks = []
    for idx, (_, categories) in enumerate(TASKS, start=1):
        task_normals = normal_df.iloc[normal_chunks[idx - 1]]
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

        tasks.append((X.reset_index(drop=True), y.reset_index(drop=True)))
    return tasks


def build_disjoint_normal_tasks(train: pd.DataFrame, test: pd.DataFrame, seed: int):
    tasks = []
    for idx, ((task_name, categories), (X, y), (X_test, y_test)) in enumerate(
        zip(TASKS, partition_tasks(train, seed), partition_tasks(test, seed)), start=1
    ):
        X_train, X_val, y_train, y_val = train_test_split(
            X,
            y,
            test_size=0.20,
            stratify=y,
            random_state=seed + idx,
        )

        tasks.append(
            {
                "task_id": idx,
                "task_name": task_name,
                "attack_categories": ",".join(categories),
                "X_train": X_train.reset_index(drop=True),
                "X_val": X_val.reset_index(drop=True),
                "X_test": X_test.reset_index(drop=True),
                "y_train": y_train.reset_index(drop=True).to_numpy(),
                "y_val": y_val.reset_index(drop=True).to_numpy(),
                "y_test": y_test.reset_index(drop=True).to_numpy(),
            }
        )

    return tasks


def make_preprocessor(tasks: List[Dict]) -> ColumnTransformer:
    """Fit once on task 1 so future tasks cannot set model preprocessing."""
    first_train = tasks[0]["X_train"]

    numeric_cols = first_train.select_dtypes(include="number").columns.tolist()
    categorical_cols = [c for c in first_train.columns if c not in numeric_cols]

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

    preprocessor.fit(first_train)
    return preprocessor


def transform_tasks(tasks: List[Dict], preprocessor: ColumnTransformer) -> List[Dict]:
    """Transform all tasks once per seed."""
    out = []
    for t in tasks:
        new_t = dict(t)
        for split in ("train", "val", "test"):
            new_t[f"X_{split}_t"] = sparse.csr_matrix(preprocessor.transform(t[f"X_{split}"]))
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


def select_threshold(model, seen_tasks: List[Dict], thresholds: List[float]) -> float:
    """Maximize validation task-macro F1 subject to mean validation FPR <= 10%."""
    predictions = [
        (model.predict_proba(task["X_val_t"])[:, 1], task["y_val"])
        for task in seen_tasks
    ]
    feasible = []
    for threshold in thresholds:
        f1, fpr = [], []
        for scores, labels in predictions:
            pred = scores >= threshold
            f1.append(f1_score(labels, pred, average="macro", zero_division=0))
            fpr.append(np.mean(pred[labels == 0]))
        if np.mean(fpr) <= 0.10:
            feasible.append((np.mean(f1), -np.mean(fpr), threshold))
    return max(feasible)[2] if feasible else 1.01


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

        seen_tasks = tasks[:train_step]
        calibrated = select_threshold(model, seen_tasks, thresholds)
        for operating_point, threshold in [
            (method_name, 0.50), (f"{method_name} (validation)", calibrated)
        ]:
            for eval_task in seen_tasks:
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

    group_cols = ["seed", "method", "operating_point"]

    for keys, group in task_metrics.groupby(group_cols):
        seed, method, operating_point = keys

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

    grouped = seed_summary.groupby(["method", "operating_point"])[metrics]

    mean = grouped.mean().add_suffix("_mean")
    std = grouped.std(ddof=1).add_suffix("_sd")

    out = pd.concat([mean, std], axis=1).reset_index()
    return out


def paired_tests_vs_random(seed_summary: pd.DataFrame) -> pd.DataFrame:
    """Run paired t-tests against Random Replay across seeds."""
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

        for col in pivot.columns:
            baseline = "Random Replay (validation)" if col.endswith(" (validation)") else "Random Replay"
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

    data = agg.sort_values("operating_point")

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
    parser.add_argument("--out-dir", type=str, default="results/official_split")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    parser.add_argument("--memory-size", type=int, default=6000)
    parser.add_argument("--add-per-task", type=int, default=1000)
    parser.add_argument("--epochs-per-task", type=int, default=3)
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    train_path = data_dir / "UNSW_NB15_training-set.csv"
    test_path = data_dir / "UNSW_NB15_testing-set.csv"
    raw_train, raw_test = read_unsw(train_path), read_unsw(test_path)
    if not raw_train.columns.equals(raw_test.columns):
        raise ValueError("Official train and test columns differ")
    train, test = isolate_official_splits(raw_train, raw_test)
    thresholds = list(np.round(np.arange(0.05, 1.00, 0.05), 2)) + [0.99, 0.999, 1.0]
    metadata = {
        "protocol": "official_split_first_task_scaling_v1",
        "python_version": platform.python_version(),
        "dependencies": {
            name: version(name)
            for name in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib")
        },
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "task_order": [name for name, _ in TASKS],
        "seeds": args.seeds,
        "memory_size": args.memory_size,
        "add_per_task": args.add_per_task,
        "epochs_per_task": args.epochs_per_task,
        "validation_fraction": 0.20,
        "target_validation_fpr": 0.10,
        "threshold_grid": thresholds,
        "files": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (train_path, test_path)
        },
        "raw_counts": {"train": len(raw_train), "test": len(raw_test)},
        "after_feature_deduplication": {"train": len(train), "test": len(test)},
    }
    (out_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")

    all_task_metrics = []

    method_configs = [
        ("Naive Sequential", "none"),
        ("Random Replay", "random"),
        ("Uncertainty Replay", "uncertainty"),
        ("Hybrid Replay", "hybrid"),
    ]

    for seed in args.seeds:
        print("\n" + "=" * 80)
        print(f"SEED {seed}")
        print("=" * 80)

        raw_tasks = build_disjoint_normal_tasks(train, test, seed=seed)
        preprocessor = make_preprocessor(raw_tasks)
        tasks = transform_tasks(raw_tasks, preprocessor)

        for method_name, replay_strategy in method_configs:
            print(f"Running {method_name} | replay={replay_strategy}")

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
