# Adaptive Threat Memory

An offline study of replay, forgetting, and false alarms in sequential binary
intrusion detection. The six tasks introduce different UNSW-NB15 attack
families; their order is constructed, not chronological. The study does not
validate a deployed detector or an autonomous response system.

## Current Results

Five paired seeds, with thresholds selected separately for each method and
checkpoint using only seen-task validation rows:

| Method | Forgetting (first 5 tasks) | Final task-average macro F1 | Attack recall | False-positive rate |
|---|---:|---:|---:|---:|
| Naive sequential | 0.1928 | 0.6474 | 0.6654 | 0.2596 |
| Random replay | 0.0445 | 0.7792 | 0.8603 | 0.2400 |
| Uncertainty replay | 0.0443 | 0.7853 | 0.8548 | 0.2287 |
| Hybrid replay | 0.0406 | 0.7882 | 0.8571 | 0.2247 |

Replay reduced forgetting in this experiment. No validation-tuned method
met the 10% false-positive target on test, and these runs do not establish
superiority among replay variants. See the [research manuscript](paper/official_split_study.tex),
[aggregate results](results/official_split/v2_multiseed_mean_std_summary.csv),
and [run metadata](results/official_split/run_metadata.json).

## Reproduce

Use Python 3.12 (the reference run used 3.12.2). Get the training and testing
CSVs from the [UNSW-NB15 dataset
provider](https://research.unsw.edu.au/projects/unsw-nb15-dataset) and place
the files `UNSW_NB15_training-set.csv` and `UNSW_NB15_testing-set.csv` in
`data/raw/`. The raw data is not bundled.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-benchmark.txt
MPLBACKEND=Agg python scripts/run_v2_multiseed.py --data-dir data/raw \
  --out-dir results/reproduction --seeds 1 2 3 4 5
python -m unittest discover -s tests
python scripts/verify_official_split.py results/reproduction
```

The runner removes exact feature duplicates in training and excludes test
rows with matching training features. It holds out validation from official
training data and freezes preprocessing after fitting on task 1 training.
Scores, thresholds, and counts are saved separately from earlier results.
The verification command compares the input fingerprints, protocol, and
numerical results with the saved reference and reconstructs Table 1 from
the new run's confusion counts. Expected output starts with
`PASS: Fresh results match the reference.` The pinned pandas version can
emit a dtype-selection deprecation warning; it does not affect this run.

## Historical Artifacts

The earlier V1/V2 reports, memory-size ablations, coefficient explanations,
and manual analyst-summary examples are retained as exploratory artifacts.
The legacy threshold search inspected test scores; the old multi-seed
runner also pooled the source splits and fitted scaling on future tasks'
training data. Do not cite the legacy operating points as held-out estimates
or compare their numbers directly with this revised protocol.
