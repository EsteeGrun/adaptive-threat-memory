# Version 2 Results Summary

## Project

Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift

## Version 2 Setup

Version 2 improves the task stream by using disjoint normal examples across tasks. Instead of reusing the same Normal class examples in every task, the 93,000 normal examples were split into six separate chunks.

The task stream was:

1. Normal chunk 1 vs Generic
2. Normal chunk 2 vs Exploits
3. Normal chunk 3 vs Fuzzers
4. Normal chunk 4 vs DoS
5. Normal chunk 5 vs Reconnaissance
6. Normal chunk 6 vs Rare Attacks: Analysis, Backdoor, Shellcode, Worms

This setup is more realistic because both attack patterns and normal traffic distributions change over time.

## Methods Compared

1. Naive Sequential SGD
2. Random Replay SGD
3. Uncertainty Replay SGD

## Results

| Method | Avg Forgetting | Avg Final Macro F1 | Avg Attack Recall | Avg False Positive Rate |
|---|---:|---:|---:|---:|
| Naive Sequential | 0.1544 | 0.7645 | 0.7519 | 0.1256 |
| Random Replay | 0.0577 | 0.8587 | 0.8384 | 0.0883 |
| Uncertainty Replay | 0.0906 | 0.8195 | 0.7408 | 0.0415 |
| Hybrid Replay | 0.0550 | 0.8538 | 0.9613 | 0.2482 |

## Main Findings

Random Replay achieved the lowest average forgetting and the highest final Macro F1.

Random Replay also achieved the highest average attack recall, suggesting that it preserved attack detection capability better than the other methods.

Uncertainty Replay achieved the lowest false-positive rate, suggesting that uncertainty-based memory selection may behave more conservatively under the disjoint-normal task setup.

Naive Sequential training had the highest forgetting and the highest false-positive rate.

## Interpretation

Hybrid Replay achieved the lowest average forgetting and the highest average attack recall, suggesting that combining random and uncertainty-based memory examples can preserve attack knowledge effectively.

However, Hybrid Replay also produced the highest false-positive rate. This means the model became too aggressive: it caught many attacks but also incorrectly flagged many normal examples as attacks.

Random Replay achieved the highest final Macro F1 and a much lower false-positive rate than Hybrid Replay, making it the strongest operationally balanced method.

Uncertainty Replay achieved the lowest false-positive rate, but its recall and Macro F1 were lower than Random Replay.

Overall, the results show that replay strategy affects the tradeoff between catastrophic forgetting, attack recall, and false-positive control.

## Notable Task-Level Finding

Fuzzers remained difficult for all methods. Random Replay and Uncertainty Replay both showed relatively high forgetting on the Fuzzers task.

This suggests that some attack categories may be more vulnerable to forgetting, especially when normal traffic changes across tasks.

## Preliminary Conclusion

In a disjoint-normal continual-learning setup, Random Replay is the strongest overall method for adaptive cyber threat detection. It provides the best balance of retention, Macro F1, and attack recall. However, Uncertainty Replay may be useful when false-positive reduction is the priority.

## Next Steps

1. Add a hybrid replay method combining random replay and uncertainty replay.
2. Investigate why Fuzzers are difficult to retain.
3. Add feature-importance explanations for final predictions.
4. Update the README with Version 1 and Version 2 results.
5. Add a discussion of operational SOC tradeoffs: recall versus false positives.

## Hybrid Replay Threshold Tuning

Hybrid Replay initially achieved the lowest average forgetting and highest attack recall, but it also produced a high false-positive rate at the default decision threshold of 0.50.

To study the recall/false-positive tradeoff, thresholds from 0.50 to 0.95 were evaluated.

| Threshold | Avg Macro F1 | Avg Attack Recall | Avg False Positive Rate | Avg Precision |
|---:|---:|---:|---:|---:|
| 0.50 | 0.8538 | 0.9613 | 0.2482 | 0.8208 |
| 0.75 | 0.8609 | 0.9030 | 0.1619 | 0.8648 |
| 0.85 | 0.8460 | 0.8197 | 0.0914 | 0.9051 |
| 0.90 | 0.8194 | 0.7478 | 0.0588 | 0.9247 |
| 0.95 | 0.7649 | 0.6464 | 0.0417 | 0.9260 |

The threshold of 0.85 achieved a useful operating point: attack recall remained above 0.80 while the false-positive rate dropped below 0.10.

This suggests that Hybrid Replay can be made operationally more practical through threshold tuning. The default threshold maximizes sensitivity, while higher thresholds reduce analyst workload by lowering false positives.
## Final Operating Point Comparison

After threshold tuning, the final operating points were compared across replay methods and selected Hybrid Replay thresholds.

| Operating Point              | Threshold | Avg Forgetting | Avg Macro F1 | Avg Attack Recall | Avg False Positive Rate |        |
| ---------------------------- | --------: | -------------: | -----------: | ----------------: | ----------------------: | ------ |
| Uncertainty Replay           |   default |         0.0906 |       0.8195 |            0.7408 |                  0.0415 |        |
| Hybrid Replay threshold 0.90 |      0.90 |         0.0550 |       0.8194 |            0.7478 |                  0.0588 |        |
| Random Replay                |   default |         0.0577 |       0.8587 |            0.8384 |                  0.0883 |        |
| Hybrid Replay threshold 0.85 |      0.85 |         0.0550 |       0.8460 |            0.8197 |                  0.0914 |        |
| Naive Sequential             |   default |         0.1544 |       0.7645 |            0.7519 |                  0.1256 |        |
| Hybrid Replay threshold 0.75 |      0.75 |         0.0550 |       0.8609 |            0.9030 |                  0.1619 |        |
| Hybrid Replay                |   default |           0.50 |       0.0550 |            0.8538 |                  0.9613 | 0.2482 |

## Final Interpretation

Hybrid Replay achieved the lowest average forgetting, showing that combining random and uncertainty-selected memory examples can improve retention. However, at the default threshold, Hybrid Replay produced too many false positives.

Threshold tuning improved Hybrid Replay substantially. At threshold 0.85, Hybrid Replay kept attack recall above 0.80 while reducing the false-positive rate below 0.10.

However, Random Replay remained the strongest practical baseline. It achieved the highest final Macro F1 among the default methods, strong attack recall, low forgetting, and a false-positive rate below 0.10.

The main research finding is that replay strategy and decision threshold jointly affect the operational tradeoff between catastrophic forgetting, attack recall, and false-positive control.
## Random Replay Memory-Size Ablation

A memory-size ablation was conducted for Random Replay using memory sizes of 1000, 3000, 6000, and 10000 examples.

| Memory Size | Avg Forgetting | Avg Macro F1 | Avg Attack Recall | Avg False Positive Rate | Avg Precision |
|---:|---:|---:|---:|---:|---:|
| 1000 | 0.1093 | 0.8095 | 0.8349 | 0.1535 | 0.8660 |
| 3000 | 0.1005 | 0.8145 | 0.7285 | 0.0380 | 0.9509 |
| 6000 | 0.0577 | 0.8587 | 0.8384 | 0.0883 | 0.9098 |
| 10000 | 0.0577 | 0.8587 | 0.8384 | 0.0883 | 0.9098 |

The 6000-example replay memory achieved the best overall performance, with the lowest average forgetting and highest Macro F1. The 3000-example memory had the lowest false-positive rate and highest precision, but lower attack recall.

The 10000-example condition matched the 6000-example result because the current six-task setup adds 1000 examples per task, so the memory buffer never exceeds 6000 examples.

This suggests that replay memory size affects not only forgetting, but also the operational tradeoff between recall, precision, and false-positive rate.
## Explainability: Random Replay Feature Importance

A coefficient-based explainability analysis was added for the final Random Replay SGD model. Since the model is linear, positive coefficients indicate features that push predictions toward Attack, while negative coefficients indicate features that push predictions toward Normal.

The strongest features pushing predictions toward Attack included:

| Feature | Direction | Interpretation |
|---|---|---|
| dttl | Attack | Destination TTL behavior was highly informative for attack classification. |
| service_dns | Attack | DNS service activity was associated with attack predictions in this trained model. |
| state_INT | Attack | Certain connection states pushed the model toward attack. |
| service_smtp | Attack | SMTP service behavior contributed to attack classification. |
| dpkts | Attack | Destination packet count influenced attack predictions. |
| ct_dst_sport_ltm | Attack | Recent destination service-port count contributed to attack classification. |
| ct_state_ttl | Attack | Connection state and TTL count behavior pushed toward attack. |

The strongest features pushing predictions toward Normal included:

| Feature | Direction | Interpretation |
|---|---|---|
| swin | Normal | Source TCP window behavior pushed predictions toward normal. |
| dload | Normal | Destination load behavior pushed predictions toward normal. |
| proto_udp | Normal | UDP protocol behavior was associated with normal predictions. |
| dwin | Normal | Destination TCP window behavior pushed predictions toward normal. |
| service_ftp | Normal | FTP service behavior pushed predictions toward normal. |
| proto_tcp | Normal | TCP protocol behavior was associated with normal predictions. |
| state_CON | Normal | Connected-state behavior pushed predictions toward normal. |

The top original feature groups were protocol, service, destination TTL, connection state, TCP window features, load features, packet counts, and connection-count features.

These explanations are not causal. They show how the trained Random Replay linear model weighted encoded features after continual learning.

## False-Positive Root-Cause Analysis

A false-positive root-cause analysis was added using the local alert explanations from the final Random Replay SGD model.

The goal was to identify which features repeatedly pushed normal traffic toward the Attack class.

The strongest attack-pushing features in false positives were:

| Feature          | Interpretation                                                                           |
| ---------------- | ---------------------------------------------------------------------------------------- |
| sjit             | Source jitter contributed strongly to false-positive attack predictions.                 |
| dttl             | Destination TTL repeatedly pushed both true positives and false positives toward Attack. |
| djit             | Destination jitter contributed to false-positive attack predictions.                     |
| ct_state_ttl     | State/TTL count behavior pushed false positives toward Attack.                           |
| sttl             | Source TTL contributed to false-positive attack predictions.                             |
| state_FIN        | FIN connection state repeatedly appeared in false-positive explanations.                 |
| ct_dst_sport_ltm | Recent destination service-port count contributed to false-positive predictions.         |

The false positives shared several attack-pushing features with true positives, especially `dttl`, `ct_state_ttl`, `sttl`, `state_FIN`, and `ct_dst_sport_ltm`.

However, true positives also showed stronger contributions from packet, byte, and loss-related features such as `sbytes`, `sloss`, `dpkts`, and `dloss`.

This suggests that the model may over-alert on normal flows that resemble attacks in timing, TTL, and connection-state behavior, even when stronger packet-volume or loss evidence is weaker.

These results are based on selected high-confidence local alerts, not the entire dataset, so they should be interpreted as an exploratory error-analysis layer rather than a complete causal explanation.
