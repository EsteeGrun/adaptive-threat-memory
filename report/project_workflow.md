# Project Workflow

## Overview

Adaptive Threat Memory is an end-to-end continual-learning project for cyber threat detection under concept drift.

The project starts with the UNSW-NB15 intrusion detection dataset and transforms it into a sequential task stream. Each task introduces a different attack category while the model is evaluated on its ability to retain knowledge from previous tasks.

## Pipeline

```text
1. Data Loading and Exploration
   - Load UNSW-NB15 training and testing data
   - Inspect label distributions and attack categories

2. Baseline Modeling
   - Train standard binary classifiers
   - Establish initial attack-detection performance

3. Sequential Task Construction
   - Convert attack categories into a continual-learning stream
   - Create both reused-normal and disjoint-normal versions

4. Continual-Learning Experiments
   - Naive Sequential SGD
   - Random Replay
   - Uncertainty Replay
   - Hybrid Replay

5. Operational Evaluation
   - Average forgetting
   - Final Macro F1
   - Attack recall
   - False-positive rate
   - Precision
   - Accuracy

6. Threshold and Memory Analysis
   - Tune hybrid replay decision thresholds
   - Run memory-size ablation for random replay

7. Explainability
   - Extract global coefficient-based feature importance
   - Generate local explanations for selected alerts
   - Analyze false-positive root causes

8. Analyst Summary Layer
   - Generate rule-based SOC-style alert summaries
   - Prepare LLM prompt dataset
   - Add ChatGPT-assisted prototype summaries
   - Keep local OpenAI API generation script ready for future quota-enabled runs
```

## Main Finding

Replay-based continual learning substantially reduces catastrophic forgetting compared with naive sequential learning.

Random Replay produced the strongest practical operating balance in the current experiments. Hybrid Replay achieved strong retention and recall, but required threshold tuning to control false positives.

The explainability and analyst-summary layers show how the model reaches individual alert decisions and why certain normal flows are incorrectly flagged as attacks.
