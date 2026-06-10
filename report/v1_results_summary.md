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
# Version 1 Results Summary

## Project

Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift

## Research Question

How can continual-learning methods help cyber threat detection models adapt to evolving attack patterns while minimizing catastrophic forgetting, controlling false positives, and maintaining useful detection performance?

## Dataset

This project uses the UNSW-NB15 intrusion detection dataset.

The data was organized into six sequential binary classification tasks based on attack category:

1. Normal vs Generic
2. Normal vs Exploits
3. Normal vs Fuzzers
4. Normal vs DoS
5. Normal vs Reconnaissance
6. Normal vs Rare Attacks: Analysis, Backdoor, Shellcode, Worms

## Methods Compared

Three incremental learning methods were compared:

1. Naive Sequential SGD
2. Random Replay SGD
3. Uncertainty Replay SGD

## Results

| Method             | Avg Forgetting | Avg Final Macro F1 | Avg Attack Recall | Avg False Positive Rate |
| ------------------ | -------------: | -----------------: | ----------------: | ----------------------: |
| Naive Sequential   |         0.1534 |             0.7551 |            0.6840 |                  0.0827 |
| Random Replay      |         0.0595 |             0.8192 |            0.6602 |                  0.0329 |
| Uncertainty Replay |         0.0726 |             0.8119 |            0.7632 |                  0.0748 |

## Main Findings

Naive sequential training suffered substantial catastrophic forgetting.

Random replay achieved the lowest average forgetting, highest average final Macro F1, and lowest false-positive rate.

Uncertainty replay achieved the highest average attack recall, but it also produced a higher false-positive rate than random replay.

## Interpretation

Random replay provided the best overall operational balance between retention, classification quality, and false-positive control.

Uncertainty replay appears more aggressive: it detects more attacks on average, but at the cost of more false alarms.

## Limitations of Version 1

This first version reuses the same normal examples across all six tasks. This is useful for an initial prototype, but it is not fully realistic because normal traffic should also shift over time.

The next version will create disjoint normal chunks so that each task has different normal examples.
