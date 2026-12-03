"""Compare a fresh run with the saved reference and regenerate Table 1."""

import argparse
import json
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal


REFERENCE = Path(__file__).resolve().parents[1] / "results" / "official_split"
METRICS = [
    "avg_forgetting_excluding_final",
    "final_macro_f1",
    "final_attack_recall",
    "final_false_positive_rate",
]
METHODS = {
    "Naive Sequential": "Sequential",
    "Random Replay": "Random",
    "Uncertainty Replay": "Uncertainty",
    "Hybrid Replay": "Hybrid",
}


def table_from_counts(rows, n_tasks):
    rows = rows.loc[rows["operating_point"].str.endswith(" (validation)")].copy()
    tp, tn, fp, fn = (rows[key] for key in ("tp", "tn", "fp", "fn"))
    rows["f1"] = tp / (2 * tp + fp + fn) + tn / (2 * tn + fp + fn)
    rows["recall"] = tp / (tp + fn)
    rows["fpr"] = fp / (fp + tn)
    if rows[["f1", "recall", "fpr"]].isna().any().any():
        raise ValueError("The reported table requires defined metrics for every task.")

    keys = ["method", "seed"]
    final = rows.loc[rows["train_step"] == n_tasks].set_index(keys + ["eval_task_id"])
    peak = rows.groupby(keys + ["eval_task_id"])["f1"].max()
    retention_gap = (peak - final["f1"]).rename("gap").reset_index()

    per_seed = final.groupby(keys)[["f1", "recall", "fpr"]].mean()
    per_seed[METRICS[0]] = (
        retention_gap.loc[retention_gap["eval_task_id"] < n_tasks]
        .groupby(keys)["gap"].mean()
    )
    per_seed = per_seed.rename(columns=dict(zip(["f1", "recall", "fpr"], METRICS[1:])))
    grouped = per_seed[METRICS].groupby(level="method")
    return grouped.mean(), grouped.std(ddof=1)


def verify(run, reference=REFERENCE):
    if run.resolve() == reference.resolve():
        raise ValueError("Use a fresh output directory, not the reference directory.")
    frozen = json.loads((reference / "run_metadata.json").read_text())
    actual = json.loads((run / "run_metadata.json").read_text())
    for key, value in frozen.items():
        if key != "python_version" and actual.get(key) != value:
            raise ValueError(f"Run metadata differs for {key}.")

    tables = {}
    for tag in ("task_metrics", "seed_summary", "mean_std_summary"):
        filename = f"v2_multiseed_{tag}.csv"
        expected = pd.read_csv(reference / filename)
        tables[tag] = pd.read_csv(run / filename)
        assert_frame_equal(tables[tag], expected, rtol=0, atol=1e-12, obj=filename)

    mean, sd = table_from_counts(tables["task_metrics"], len(frozen["task_order"]))
    summary = tables["mean_std_summary"]
    calibrated = summary.loc[summary["operating_point"].str.endswith(" (validation)")]
    calibrated = calibrated.set_index("method")
    assert_frame_equal(mean, calibrated[[m + "_mean" for m in METRICS]].set_axis(METRICS, axis=1),
                       rtol=0, atol=1e-12)
    assert_frame_equal(sd, calibrated[[m + "_sd" for m in METRICS]].set_axis(METRICS, axis=1),
                       rtol=0, atol=1e-12)
    return mean, sd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Output directory of a fresh five-seed run")
    args = parser.parse_args()
    try:
        mean, sd = verify(args.run)
    except (OSError, AssertionError, ValueError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")

    print("PASS: Fresh results match the reference.")
    print("| Method | Forgetting | Final macro F1 | Recall | False-positive rate |")
    print("|---|---:|---:|---:|---:|")
    for name, label in METHODS.items():
        cells = [f"{mean.at[name, m]:.3f} +/- {sd.at[name, m]:.3f}" for m in METRICS]
        print("| " + " | ".join([label, *cells]) + " |")


if __name__ == "__main__":
    main()
