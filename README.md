# Adaptive Threat Memory

Continual Learning for Cyber Threat Detection Under Concept Drift

## Project Overview

This project studies continual learning for cyber threat detection. Security environments are non-stationary: normal behavior changes, adversaries adapt, and new attack patterns emerge over time. A useful AI threat detection system should adapt to new attacks without catastrophically forgetting older ones.

The goal of this project is to compare incremental learning strategies for intrusion detection under a sequential task setup using the UNSW-NB15 dataset.

## Research Question

How can continual-learning methods help cyber threat detection models adapt to evolving attack patterns while minimizing catastrophic forgetting, controlling false positives, and maintaining useful detection performance?

## Dataset

This project uses the UNSW-NB15 intrusion detection dataset.

The data was organized into six sequential binary classification tasks:

1. Normal vs Generic
2. Normal vs Exploits
3. Normal vs Fuzzers
4. Normal vs DoS
5. Normal vs Reconnaissance
6. Normal vs Rare Attacks: Analysis, Backdoor, Shellcode, Worms

Each task simulates a changing threat environment.

## Methods

Three incremental learning methods were compared:

### 1. Naive Sequential SGD

The model is trained sequentially on each task without access to previous task data.

### 2. Random Replay SGD

The model is trained on the current task plus a small replay memory of randomly selected examples from previous tasks.

### 3. Uncertainty Replay SGD

The model is trained on the current task plus a replay memory containing examples where the model was most uncertain. Uncertainty is measured by how close the predicted attack probability is to 0.5.

## Metrics

The project evaluates:

- Average forgetting
- Final Macro F1
- Attack recall
- False positive rate

Average forgetting measures how much performance drops on previous tasks after learning later tasks.

## Results

| Method | Avg Forgetting | Avg Final Macro F1 | Avg Attack Recall | Avg False Positive Rate |
|---|---:|---:|---:|---:|
| Naive Sequential | 0.1534 | 0.7551 | 0.6840 | 0.0827 |
| Random Replay | **0.0595** | **0.8192** | 0.6602 | **0.0329** |
| Uncertainty Replay | 0.0726 | 0.8119 | **0.7632** | 0.0748 |

## Main Version 2 Finding

In the more realistic disjoint-normal task stream, Hybrid Replay achieved the lowest average forgetting and highest attack recall, but also produced the highest false-positive rate. Random Replay achieved the highest final Macro F1 and a more practical false-positive rate, making it the best operational balance. Uncertainty Replay produced the lowest false-positive rate but lower recall.

This suggests that continual-learning memory design is not only about reducing forgetting. In cyber threat detection, memory strategy also changes the tradeoff between detection sensitivity and analyst workload.
## Final Operating Point Analysis

A Hybrid Replay method was added to combine two memory strategies:

* random examples for broad task coverage
* uncertainty-selected examples for difficult boundary cases

Hybrid Replay achieved the lowest average forgetting, but at the default threshold it produced too many false positives. To study this tradeoff, Hybrid Replay was evaluated across decision thresholds from 0.50 to 0.95.

| Operating Point              | Avg Forgetting | Avg Macro F1 | Avg Attack Recall | Avg False Positive Rate |
| ---------------------------- | -------------: | -----------: | ----------------: | ----------------------: |
| Random Replay                |         0.0577 |       0.8587 |            0.8384 |                  0.0883 |
| Hybrid Replay threshold 0.85 |         0.0550 |       0.8460 |            0.8197 |                  0.0914 |
| Hybrid Replay threshold 0.75 |         0.0550 |       0.8609 |            0.9030 |                  0.1619 |
| Uncertainty Replay           |         0.0906 |       0.8195 |            0.7408 |                  0.0415 |
| Naive Sequential             |         0.1544 |       0.7645 |            0.7519 |                  0.1256 |

### Main Finding

Random Replay provided the best operational balance: low forgetting, high Macro F1, strong attack recall, and a false-positive rate below 0.10.

Hybrid Replay achieved slightly lower forgetting and could reach very high attack recall, but required threshold tuning to control false positives. At threshold 0.85, Hybrid Replay achieved recall above 0.80 with a false-positive rate below 0.10.

This suggests that continual-learning systems for cyber threat detection should be evaluated not only by forgetting and recall, but also by decision threshold behavior and false-positive burden.


## Key Findings

Naive sequential training suffered substantial catastrophic forgetting, especially on the first task.

Random replay achieved the lowest average forgetting, highest final Macro F1, and lowest false-positive rate. This suggests that even a simple replay buffer can substantially improve retention in sequential cyber threat detection.

Uncertainty replay achieved the highest average attack recall, but also produced more false positives than random replay. This suggests a recall/false-alarm tradeoff: uncertainty-based replay may encourage more aggressive attack detection, while random replay provides a better operational balance.

## Figures

### Average Forgetting by Method

![Average Forgetting](results/figures/average_forgetting_by_method.png)

### Average Final Macro F1 by Method

![Average Final Macro F1](results/figures/average_final_macro_f1_by_method.png)

### Task-by-Task Forgetting

![Task-by-Task Forgetting](results/figures/task_by_task_forgetting.png)

### Average Final False Positive Rate

![Average Final False Positive Rate](results/figures/average_final_false_positive_rate_by_method.png)

### Average Final Attack Recall

![Average Final Attack Recall](results/figures/average_final_attack_recall_by_method.png)

## Preliminary Conclusion

Replay-based continual learning substantially improves retention in sequential cyber threat detection. Random replay provides the best overall balance between retention, Macro F1, and false-positive control. Uncertainty replay improves attack recall but increases false positives, suggesting that memory-selection strategies affect the operational tradeoff between detection sensitivity and analyst workload.

## Limitations

This is an initial experimental prototype.

Current limitations:

- The task stream is based on attack categories rather than true chronological timestamps.
- Each task reuses the same normal class examples, which may make the false-positive rate similar across tasks.
- The model is a linear SGD classifier, not a deep neural network.
- The current setup evaluates binary attack detection rather than multiclass attack classification.
- The project does not yet include explainability or LLM-generated analyst summaries.

## Next Steps

1. Create a more realistic task stream using disjoint normal examples.
2. Add drift-aware replay.
3. Evaluate multiclass attack classification.
4. Add feature importance or SHAP explanations.
5. Generate analyst-style alert summaries.
6. Compare with stronger models such as Random Forest retraining, MLPs, and online neural networks.
Version 1: shared normal examples
Version 2: disjoint normal examples
Version 1 showed that random replay reduced forgetting under an attack-category task stream. Version 2 confirmed that random replay remained strongest when normal traffic was split into disjoint chunks, making the setup more realistic.
## Threshold Tuning Result

Hybrid Replay achieved the lowest average forgetting and highest attack recall, but its default threshold produced too many false positives. Threshold tuning showed that increasing the decision threshold from 0.50 to 0.85 reduced the false-positive rate from 0.2482 to 0.0914 while keeping attack recall at 0.8197.

This shows that continual-learning models for cyber threat detection should not be evaluated only by forgetting or recall. The decision threshold also controls the operational tradeoff between detection sensitivity and analyst workload.
### Final Operating Point Tradeoff

![Final Operating Point Tradeoff](results/figures/v2_final_operating_point_tradeoff.png)
### Final Operating Point Tradeoff

![Final Operating Point Tradeoff](results/figures/v2_final_operating_point_tradeoff.png)

## Memory-Size Ablation

Random Replay was evaluated with different memory sizes. The 6000-example memory achieved the best overall balance of low forgetting, high Macro F1, and strong attack recall.

![Memory Size vs Forgetting](results/figures/v2_random_replay_memory_size_vs_forgetting.png)

![Memory Size Tradeoffs](results/figures/v2_random_replay_memory_size_tradeoffs.png)
## Explainability

A coefficient-based feature-importance analysis was added for the final Random Replay SGD model. Positive coefficients push predictions toward Attack, while negative coefficients push predictions toward Normal.

The model relied heavily on protocol, service, connection state, TTL behavior, packet counts, byte/load behavior, jitter/loss, and connection-count features.

Top attack-pushing features included destination TTL (`dttl`), DNS service, internal connection state, SMTP service, destination packets, destination service-port counts, and state/TTL count features.

Top normal-pushing features included TCP window features, destination load, UDP/TCP protocol indicators, FTP service, connected-state behavior, and packet-count features.

These coefficient-based explanations are model-specific and should not be interpreted as causal explanations.
### Feature Importance Figures

![Top Attack Features](results/figures/v2_random_replay_top_attack_features.png)

![Top Normal Features](results/figures/v2_random_replay_top_normal_features.png)

![Feature Group Importance](results/figures/v2_random_replay_feature_group_importance.png)