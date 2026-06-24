# Adaptive Threat Memory: Replay-Based Continual Learning for Intrusion Detection Under Concept Drift

## Abstract

Machine-learning intrusion detection systems are commonly evaluated as static classifiers, yet deployed security environments are sequential and non-stationary: new attack families appear, adversaries adapt, services change, and benign traffic drifts over time. Naive model updates can therefore create a continual-learning failure mode: a detector may adapt to recently observed threats while catastrophically forgetting older attack patterns that remain operationally relevant.

We study intrusion detection as a replay-based continual-learning problem under both attack-family drift and benign-traffic drift. Using UNSW-NB15, we construct a six-task sequential stream in which attack families are introduced over time: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. We further introduce a disjoint-normal setting in which benign traffic is partitioned across tasks, so the negative class changes along with the attack class. This setting makes false-positive behavior part of the continual-learning problem rather than a secondary static-classification metric.

We compare Naive Sequential SGD, Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay using average forgetting, Macro-F1, attack recall, and false-positive rate. Replay substantially reduces forgetting compared with naive sequential updates. Random Replay provides the strongest practical operating balance, reducing average forgetting from 0.1544 to 0.0577 while achieving Macro-F1 0.8587, attack recall 0.8384, and false-positive rate 0.0883. Hybrid Replay achieves strong retention and recall, but requires threshold tuning to control false positives. We also add a local explanation and false-positive root-cause analysis layer, showing that false alarms are repeatedly driven by timing, jitter, TTL, and connection-state features. These results suggest that adaptive intrusion detection should be evaluated as an operational continual-learning problem involving retention, recall, false-positive control, and analyst interpretability.

## 1. Introduction

Intrusion detection systems operate in environments that change over time. New attack families emerge, adversaries modify tactics, network services evolve, infrastructure changes, and benign user behavior shifts. However, many machine-learning intrusion detection studies are still evaluated as static supervised-learning problems: a model is trained once on a fixed dataset and tested on held-out samples drawn from the same benchmark distribution. This setting is useful for controlled comparison, but it does not capture a central operational challenge: security models must continue adapting without losing previously useful threat knowledge.

A straightforward response is to update the detector as new labeled data becomes available. Yet sequential updating can produce catastrophic forgetting, a well-known failure mode in continual learning in which performance on earlier tasks degrades after training on later tasks. In cybersecurity, this failure is especially concerning. An intrusion detector that adapts to a newly observed attack family but forgets older attacks may appear current while silently losing coverage for threats that remain active.

This paper studies intrusion detection as a continual-learning problem under concept drift. We focus on replay-based approaches because replay is simple, practical, and operationally interpretable: the memory buffer directly represents which prior examples are retained to preserve older threat knowledge. Unlike regularization-only methods, replay also allows memory-size analysis, memory-selection comparison, and later inspection of which examples or feature patterns may influence false-positive behavior.

We use the UNSW-NB15 intrusion detection dataset and reorganize its attack categories into a sequential attack-family stream. The detector encounters Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks as separate tasks. Each task is evaluated as binary intrusion detection, but the task sequence models the operational condition that attack families may appear over time rather than all at once.

A key design choice is the disjoint-normal setting. In many simplified continual-learning evaluations, the positive class changes while the negative class remains fixed. This is unrealistic for network security. Benign traffic changes as users, applications, services, and infrastructure evolve. We therefore partition normal traffic across tasks so that each task has a different benign subset. This forces the detector to adapt not only to new attack families but also to shifting normal traffic, making false-positive control a core part of the continual-learning evaluation.

We compare Naive Sequential SGD with Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay. The evaluation emphasizes operational metrics: average forgetting, Macro-F1, attack recall, and false-positive rate. These metrics must be interpreted together. High recall is not sufficient if the detector overwhelms analysts with false alarms; low false-positive rate is not sufficient if the detector misses attacks or forgets older threat families.

Our results show that replay-based methods substantially reduce forgetting compared with naive sequential learning. Random Replay gives the strongest practical operating balance, reducing average forgetting from 0.1544 to 0.0577 while maintaining Macro-F1 0.8587, attack recall 0.8384, and false-positive rate 0.0883. Hybrid Replay achieves strong retention and high recall, but its operating behavior depends strongly on threshold choice. Uncertainty Replay produces the lowest false-positive rate but sacrifices recall and retention.

Finally, we add an analyst-facing explanation layer for the final Random Replay model. Because the model is linear, global coefficients and local feature contributions can be inspected directly. The false-positive analysis shows that normal flows are repeatedly pushed toward Attack by timing, jitter, TTL, and connection-state features, while true positives more often include stronger packet, byte, and loss-related evidence. This connects continual-learning evaluation to security operations: a model that retains old threats must also produce alerts that analysts can interpret and triage.

This paper makes the following contributions:

1. We construct a sequential attack-family continual-learning stream from UNSW-NB15 for adaptive intrusion detection.
2. We introduce a disjoint-normal setting in which benign traffic shifts across tasks, making false-positive behavior part of the continual-learning problem.
3. We compare Naive Sequential SGD, Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay using retention and operational detection metrics.
4. We show that Random Replay provides the strongest practical balance across forgetting, Macro-F1, attack recall, and false-positive rate, while Hybrid Replay requires threshold tuning to control false positives.
5. We add a local explanation and false-positive root-cause analysis layer that identifies recurring feature drivers of false alarms and connects continual-learning behavior to analyst-facing security concerns.

## 2. Related Work

This work connects intrusion detection benchmarks, continual learning, concept drift, and analyst-facing explainability. Our study differs from standard intrusion-detection benchmarking by treating the detector as an adaptive system that must learn over a sequence of changing threat and benign-traffic distributions.

### 2.1 Intrusion Detection Benchmarks

Network intrusion detection has often been evaluated using benchmark datasets. UNSW-NB15 is a widely used intrusion detection dataset [1,2] containing normal traffic and multiple attack categories, including Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, and Worms. It was designed as a more modern alternative to older intrusion-detection benchmarks such as KDD99.

Most uses of UNSW-NB15 treat the dataset as a static supervised-learning benchmark: a model is trained and tested on a fixed distribution. This paper instead reorganizes UNSW-NB15 into a sequential attack-family stream. The goal is not to claim that UNSW-NB15 is a live deployment stream, but to use it as a controlled benchmark for studying continual intrusion detection under constructed attack-family drift and benign-traffic drift.

### 2.2 Continual Learning and Catastrophic Forgetting

Continual learning studies how models can learn from a sequence of tasks without losing performance on earlier tasks. A central challenge is catastrophic forgetting, where learning a new task degrades performance on previous tasks. Elastic Weight Consolidation reduces forgetting by discouraging changes to parameters that are important for previous tasks [3]. Learning without Forgetting preserves previous capabilities through distillation from earlier model outputs [4]. Replay-based approaches instead store or generate examples from previous tasks and mix them with new data during training.

This project focuses on replay because replay is operationally interpretable. A replay buffer represents concrete past examples retained as adaptive threat memory. This makes it possible to study memory size, memory-selection strategy, retention, recall, and false-positive behavior together. More recent work on Nested Learning views machine-learning models as systems of nested, multi-level, or parallel optimization problems, each with its own context flow and update timescale [6]. This perspective is relevant as a future direction because adaptive intrusion detection may ultimately require multi-timescale memory mechanisms beyond fixed replay buffers.

### 2.3 Continual Learning for Intrusion Detection

Continual learning is especially relevant for intrusion detection because both attacker behavior and benign network behavior change over time. Recent work on continual learning for network intrusion detection [5] proposed strategic sample selection and forgetting mechanisms to adapt to concept drift while maintaining a refreshed memory buffer. That line of work is closest to the motivation of this paper because it treats IDS training as an adaptive process rather than a one-time static classification problem.

Our work differs in emphasis. Rather than proposing a complex drift-detection and memory-refresh algorithm, we evaluate simpler replay strategies under a constructed attack-family stream and a disjoint-normal setting. This lets us isolate practical questions: how much replay reduces forgetting, whether uncertainty-based memory improves over random memory, how threshold choice changes recall and false-positive rate, and which feature patterns repeatedly drive false alarms.

### 2.4 Concept Drift in Security

Concept drift occurs when the data distribution changes over time. In cybersecurity, drift can arise from new attack techniques, modified attacker infrastructure, software updates, service changes, user behavior shifts, and evolving benign network activity. Attack drift receives substantial attention, but benign drift is also operationally important. If normal traffic changes, a detector may produce false positives even when attack recall remains high.

This motivates the disjoint-normal setting in this paper. By partitioning normal traffic across tasks, the benchmark forces the detector to adapt to changing benign traffic as well as changing attack families. This makes false-positive rate a first-class continual-learning metric rather than a secondary static-classification statistic.

### 2.5 Explainability and Analyst-Facing Security AI

Operational security systems must support analyst decision-making. Aggregate metrics such as accuracy, F1, and recall do not explain why a model generated an alert or why normal traffic was misclassified as malicious. In a security operations setting, false positives have direct cost because they consume analyst time and can reduce trust in automated detection.

This project uses coefficient-based global feature importance, local alert explanations, and false-positive root-cause analysis. These explanations are model-specific and should not be interpreted as causal proof of malicious behavior. However, they help identify recurring feature patterns that push predictions toward Attack, making it possible to connect continual-learning performance with analyst-facing triage concerns.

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

This section describes the experimental protocol and evaluation metrics used to compare sequential learning methods. The evaluation measures not only final detection performance, but also retention of older threat knowledge and the operational cost of false positives.

### 5.1 Experimental Protocol

For each task in the sequential stream, the data is split into training and testing subsets using a stratified split so that both Normal and Attack labels are represented. The same task order and preprocessing pipeline are used for all methods.

The model is trained sequentially. At training step `t`, the model receives data from task `T_t`. For replay-based methods, training data consists of the current task plus examples stored in replay memory. After each training step, the model is evaluated on every task in the stream. This produces a task-by-task performance matrix used to measure forgetting and final performance.

### 5.2 Replay Memory

Replay-based methods use a fixed-size memory buffer. In the main disjoint-normal experiments, the replay memory size is 6000 examples. Examples are added after each task, with class-balanced sampling used when possible.

We also conduct a Random Replay memory-size ablation using memory sizes of 1000, 3000, 6000, and 10000 examples. Because the six-task setup adds 1000 examples per task, the effective maximum buffer size is 6000 examples; therefore, the 10000-example setting is expected to match the 6000-example setting.

### 5.3 Evaluation Metrics

The main metrics are average forgetting, Macro-F1, attack recall, and false-positive rate. Average forgetting measures how much performance on a task declines after later tasks are learned. For each task, forgetting is the difference between the best Macro-F1 achieved during training and the final Macro-F1 after the last task.

```text
forgetting_i = best_macro_f1_i - final_macro_f1_i
average_forgetting = mean(forgetting_i)
```

Macro-F1 is used as the primary final performance metric because it balances performance across Normal and Attack classes. This is important for intrusion detection because accuracy alone can be misleading when classes are imbalanced.

Attack recall measures the proportion of actual attack examples correctly classified as Attack.

```text
attack_recall = true_positives / (true_positives + false_negatives)
```

False-positive rate measures the proportion of normal examples incorrectly classified as Attack.

```text
false_positive_rate = false_positives / (false_positives + true_negatives)
```

Precision and accuracy are also reported as supporting metrics, but the main analysis emphasizes forgetting, Macro-F1, attack recall, and false-positive rate.

### 5.4 Operating-Point Evaluation

For Hybrid Replay, we also evaluate different decision thresholds. Lower thresholds tend to increase attack recall but produce more false positives, while higher thresholds reduce false positives but may miss more attacks. This operating-point analysis is important because intrusion detection systems must balance threat detection against analyst workload.


## 6. Results

This section reports the main results for the disjoint-normal task stream. We focus on four questions: whether replay reduces forgetting, which method provides the best final operating balance, how threshold tuning changes Hybrid Replay, and how memory size affects Random Replay.

### 6.1 Replay Reduces Forgetting

Naive Sequential SGD suffered the highest average forgetting in the disjoint-normal setting. This confirms that simple sequential updating is not sufficient for adaptive intrusion detection. When the model is trained only on the current task, it loses performance on earlier attack families after later tasks are learned.

Replay-based methods substantially reduced forgetting. Random Replay reduced average forgetting from `0.1544` for Naive Sequential SGD to `0.0577`. Uncertainty Replay also reduced forgetting relative to Naive Sequential SGD, but it did not match Random Replay. Hybrid Replay achieved the lowest average forgetting, with an average forgetting value of `0.0550`.

![Average Forgetting by Method](figures/v2_average_forgetting_by_method.png)

These results support the main continual-learning claim of the project: replay memory helps preserve older threat knowledge when new attack families are introduced sequentially.

### 6.2 Final Macro-F1 Performance

Final Macro-F1 measures balanced final detection performance across Normal and Attack classes after the full task sequence has been learned. Random Replay achieved the strongest final Macro-F1 among the default operating points, with an average Macro-F1 of `0.8587`. Hybrid Replay at threshold `0.75` achieved a slightly higher Macro-F1 of `0.8609`, but this came with a substantially higher false-positive rate.

Naive Sequential SGD achieved the weakest final Macro-F1, with a value of `0.7645`, indicating that forgetting and unstable adaptation reduced balanced performance. Uncertainty Replay achieved `0.8195`, which improved over Naive Sequential but underperformed Random Replay.

![Average Final Macro-F1 by Method](figures/v2_average_final_macro_f1_by_method.png)

The key result is that the simplest replay method, Random Replay, produced the most practical balance between retention and final balanced detection performance.

### 6.3 Operating-Point Comparison

Table 2 compares the final operating points across methods. The table includes average forgetting, Macro-F1, attack recall, and false-positive rate.

| Operating Point              | Avg Forgetting | Avg Macro-F1 | Avg Attack Recall | Avg False-Positive Rate |
| ---------------------------- | -------------: | -----------: | ----------------: | ----------------------: |
| Naive Sequential             |         0.1544 |       0.7645 |            0.7519 |                  0.1256 |
| Uncertainty Replay           |         0.0906 |       0.8195 |            0.7408 |                  0.0415 |
| Random Replay                |         0.0577 |       0.8587 |            0.8384 |                  0.0883 |
| Hybrid Replay threshold 0.85 |         0.0550 |       0.8460 |            0.8197 |                  0.0914 |
| Hybrid Replay threshold 0.75 |         0.0550 |       0.8609 |            0.9030 |                  0.1619 |

Random Replay provided the best operational balance. It achieved low forgetting, high Macro-F1, strong attack recall, and a false-positive rate below `0.10`. Hybrid Replay at threshold `0.85` achieved slightly lower forgetting than Random Replay but had slightly lower Macro-F1 and a slightly higher false-positive rate. Hybrid Replay at threshold `0.75` achieved the highest Macro-F1 and higher recall, but its false-positive rate increased to `0.1619`, which may be too costly for analyst workload.

Uncertainty Replay had the lowest false-positive rate, `0.0415`, but this came with lower attack recall, `0.7408`, and higher forgetting than Random Replay. This shows that reducing false positives alone is not sufficient: the detector must also retain older attack knowledge and maintain useful recall.

### 6.4 Recall and False-Positive Tradeoff

The operating-point analysis shows that replay strategy and decision threshold jointly determine deployment behavior. A method with strong retention may still be operationally weak if it produces too many false alarms. This was most visible for Hybrid Replay. At lower thresholds, Hybrid Replay produced high recall but excessive false positives. Raising the threshold reduced false-positive burden while preserving reasonable recall.

![Operating Point Tradeoff](figures/v2_final_operating_point_tradeoff.png)

This result is important for intrusion detection because SOC teams do not evaluate models only by recall. A detector that flags too much benign traffic can overwhelm analysts and reduce trust. The best operating point must balance retained threat knowledge, attack detection, and false-positive control.

### 6.5 Memory-Size Ablation

A memory-size ablation was conducted for Random Replay using memory sizes of `1000`, `3000`, `6000`, and `10000` examples. The results show that memory size affects both forgetting and operational performance.

The `1000`-example memory produced higher average forgetting and a higher false-positive rate. The `3000`-example memory reduced the false-positive rate but also reduced attack recall. The `6000`-example memory achieved the best overall balance, with average forgetting `0.0577`, Macro-F1 `0.8587`, attack recall `0.8384`, and false-positive rate `0.0883`.

The `10000`-example condition matched the `6000`-example condition because the current six-task setup adds `1000` examples per task. Therefore, the replay buffer reaches an effective maximum of `6000` examples in this experiment.

![Random Replay Memory Size vs Forgetting](figures/v2_random_replay_memory_size_vs_forgetting.png)

This ablation supports the replay-memory argument: memory size matters, but its effect depends on the task sequence and the memory-update policy.

### 6.6 Summary of Findings

The main results are:

1. Naive Sequential SGD suffers the most forgetting and has the weakest final Macro-F1.
2. Replay-based methods substantially reduce forgetting.
3. Random Replay provides the best practical operating balance across forgetting, Macro-F1, recall, and false-positive rate.
4. Hybrid Replay can improve retention and recall, but requires threshold tuning to control false positives.
5. Uncertainty Replay reduces false positives but sacrifices recall and retention.
6. Memory-size ablation shows that replay performance improves as the buffer grows to the effective 6000-example maximum.

Overall, the results show that continual intrusion detection should be evaluated as an operational tradeoff, not only as a static classification task. The best method is not simply the one with the highest recall or lowest forgetting; it is the method that learns new threats, retains old ones, and controls false positives under changing benign traffic.

## 7. Explainability and False-Positive Root-Cause Analysis

Aggregate metrics show whether a model performs well, but operational intrusion detection also requires understanding why alerts occur and why benign traffic is misclassified as malicious. To address this, we add an explainability and error-analysis layer for the final Random Replay model.

### 7.1 Global and Local Explanations

Because the Random Replay detector is a linear SGD model, its learned coefficients can be inspected directly. Positive coefficients push predictions toward the Attack class, while negative coefficients push predictions toward the Normal class. The strongest attack-pushing features include TTL, service, state, packet-count, byte-count, jitter, loss, and connection-count features.

![False Positive Attack-Pushing Features](figures/v2_false_positive_top_attack_pushing_features.png)

Global coefficients show which features the model weights strongly overall, but they do not explain individual alerts. For local explanations, we compute each feature’s contribution as:

```text
local contribution = transformed feature value × model coefficient
```

Positive local contributions push a flow toward Attack, while negative contributions push it toward Normal. We generated local explanations for selected high-confidence alerts, including one true positive and one false positive from each task.

### 7.2 False-Positive Root-Cause Analysis

The false-positive analysis showed that false alarms were not random. Normal flows were repeatedly pushed toward Attack by timing, jitter, TTL, and connection-state features.

The strongest attack-pushing features in false positives were:

| Feature            | Interpretation                                                                   |
| ------------------ | -------------------------------------------------------------------------------- |
| `sjit`             | Source jitter contributed strongly to false-positive attack predictions.         |
| `dttl`             | Destination TTL repeatedly pushed flows toward Attack.                           |
| `djit`             | Destination jitter contributed to false-positive predictions.                    |
| `ct_state_ttl`     | State/TTL count behavior pushed false positives toward Attack.                   |
| `sttl`             | Source TTL contributed to false-positive predictions.                            |
| `state_FIN`        | FIN connection state appeared repeatedly in false-positive explanations.         |
| `ct_dst_sport_ltm` | Recent destination service-port count contributed to false-positive predictions. |


True positives shared some of these signals, especially TTL and connection-state features. However, true positives more often included stronger packet, byte, and loss-related evidence such as `sbytes`, `sloss`, `dpkts`, and `dloss`. This suggests a useful triage distinction: false positives are often driven by timing and state-like behavior, while true positives contain stronger traffic-volume or loss evidence.

### 7.3 Analyst-Facing Implication

The project also includes a prototype analyst-summary layer that converts local explanations into SOC-style summaries. These summaries report the alert ID, task, attack score, top attack-pushing features, top normal-pushing features, and a recommended analyst action. The summaries describe model evidence, not confirmed malicious behavior.

The explainability results show that replay-based continual learning should not be evaluated only with aggregate metrics. A model can achieve strong Macro-F1 and recall while still producing systematic false positives. By identifying which features repeatedly drive false alarms, we can better understand analyst workload and identify opportunities for threshold tuning, calibration, and improved memory selection.


## 8. Limitations and Future Work

This study has several limitations.

First, UNSW-NB15 is a static benchmark dataset rather than a live SOC data stream. The sequential task stream is constructed from attack categories rather than observed chronological deployment data. This makes the benchmark useful for controlled continual-learning evaluation, but it does not fully capture the complexity of real-world network drift.

Second, the task ordering is manually designed. Different attack-family orderings may produce different forgetting behavior. Future work should evaluate multiple task orderings and, where possible, use timestamped intrusion data to construct more realistic temporal streams.

Third, rare attacks are underrepresented. The final task combines Analysis, Backdoor, Shellcode, and Worms into a rare-attack group, but these categories have fewer examples than larger attack families such as Generic or Exploits. This may make rare-attack performance less stable.

Fourth, the current models are linear SGD classifiers. This choice supports efficient incremental updates and coefficient-based explainability, but it does not capture the full range of nonlinear models used in modern intrusion detection. Future work should compare replay-based online learning with neural models, tree-based models, and calibrated ensembles. A natural future direction is to move beyond fixed replay buffers and linear online models toward architectures with explicit multi-timescale memory, such as Nested Learning-style systems [6], which may better support continual adaptation under both attack drift and benign drift.

Fifth, this study focuses on replay-based continual learning. Additional continual-learning baselines such as Elastic Weight Consolidation, Learning without Forgetting, or other regularization-based approaches would strengthen the comparison.

Sixth, replay memory may raise operational constraints. In some environments, storing historical traffic examples may create privacy, compliance, or storage concerns. Future work should study compressed memory, prototype memory, privacy-preserving replay, and feature-level replay.

Finally, the analyst-summary layer is currently a prototype. Rule-based summaries and ChatGPT-assisted examples demonstrate the intended SOC-facing direction, but the main contribution of this paper is the continual-learning evaluation and false-positive root-cause analysis. Future work should evaluate LLM-generated analyst summaries systematically for faithfulness, hallucination risk, and analyst usefulness.

Despite these limitations, the results show that replay-based continual learning is a promising approach for adaptive intrusion detection, especially when evaluated with forgetting, recall, false-positive rate, and interpretability together

## 9. Conclusion

This paper studied intrusion detection as a continual-learning problem under concept drift. Instead of treating UNSW-NB15 as a static classification benchmark, we reorganized its attack categories into a sequential threat stream and evaluated whether models could learn new attack families while retaining older threat knowledge. We further introduced a disjoint-normal setting in which benign traffic changes across tasks, making the evaluation more realistic than a fixed-normal benchmark.

The results show that naive sequential updating suffers from substantial catastrophic forgetting. Replay-based methods reduce forgetting and improve final detection performance. Among the methods evaluated, Random Replay produced the strongest practical operating balance, combining low forgetting, high Macro-F1, strong attack recall, and a false-positive rate below 0.10. Hybrid Replay achieved slightly lower forgetting and higher recall, but required threshold tuning to control false positives. Uncertainty Replay achieved the lowest false-positive rate, but sacrificed recall and retention.

The explainability and false-positive analysis further showed that aggregate metrics alone are not enough for adaptive intrusion detection. False positives were repeatedly driven by timing, jitter, TTL, and connection-state features, while true positives often included stronger packet, byte, and loss-related evidence. This suggests that continual intrusion detectors should be evaluated not only by retention and recall, but also by false-positive behavior and analyst interpretability.

Overall, Adaptive Threat Memory frames cyber threat detection as an operational continual-learning problem. A useful adaptive detector must learn new threats, retain older ones, control false positives, and provide explanations that support analyst review.

## References

[1] N. Moustafa and J. Slay, “UNSW-NB15: A comprehensive data set for network intrusion detection systems,” 2015 Military Communications and Information Systems Conference, IEEE, 2015.

[2] N. Moustafa and J. Slay, “The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 dataset and the comparison with the KDD99 dataset,” Information Security Journal: A Global Perspective, 2016.

[3] J. Kirkpatrick et al., “Overcoming catastrophic forgetting in neural networks,” Proceedings of the National Academy of Sciences, 2017.

[4] Z. Li and D. Hoiem, “Learning without Forgetting,” IEEE Transactions on Pattern Analysis and Machine Intelligence, 2018.

[5] X. Zhang, R. Zhao, Z. Jiang, H. Chen, Y. Ding, E. C. H. Ngai, and S.-H. Yang, “Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection,” IEEE INFOCOM, 2025.

[6] A. Behrouz, M. Razaviyayn, P. Zhong, and V. Mirrokni, “Nested Learning: The Illusion of Deep Learning Architectures,” Advances in Neural Information Processing Systems, 2025.
