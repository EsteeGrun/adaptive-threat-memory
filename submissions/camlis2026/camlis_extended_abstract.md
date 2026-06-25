# Adaptive Threat Memory: Replay-Based Continual Learning for Intrusion Detection Under Concept Drift

## Abstract

Cyber threat detection models must adapt as attack behavior and benign network activity change over time. Naive sequential updates can cause catastrophic forgetting: a detector learns newer threats while losing performance on older ones. We study intrusion detection as a continual-learning problem using UNSW-NB15. Instead of treating UNSW-NB15 as a static benchmark, we reorganize attack categories into a sequential stream: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. We also introduce a disjoint-normal setting in which benign traffic is partitioned across tasks, so normal traffic changes along with attack traffic.

We compare Naive Sequential SGD with Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay. Replay substantially reduces forgetting. Random Replay provides the strongest practical balance, achieving average forgetting 0.0577, Macro-F1 0.8587, attack recall 0.8384, and false-positive rate 0.0883. Hybrid Replay achieves strong retention and recall, but requires threshold tuning to control false positives. False-positive analysis shows that false alarms are repeatedly driven by timing, jitter, TTL, and connection-state features. These results frame adaptive intrusion detection as an operational continual-learning problem involving retention, recall, false-positive control, and analyst interpretability.

## 1. Motivation

Learning-based intrusion detection systems are often evaluated as static supervised classifiers. This framing is useful for controlled comparison, but it hides a central operational problem: network environments change. New attack families appear, adversaries modify tactics, services evolve, and benign traffic changes as users, applications, and infrastructure shift.

A detector updated sequentially may adapt to new data but forget older attack patterns. In security, forgetting is not merely a benchmark issue: it can mean that an IDS adapts to a newer threat family while becoming less reliable on older attacks that remain operationally relevant.

This extended abstract reports the replay-memory component of Adaptive Threat Memory, a broader research agenda on governed memory for adaptive cybersecurity agents. The practical question studied here is: can replay-based continual learning help an intrusion detector learn new attack families while retaining older threat knowledge and controlling false positives on shifting benign traffic?

## 2. Problem Setup

We use UNSW-NB15 and reorganize its attack categories into a six-task stream: T1 Generic, T2 Exploits, T3 Fuzzers, T4 DoS, T5 Reconnaissance, and T6 rare attacks combining Analysis, Backdoor, Shellcode, and Worms. Each task is binary Normal-vs-Attack classification. Attack categories construct the task order, but evaluation remains binary.

We use a disjoint-normal setting: normal examples are partitioned across tasks instead of reused across the stream. Thus both the attack distribution and benign distribution shift over time. This makes false-positive behavior part of the continual-learning problem rather than a secondary static metric.

## 3. Methods and Metrics

We compare five sequential learning strategies under the same preprocessing and task stream. Naive Sequential SGD updates only on the current task and serves as the catastrophic-forgetting baseline. Random Replay trains on the current task plus class-balanced examples from previous tasks. Uncertainty Replay prioritizes examples near the decision boundary. Hybrid Replay combines random and uncertainty-based selection. Threshold-Tuned Hybrid Replay keeps the Hybrid model fixed but changes the decision threshold to study the recall/FPR tradeoff.

All methods use an incremental linear SGD classifier with one-hot encoded categorical features and scaled numeric features. After each task, the model is evaluated on all tasks in the stream.

We evaluate average forgetting, Macro-F1, attack recall, and false-positive rate. Average forgetting measures the drop between each task's best Macro-F1 during training and its final Macro-F1 after the last task, averaged across tasks. Macro-F1 measures balanced Normal/Attack performance. Attack recall measures detected attacks. False-positive rate measures normal examples incorrectly flagged as Attack. These metrics must be interpreted together because intrusion detection is operational: high recall can overwhelm analysts if false positives are excessive, while low false positives are not useful if the detector misses attacks or forgets older attack families.

## 4. Results

Replay-based methods substantially reduce forgetting compared with Naive Sequential SGD. Naive Sequential SGD has average forgetting 0.1544, while Random Replay reduces forgetting to 0.0577. Hybrid Replay achieves the lowest forgetting, 0.0550, but its default behavior requires threshold tuning to control false positives.

| Method | Forgetting | Macro-F1 | Recall | FPR |
|---|---:|---:|---:|---:|
| Naive SGD | 0.1544 | 0.7645 | 0.7519 | 0.1256 |
| Uncertainty | 0.0906 | 0.8195 | 0.7408 | 0.0415 |
| Random | 0.0577 | 0.8587 | 0.8384 | 0.0883 |
| Hybrid τ=.85 | 0.0550 | 0.8460 | 0.8197 | 0.0914 |
| Hybrid τ=.75 | 0.0550 | 0.8609 | 0.9030 | 0.1619 |

Random Replay provides the strongest practical balance. It achieves low forgetting, high Macro-F1, strong attack recall, and FPR below 0.10. Uncertainty Replay has the lowest FPR, 0.0415, but sacrifices recall and retention. Hybrid Replay at threshold 0.75 has the highest recall and Macro-F1, but FPR rises to 0.1619, which may be costly for analyst workload.

These results suggest that replay should not be evaluated only by retention or recall. The operating threshold matters because it changes deployment behavior.

These results point to a practical deployment lesson. The best adaptive detector is not necessarily the one with the lowest forgetting or the highest recall in isolation. For security operations, the useful operating point is the one that preserves older threat knowledge, detects new attacks, and keeps false positives low enough for analysts to trust and review the alerts.


## 5. False-Positive Root-Cause Analysis

Because the detector is linear, feature-level contributions can be inspected directly. False positives were not random: they were repeatedly pushed toward Attack by timing, jitter, TTL, and connection-state features, including `sjit`, `dttl`, `djit`, `ct_state_ttl`, `sttl`, `state_FIN`, and `ct_dst_sport_ltm`.

True positives shared some TTL and connection-state signals, but more often included stronger packet, byte, and loss-related evidence such as `sbytes`, `sloss`, `dpkts`, and `dloss`. This suggests a useful triage distinction: false positives are often driven by timing and state-like behavior, while true positives contain stronger traffic-volume or loss evidence.

The false-positive findings also suggest that replay-memory design should be evaluated with error analysis, not only aggregate performance. A method that reduces forgetting may still produce systematic false alarms if it overweights timing or state-like benign patterns. This motivates future memory-governance mechanisms that decide which examples should be trusted, replayed, quarantined, or sent for review.


## 6. Limitations and Next Steps

This extended abstract reports a focused replay-memory experiment, not a full LLM cyber-agent implementation. UNSW-NB15 is static, the stream is constructed from attack categories, and task ordering may affect forgetting. Future work will extend the study toward drift-conditioned memory routing, correctness-gated retrieval memory, guarded LLM alert explanations, poisoning simulations, and governed memory states. These are future directions, not claims of this submission.

Overall, the results suggest that replay-based continual learning is promising for adaptive intrusion detection when evaluated as an operational tradeoff involving retention, recall, false-positive control, and analyst interpretability.

## References

[1] N. Moustafa and J. Slay, “UNSW-NB15: A comprehensive data set for network intrusion detection systems,” 2015 Military Communications and Information Systems Conference, IEEE, 2015.

[2] N. Moustafa and J. Slay, “The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 dataset and the comparison with the KDD99 dataset,” Information Security Journal: A Global Perspective, 2016.

[3] J. Kirkpatrick et al., “Overcoming catastrophic forgetting in neural networks,” Proceedings of the National Academy of Sciences, 2017.

[4] Z. Li and D. Hoiem, “Learning without Forgetting,” IEEE Transactions on Pattern Analysis and Machine Intelligence, 2018.

[5] X. Zhang, R. Zhao, Z. Jiang, H. Chen, Y. Ding, E. C. H. Ngai, and S.-H. Yang, “Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection,” IEEE INFOCOM, 2025.
