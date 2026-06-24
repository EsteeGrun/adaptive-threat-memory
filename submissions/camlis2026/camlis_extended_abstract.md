# Adaptive Threat Memory: Replay-Based Continual Learning for Intrusion Detection Under Concept Drift

## Abstract

Cyber threat detection models must adapt as attack behavior and benign network activity change over time. Naive sequential model updates can introduce catastrophic forgetting: a detector learns newer threats while losing performance on older ones. We study intrusion detection as a continual-learning problem using the UNSW-NB15 dataset. Instead of treating UNSW-NB15 as a static train-test benchmark, we reorganize attack categories into a sequential stream: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. We also introduce a disjoint-normal setting in which benign traffic is partitioned across tasks, so that normal traffic changes along with attack traffic.

We compare Naive Sequential SGD with replay-based strategies: Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay. We evaluate methods using average forgetting, Macro-F1, attack recall, and false-positive rate. Results show that replay substantially reduces forgetting. Random Replay provides the strongest practical operating balance, achieving average forgetting 0.0577, Macro-F1 0.8587, attack recall 0.8384, and false-positive rate 0.0883. Hybrid Replay achieves strong retention and recall, but requires threshold tuning to control false positives. We also add a false-positive root-cause analysis layer, showing that false alarms are repeatedly driven by timing, jitter, TTL, and connection-state features. These results frame adaptive intrusion detection as an operational continual-learning problem involving retention, recall, false-positive control, and analyst interpretability.

## 1. Motivation

Learning-based intrusion detection systems are often evaluated as static supervised classifiers. A model is trained on a fixed dataset and evaluated on held-out examples from the same benchmark. This framing is useful for controlled comparison, but it hides a central operational problem: network environments change. New attack families appear, adversaries modify tactics, services evolve, and benign traffic changes as users, applications, and infrastructure shift.

A detector that is updated sequentially may adapt to new data but forget older attack patterns. This is catastrophic forgetting, a central challenge in continual learning. In security, forgetting is not merely a drop in benchmark accuracy. It can mean that an IDS adapts to a newer threat family while becoming less reliable on older attacks that remain relevant.

This work asks a practical question: can replay-based continual learning help an intrusion detector learn new attack families while retaining older threat knowledge and controlling false positives on shifting benign traffic?

## 2. Problem Setup

We use the UNSW-NB15 intrusion detection dataset and reorganize its attack categories into a six-task sequential stream. Each task is a binary classification problem, where the model predicts Normal or Attack. The attack category is used to construct the task, but evaluation is binary.

| Task | Binary Task      | Attack Category                                    |
| ---- | ---------------- | -------------------------------------------------- |
| 1    | Normal vs Attack | Generic                                            |
| 2    | Normal vs Attack | Exploits                                           |
| 3    | Normal vs Attack | Fuzzers                                            |
| 4    | Normal vs Attack | DoS                                                |
| 5    | Normal vs Attack | Reconnaissance                                     |
| 6    | Normal vs Attack | Rare attacks: Analysis, Backdoor, Shellcode, Worms |

We introduce a disjoint-normal setting. Instead of reusing the same normal traffic across all tasks, normal examples are partitioned across tasks. This means both the attack distribution and benign distribution shift over the sequence. This setting is more realistic than a fixed-normal benchmark because false-positive behavior depends strongly on how normal traffic changes over time.

## 3. Methods

We compare five sequential learning strategies using the same preprocessing, task stream, and evaluation protocol.

Naive Sequential SGD updates only on the current task and does not retain previous examples. This is the catastrophic-forgetting baseline.

Random Replay maintains a class-balanced memory buffer of examples from previous tasks. At each step, the model trains on the current task plus randomly sampled memory examples.

Uncertainty Replay stores examples near the decision boundary, using predicted attack probabilities close to 0.5 as a measure of uncertainty.

Hybrid Replay combines Random Replay and Uncertainty Replay, aiming to preserve broad task coverage while emphasizing difficult boundary cases.

Threshold-Tuned Hybrid Replay keeps the same trained Hybrid Replay model but changes the decision threshold used to convert attack probabilities into binary predictions. This evaluates the operational tradeoff between attack recall and false-positive rate.

All methods use an incremental linear SGD classifier. Categorical network-flow features are one-hot encoded, numeric features are scaled, and the model is evaluated after each task on all tasks in the stream.

## 4. Evaluation Metrics

We evaluate methods using retention and operational metrics.

Average forgetting measures how much performance on a task declines after later tasks are learned. For each task, forgetting is the difference between the best Macro-F1 achieved during training and the final Macro-F1 after the last task.

```text
forgetting_i = best_macro_f1_i - final_macro_f1_i
average_forgetting = mean(forgetting_i)
```

Macro-F1 measures balanced final classification performance across Normal and Attack classes. Attack recall measures the fraction of actual attack examples correctly identified as Attack. False-positive rate measures the fraction of normal examples incorrectly flagged as Attack.

These metrics are analyzed together because intrusion detection is operational. A detector with high recall but excessive false positives may overwhelm analysts. A detector with low false positives but poor recall may miss attacks. A useful adaptive detector must balance retention, detection, and alert burden.

## 5. Results

Replay-based methods substantially reduce forgetting compared with Naive Sequential SGD. Naive Sequential SGD has average forgetting 0.1544, while Random Replay reduces forgetting to 0.0577. Hybrid Replay achieves the lowest forgetting, 0.0550, but its default operating point produces a high false-positive rate.
![Figure 1. Average forgetting by continual-learning method. Replay-based methods substantially reduce forgetting compared with Naive Sequential SGD.](figures/v2_average_forgetting_by_method.png)

The final operating-point comparison is shown below.

| Method                 | Forgetting | Macro-F1 | Recall |    FPR |
| ---------------------- | ---------: | -------: | -----: | -----: |
| Naive Sequential       |     0.1544 |   0.7645 | 0.7519 | 0.1256 |
| Uncertainty Replay     |     0.0906 |   0.8195 | 0.7408 | 0.0415 |
| Random Replay          |     0.0577 |   0.8587 | 0.8384 | 0.0883 |
| Hybrid, threshold 0.85 |     0.0550 |   0.8460 | 0.8197 | 0.0914 |
| Hybrid, threshold 0.75 |     0.0550 |   0.8609 | 0.9030 | 0.1619 |

Random Replay provides the strongest practical balance. It achieves low forgetting, high Macro-F1, strong attack recall, and a false-positive rate below 0.10. Uncertainty Replay achieves the lowest false-positive rate, 0.0415, but it sacrifices recall and retention. Hybrid Replay at threshold 0.75 achieves the highest recall and Macro-F1, but the false-positive rate rises to 0.1619, which may be costly in analyst workload.
![Figure 2. Recall and false-positive operating-point tradeoff. Random Replay provides the strongest practical balance, while Hybrid Replay requires threshold tuning to control false positives.](figures/v2_final_operating_point_tradeoff.png)

These results suggest that replay should not be evaluated only by retention or recall. The operating threshold matters because it changes the practical deployment behavior of the detector.

## 6. False-Positive Root-Cause Analysis

We also analyze why the final Random Replay model produces false positives. Because the detector is linear, each feature contributes to the attack score through its transformed feature value multiplied by the learned coefficient.

```text
local contribution = transformed feature value × model coefficient
```

False positives were not random. They were repeatedly pushed toward Attack by timing, jitter, TTL, and connection-state features. The strongest false-positive drivers included `sjit`, `dttl`, `djit`, `ct_state_ttl`, `sttl`, `state_FIN`, and `ct_dst_sport_ltm`.

True positives shared some TTL and connection-state signals, but more often included stronger packet, byte, and loss-related evidence, such as `sbytes`, `sloss`, `dpkts`, and `dloss`. This suggests a useful triage distinction: false positives are often driven by timing and state-like behavior, while true positives contain stronger traffic-volume or loss evidence.

This analysis connects continual-learning behavior to SOC-facing concerns. A model can achieve strong aggregate metrics while still producing systematic false alarms. Identifying recurring false-positive drivers can support threshold tuning, calibration, memory selection, and analyst review.

## 7. Limitations and Next Steps

This study has several limitations. UNSW-NB15 is a static benchmark, and the sequential stream is constructed from attack categories rather than timestamped deployment data. Task ordering may affect forgetting behavior. The current detector is a linear SGD classifier, which supports efficient updates and interpretability but does not cover the full range of nonlinear IDS models. Additional baselines such as Elastic Weight Consolidation, Learning without Forgetting, and more advanced replay-selection methods would strengthen the comparison.

Despite these limitations, the study shows that replay-based continual learning is promising for adaptive intrusion detection when evaluated as an operational tradeoff. Future work will evaluate additional task orderings, stronger continual-learning baselines, nonlinear models, and analyst-facing summaries under faithfulness and usefulness criteria.

## References

[1] N. Moustafa and J. Slay, “UNSW-NB15: A comprehensive data set for network intrusion detection systems,” 2015 Military Communications and Information Systems Conference, IEEE, 2015.

[2] N. Moustafa and J. Slay, “The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 dataset and the comparison with the KDD99 dataset,” Information Security Journal: A Global Perspective, 2016.

[3] J. Kirkpatrick et al., “Overcoming catastrophic forgetting in neural networks,” Proceedings of the National Academy of Sciences, 2017.

[4] Z. Li and D. Hoiem, “Learning without Forgetting,” IEEE Transactions on Pattern Analysis and Machine Intelligence, 2018.

[5] X. Zhang, R. Zhao, Z. Jiang, H. Chen, Y. Ding, E. C. H. Ngai, and S.-H. Yang, “Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection,” IEEE INFOCOM, 2025.