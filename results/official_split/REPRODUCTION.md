# Clean Reproduction Check

On December 2, 2026, the five-seed benchmark was rerun on Apple silicon
in a new folder and Python 3.12.2 virtual environment, using the
[README commands](../../README.md#reproduce) and the two official CSVs.
The runner and input fingerprints matched [run_metadata.json](run_metadata.json).
The output directory matched the saved reference byte for byte, and all
three protocol tests passed. A pandas dtype-selection deprecation warning
did not change the results.

The verification command reconstructed Table 1 from the test confusion
counts. Here, values are mean +/- sample standard deviation across seeds.

| Method | Forgetting | Final macro F1 | Recall | False-positive rate |
|---|---:|---:|---:|---:|
| Sequential | 0.193 +/- 0.011 | 0.647 +/- 0.010 | 0.665 +/- 0.012 | 0.260 +/- 0.018 |
| Random | 0.045 +/- 0.010 | 0.779 +/- 0.007 | 0.860 +/- 0.015 | 0.240 +/- 0.023 |
| Uncertainty | 0.044 +/- 0.012 | 0.785 +/- 0.010 | 0.855 +/- 0.008 | 0.229 +/- 0.014 |
| Hybrid | 0.041 +/- 0.009 | 0.788 +/- 0.011 | 0.857 +/- 0.024 | 0.225 +/- 0.027 |

The numbers match the manuscript. This is a clean local rerun of the same
protocol and data, not independent replication, peer review, or validation on
a new dataset. The test source had been inspected in earlier exploratory work.
