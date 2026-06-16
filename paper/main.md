# Adaptive Threat Memory: Replay-Based Continual Learning for Intrusion Detection Under Concept Drift

## Abstract

Cyber threat detection models must adapt as new attack patterns emerge, but naive sequential updates can cause catastrophic forgetting of previously learned threats. This paper studies intrusion detection as a continual-learning problem under concept drift. Using the UNSW-NB15 dataset, we construct a sequential task stream in which attack families are introduced over time: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. We further introduce a disjoint-normal setting in which benign traffic is partitioned across tasks, simulating drift in both attack and normal traffic.

We compare naive sequential SGD, random replay, uncertainty replay, hybrid replay, and threshold-tuned hybrid replay. Results show that replay-based methods substantially reduce forgetting compared with naive sequential learning. Random replay provides the strongest practical operating balance across average forgetting, Macro-F1, attack recall, and false-positive rate. Hybrid replay improves retention and recall but requires threshold tuning to control false positives. We also add an explainability layer using global feature coefficients, local alert explanations, and false-positive root-cause analysis. The analysis shows that false positives are repeatedly driven by timing, jitter, TTL, and connection-state features, while true positives often include stronger packet, byte, and loss-related evidence. These results frame adaptive intrusion detection as an operational continual-learning problem involving retention, recall, false-positive control, and analyst interpretability.

## 1. Introduction

[Write motivation: threat drift, benign drift, catastrophic forgetting, SOC false-positive burden.]

## 2. Related Work

[Cover intrusion detection datasets, continual learning, replay memory, concept drift, explainable/security AI.]

## 3. Problem Setup and Task Stream

## 3. Problem Setup and Task Stream

This section defines the intrusion-detection setting, the sequential attack-family stream, and the disjoint-normal task construction used to evaluate continual learning under concept drift.

### 3.1 Dataset

We use the UNSW-NB15 intrusion detection dataset as the experimental basis for this study. The dataset contains network-flow records labeled as either normal traffic or attack traffic. Attack records are further categorized into multiple attack families, including Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, and Worms.

Rather than treating UNSW-NB15 as a single static train-test classification benchmark, we reorganize the dataset into a sequential learning problem. This allows us to study whether an intrusion detection model can learn new attack families over time while retaining performance on previously learned threats.

The prediction task is binary intrusion detection. For each task, the model predicts whether a flow is Normal or Attack. The attack category is used to construct the task stream, but the classifier is evaluated as a binary detector.

### 3.2 Sequential Attack-Family Stream

To simulate evolving threat exposure, we construct a six-task sequence in which attack families are introduced over time. Each task contains normal traffic and one attack group:

| Task | Binary Task              | Attack Category                      |
| ---: | ------------------------ | ------------------------------------ |
|    1 | Normal vs Generic        | Generic                              |
|    2 | Normal vs Exploits       | Exploits                             |
|    3 | Normal vs Fuzzers        | Fuzzers                              |
|    4 | Normal vs DoS            | DoS                                  |
|    5 | Normal vs Reconnaissance | Reconnaissance                       |
|    6 | Normal vs Rare Attacks   | Analysis, Backdoor, Shellcode, Worms |

This task stream models a setting in which a detector encounters new attack families sequentially. After training on each new task, the model is evaluated not only on the current task but also on previous tasks. This allows us to measure catastrophic forgetting: the loss of performance on older attack categories after learning newer ones.

### 3.3 Disjoint-Normal Setting

A key design choice in this project is the use of a disjoint-normal task stream. In many simplified continual-learning benchmarks, only the positive class changes across tasks while the negative or normal class remains fixed. This is unrealistic for cyber defense. In real networks, benign traffic also changes over time due to shifts in user behavior, services, software, infrastructure, and background network activity.

To better approximate this condition, we partition normal traffic into disjoint subsets across tasks. Each task receives its own normal-traffic subset along with its corresponding attack category. Thus, both attack traffic and benign traffic shift across the task sequence.

This setting is more challenging than reusing the same normal examples in every task. The model must learn new attack families while also adapting to changes in the normal class. This makes false-positive control more meaningful, because the model is evaluated under changing benign distributions rather than a fixed normal background.

### 3.4 Continual-Learning Objective

Let the task stream be represented as a sequence of tasks:

```text
T1, T2, ..., T6
```

At each training step, the model receives data from the current task. In the naive sequential setting, the model updates only on the current task. In replay-based settings, the model updates on the current task plus a memory buffer containing selected examples from previous tasks.

After training on task `t`, the model is evaluated on all tasks in the sequence. This produces a task-by-task performance matrix that shows how performance changes as new tasks are learned.

The goal is to learn new attack categories while preserving performance on older ones. A successful continual intrusion detector should therefore satisfy three conditions:

1. maintain high detection performance on the current attack family;
2. retain performance on previously learned attack families;
3. control false positives on shifting benign traffic.

This framing turns intrusion detection from a static classification problem into an operational continual-learning problem. The central challenge is not only whether the model can detect attacks, but whether it can continue learning under concept drift without forgetting older threats or overwhelming analysts with false alarms.

## 4. Methods

We compare five sequential learning strategies for binary intrusion detection under the task stream defined in Section 3: naive sequential SGD, random replay, uncertainty replay, hybrid replay, and threshold-tuned hybrid replay. All methods use the same feature preprocessing, task ordering, and evaluation protocol so that differences in performance can be attributed to the continual-learning strategy rather than to changes in data processing.

The classifier is an incremental linear model trained with stochastic gradient descent. This choice supports efficient task-by-task updates and allows coefficient-based explanations in later analysis. Categorical network-flow features are one-hot encoded, numeric features are scaled, and the model is updated sequentially as each new task becomes available.

### 4.1 Naive Sequential SGD

Naive sequential SGD is the simplest continual-learning baseline. At each training step, the model is updated only on the current task. It does not retain examples from previous tasks and does not include an explicit forgetting-prevention mechanism.

This method represents a straightforward sequential retraining strategy. If the model learns task `T_t`, it updates its parameters using only data from `T_t`. After the update, the model is evaluated on all tasks, including those seen earlier.

The purpose of this baseline is to measure catastrophic forgetting. If performance on earlier tasks drops after later tasks are learned, then naive sequential learning is failing to retain older threat knowledge.

### 4.2 Random Replay

Random replay adds a memory buffer containing examples from previous tasks. At each training step, the model is trained on the current task plus randomly selected memory examples from earlier tasks.

The memory buffer is class-balanced when examples are added, so both normal and attack examples are represented. This helps prevent the replay memory from being dominated by one class. After each task, a fixed number of examples is added to memory. If the memory exceeds the maximum size, examples are randomly removed to keep the buffer within the memory budget.

Random replay tests whether a simple memory strategy is sufficient to reduce forgetting in sequential intrusion detection. It is intentionally simple and serves as a strong practical baseline.

### 4.3 Uncertainty Replay

Uncertainty replay also uses a memory buffer, but it selects examples based on model uncertainty. The motivation is that examples near the decision boundary may be especially useful for preserving classification behavior across tasks.

For binary attack detection, uncertainty is estimated from the model’s predicted attack probability. Examples with predicted probabilities closest to 0.5 are treated as the most uncertain. These examples are added to the replay memory because they represent cases where the model has the least confident decision boundary.

This strategy tests whether replaying difficult or boundary-like examples improves retention or false-positive behavior compared with random replay.

### 4.4 Hybrid Replay

Hybrid replay combines random replay and uncertainty replay. The memory buffer is populated using both randomly selected examples and uncertain examples. The random component provides broad task coverage, while the uncertainty component emphasizes difficult boundary cases.

This method is designed to balance two goals. Random replay helps preserve broad information from previous tasks, while uncertainty replay helps preserve decision-boundary examples that may be important for distinguishing attack-like normal traffic from true attacks.

Hybrid replay is expected to improve retention and recall, but it may also increase false positives if the model becomes more sensitive to attack-like patterns.

### 4.5 Threshold-Tuned Hybrid Replay

The default decision threshold for binary classification is 0.50. However, in intrusion detection, this threshold may not be operationally optimal. A lower threshold can increase attack recall but may also increase false positives. A higher threshold can reduce false positives but may miss more attacks.

To study this tradeoff, we evaluate Hybrid Replay under multiple decision thresholds. Instead of changing the trained model, threshold tuning changes only the operating point used to convert attack probabilities into binary predictions.

This allows us to evaluate whether Hybrid Replay can retain its benefits while reducing false-positive burden. The threshold-tuned analysis is especially important for SOC deployment, where a model with high recall may still be impractical if it generates too many false alarms.

### 4.6 Method Comparison

The five methods represent different levels of continual-learning support:

| Method                        | Replay Memory | Selection Strategy                        | Threshold Tuning | Purpose                                 |
| ----------------------------- | ------------- | ----------------------------------------- | ---------------- | --------------------------------------- |
| Naive Sequential SGD          | No            | None                                      | No               | Measures catastrophic forgetting        |
| Random Replay                 | Yes           | Random class-balanced memory              | No               | Tests simple replay retention           |
| Uncertainty Replay            | Yes           | Uncertain examples near decision boundary | No               | Tests boundary-focused replay           |
| Hybrid Replay                 | Yes           | Random plus uncertainty-selected memory   | No               | Combines coverage and boundary examples |
| Threshold-Tuned Hybrid Replay | Yes           | Hybrid memory                             | Yes              | Studies recall/FPR operating tradeoff   |

Together, these methods allow us to evaluate whether replay reduces forgetting, whether memory-selection strategy matters, and how threshold choice changes the operational tradeoff between attack recall and false-positive rate.


## 5. Experimental Design and Metrics

[Define train/test procedure, memory size, average forgetting, Macro-F1, attack recall, FPR, precision.]

## 6. Results

[Main method comparison, task-by-task forgetting, operating-point analysis, memory-size ablation.]

## 7. Explainability and False-Positive Root-Cause Analysis

[Global coefficients, local alert explanations, false-positive features, SOC interpretation.]

## 8. Limitations and Future Work

[Static dataset, constructed task order, linear model, no EWC/LwF yet, LLM summaries prototype only.]

## 9. Conclusion

[Replay helps. Random replay best balance. Hybrid needs threshold tuning. Explainability identifies false-positive patterns.]
