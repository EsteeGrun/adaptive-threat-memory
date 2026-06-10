# Adaptive Threat Memory

Continual Learning for Cyber Threat Detection Under Concept Drift

A continual-learning cyber threat detection project studying catastrophic forgetting, replay memory, threshold tuning, and explainable false-positive behavior under concept drift.

A continual-learning cyber threat detection project studying catastrophic forgetting, replay memory, threshold tuning, and explainable false-positive behavior under concept drift.

## Research Abstract

Cyber threat detection models must adapt to new attack patterns over time, but sequential updates can cause catastrophic forgetting of previously learned threats. This project studies continual learning for intrusion detection under concept drift using the UNSW-NB15 dataset.

The dataset was transformed into a sequential task stream in which attack categories are introduced over time. I evaluated naive sequential SGD, random replay, uncertainty-based replay, hybrid replay, and threshold-tuned hybrid replay. A more realistic task-stream version used disjoint normal traffic across tasks so that benign traffic also shifts over time.

The results show that naive sequential learning suffers from substantial forgetting, while replay-based methods improve retention. Random replay produced the best practical operating balance, combining low forgetting, strong Macro F1, strong attack recall, and an acceptable false-positive rate. Hybrid replay achieved the lowest forgetting and highest recall, but required threshold tuning to reduce false positives.

The project further adds memory-size ablation, global feature importance, local alert explanations, and false-positive root-cause analysis. These explainability layers show how the trained continual-learning model uses protocol, service, state, TTL, packet, byte, jitter, loss, and connection-count features, and why some normal flows are incorrectly flagged as attacks.

This work frames adaptive cyber threat detection as an operational continual-learning problem where model updates must balance plasticity, retention, recall, and analyst workload.


## Research Abstract

Cyber threat detection models must adapt to new attack patterns over time, but sequential updates can cause catastrophic forgetting of previously learned threats. This project studies continual learning for intrusion detection under concept drift using the UNSW-NB15 dataset.

The dataset was transformed into a sequential task stream in which attack categories are introduced over time. I evaluated naive sequential SGD, random replay, uncertainty-based replay, hybrid replay, and threshold-tuned hybrid replay. A more realistic task-stream version used disjoint normal traffic across tasks so that benign traffic also shifts over time.

The results show that naive sequential learning suffers from substantial forgetting, while replay-based methods improve retention. Random replay produced the best practical operating balance, combining low forgetting, strong Macro F1, strong attack recall, and an acceptable false-positive rate. Hybrid replay achieved the lowest forgetting and highest recall, but required threshold tuning to reduce false positives.

The project further adds memory-size ablation, global feature importance, local alert explanations, and false-positive root-cause analysis. These explainability layers show how the trained continual-learning model uses protocol, service, state, TTL, packet, byte, jitter, loss, and connection-count features, and why some normal flows are incorrectly flagged as attacks.

This work frames adaptive cyber threat detection as an operational continual-learning problem where model updates must balance plasticity, retention, recall, and analyst workload.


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

## Project Workflow

This project is organized as an end-to-end continual-learning pipeline for adaptive cyber threat detection.

```text
UNSW-NB15 Dataset
        |
        v
Data Exploration and Baseline Models
        |
        v
Sequential Task Stream Construction
(Generic → Exploits → Fuzzers → DoS → Reconnaissance → Rare Attacks)
        |
        v
Continual Learning Experiments
- Naive Sequential SGD
- Random Replay
- Uncertainty Replay
- Hybrid Replay
        |
        v
Operational Evaluation
- Catastrophic forgetting
- Final Macro F1
- Attack recall
- False-positive rate
- Precision and accuracy
        |
        v
Threshold Tuning and Memory-Size Ablation
        |
        v
Explainability Layer
- Global coefficient-based feature importance
- Local alert explanations
- False-positive root-cause analysis
        |
        v
Analyst Summary Layer
- Rule-based SOC summaries
- Prepared LLM prompt dataset
- ChatGPT-assisted prototype summaries
- Local OpenAI API script ready for future quota-enabled generation
```

The pipeline is designed to study not only whether a model can detect attacks, but whether it can continue learning new attack categories while retaining older knowledge and controlling analyst workload from false positives.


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

## Rule-Based Analyst Summaries

A rule-based analyst-summary layer was added after the local explanation stage.

The script converts local feature-contribution explanations into SOC-style summaries for individual alerts. Each summary includes:

* alert ID
* task name
* true category
* model attack score
* top attack-pushing features
* top normal-pushing features
* analyst-style recommended review action

This produces readable alert explanations such as whether the model focused on TTL/state-count behavior, packet or byte-volume behavior, packet-loss behavior, timing/jitter behavior, or service/protocol behavior.

The rule-based summaries provide a reproducible baseline before adding an LLM-generated analyst-summary layer.

Outputs:

```text
results/tables/v2_rule_based_analyst_summaries.csv
report/rule_based_analyst_summaries.md
```

### Feature Importance Figures

![Top Attack Features](results/figures/v2_random_replay_top_attack_features.png)

![Top Normal Features](results/figures/v2_random_replay_top_normal_features.png)

![Feature Group Importance](results/figures/v2_random_replay_feature_group_importance.png)

## Local Alert Explanations

A local explanation layer was added for individual suspicious alerts. For each task, the system selects:

- one true positive alert: a real attack correctly classified as attack
- one false positive alert: normal traffic incorrectly classified as attack

For each selected alert, the explanation computes local feature contributions using the final Random Replay SGD model.

For a linear model, the local contribution is:

```text
transformed feature value × model coefficient

## Local Alert Explanation Layer

A local explanation layer was added for the final Random Replay SGD model.

For each of the six tasks, the system selected:

1. the highest-confidence true positive
2. the highest-confidence false positive

This produced 12 local alert explanations.

| Alert ID | Case Type | Task | True Category | Attack Probability | Proto | Service | State | sbytes | dbytes | sttl | dttl |
|---|---|---|---|---:|---|---|---|---:|---:|---:|---:|
| alert_001 | True Positive | Generic | Generic | 1.0000 | tcp | - | FIN | 24148 | 4608159 | 62 | 252 |
| alert_002 | False Positive | Generic | Normal | 1.0000 | tcp | - | FIN | 534 | 268 | 254 | 252 |
| alert_003 | True Positive | Exploits | Exploits | 1.0000 | tcp | smtp | CON | 8457221 | 42150 | 62 | 252 |
| alert_004 | False Positive | Exploits | Normal | 1.0000 | tcp | http | FIN | 810 | 1090 | 62 | 252 |
| alert_005 | True Positive | Fuzzers | Fuzzers | 1.0000 | tcp | - | FIN | 1442 | 1522 | 254 | 252 |
| alert_006 | False Positive | Fuzzers | Normal | 1.0000 | tcp | - | FIN | 6186 | 556 | 254 | 252 |
| alert_007 | True Positive | DoS | DoS | 1.0000 | tcp | smtp | FIN | 10187247 | 51218 | 62 | 252 |
| alert_008 | False Positive | DoS | Normal | 1.0000 | tcp | http | FIN | 912 | 1050 | 62 | 252 |
| alert_009 | True Positive | Reconnaissance | Reconnaissance | 0.9999 | tcp | http | FIN | 3322 | 168722 | 62 | 252 |
| alert_010 | False Positive | Reconnaissance | Normal | 1.0000 | tcp | http | FIN | 846 | 1088 | 62 | 252 |
| alert_011 | True Positive | Rare Attacks | Analysis | 1.0000 | tcp | http | FIN | 832 | 1282 | 62 | 252 |
| alert_012 | False Positive | Rare Attacks | Normal | 1.0000 | tcp | - | FIN | 2516 | 268 | 254 | 252 |

This layer makes the project more SOC-relevant because it moves beyond global metrics and shows how individual alerts could be explained to an analyst.

The repeated high-confidence false positives suggest that the model may be overconfident and should later be evaluated with probability calibration.

## False-Positive Root-Cause Analysis

A false-positive root-cause analysis was added using local alert explanations.

The analysis compares attack-pushing feature contributions in:

* true positives: real attacks correctly flagged as attacks
* false positives: normal flows incorrectly flagged as attacks

The strongest false-positive attack-pushing features included source jitter (`sjit`), destination TTL (`dttl`), destination jitter (`djit`), state/TTL count behavior (`ct_state_ttl`), source TTL (`sttl`), FIN connection state (`state_FIN`), and recent destination service-port counts (`ct_dst_sport_ltm`).

This suggests that the model sometimes flags normal traffic when timing, TTL, and connection-state patterns resemble attack-like behavior. True positives shared some of these features but also showed stronger packet, byte, and loss-related evidence.

The root-cause analysis is saved in:

```text
report/false_positive_root_cause_analysis.md
```

Figures:

![False Positive Attack-Pushing Features](results/figures/v2_false_positive_top_attack_pushing_features.png)

![False Positive Attack-Pushing Feature Groups](results/figures/v2_false_positive_top_attack_pushing_feature_groups.png)

## ChatGPT-Assisted Analyst Summary Prototype

Because the local OpenAI API run could not complete due to insufficient API quota, a small ChatGPT-assisted prototype report was added manually.

This prototype demonstrates the intended LLM analyst-summary layer using the same structured alert evidence and local explanations used by the API prompt dataset.

Prototype report:

```text
report/chatgpt_assisted_analyst_summary_prototype.md
