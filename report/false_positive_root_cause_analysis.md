# False Positive Root-Cause Analysis

Model: Version 2 Random Replay SGD

This analysis uses the local alert explanations to identify which features repeatedly pushed normal traffic toward the Attack class.

The analysis compares attack-pushing feature contributions in:

- true positives: real attacks correctly classified as attacks
- false positives: normal flows incorrectly classified as attacks

These are model-specific explanations, not causal claims.

## Top Attack-Pushing Features in False Positives

| Feature | Original Feature | Count | Total Contribution | Mean Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 6 | 224.2762 | 37.3794 |
| dttl | dttl | 6 | 147.9310 | 24.6552 |
| djit | djit | 6 | 43.4426 | 7.2404 |
| ct_state_ttl | ct_state_ttl | 6 | 12.7014 | 2.1169 |
| sttl | sttl | 6 | 11.1908 | 1.8651 |
| state_FIN | state | 6 | 9.2682 | 1.5447 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 6 | 5.1985 | 0.8664 |
| dmean | dmean | 6 | 3.3182 | 0.5530 |
| dtcpb | dtcpb | 5 | 2.6222 | 0.5244 |
| ct_flw_http_mthd | ct_flw_http_mthd | 3 | 19.6482 | 6.5494 |
| ct_src_dport_ltm | ct_src_dport_ltm | 2 | 0.3682 | 0.1841 |
| dpkts | dpkts | 1 | 0.2023 | 0.2023 |
| ct_dst_ltm | ct_dst_ltm | 1 | 0.1559 | 0.1559 |

## Top Original Feature Groups in False Positives

| Original Feature | Count | Total Contribution | Mean Contribution |
|---|---:|---:|---:|
| sjit | 6 | 224.2762 | 37.3794 |
| dttl | 6 | 147.9310 | 24.6552 |
| djit | 6 | 43.4426 | 7.2404 |
| ct_state_ttl | 6 | 12.7014 | 2.1169 |
| sttl | 6 | 11.1908 | 1.8651 |
| state | 6 | 9.2682 | 1.5447 |
| ct_dst_sport_ltm | 6 | 5.1985 | 0.8664 |
| dmean | 6 | 3.3182 | 0.5530 |
| dtcpb | 5 | 2.6222 | 0.5244 |
| ct_flw_http_mthd | 3 | 19.6482 | 6.5494 |
| ct_src_dport_ltm | 2 | 0.3682 | 0.1841 |
| dpkts | 1 | 0.2023 | 0.2023 |
| ct_dst_ltm | 1 | 0.1559 | 0.1559 |

## Features Shared by True Positives and False Positives

| Feature | Original Feature | TP Count | FP Count | TP Total Contribution | FP Total Contribution |
|---|---|---:|---:|---:|---:|
| sjit | sjit | 2 | 6 | 34.0667 | 224.2762 |
| dttl | dttl | 6 | 6 | 147.9310 | 147.9310 |
| djit | djit | 2 | 6 | 50.7603 | 43.4426 |
| ct_state_ttl | ct_state_ttl | 6 | 6 | 16.9353 | 12.7014 |
| sttl | sttl | 6 | 6 | 6.6578 | 11.1908 |
| state_FIN | state | 5 | 6 | 7.7235 | 9.2682 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 6 | 6 | 4.0845 | 5.1985 |
| dmean | dmean | 5 | 6 | 17.9990 | 3.3182 |
| dtcpb | dtcpb | 3 | 5 | 2.3818 | 2.6222 |
| ct_flw_http_mthd | ct_flw_http_mthd | 2 | 3 | 25.8998 | 19.6482 |
| dpkts | dpkts | 4 | 1 | 113.8412 | 0.2023 |

## Interpretation

False positives occur when normal flows contain feature patterns that the trained model associates with attacks.
Features that repeatedly appear in false positives are useful candidates for error analysis, threshold tuning, and analyst review.

In a SOC setting, this type of analysis can help identify why a model generates false alarms and which feature patterns may require calibration, additional training data, or more careful alert triage.
