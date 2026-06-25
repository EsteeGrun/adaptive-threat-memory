# Adaptive Threat Memory: Replay-Based Continual Learning for Intrusion Detection Under Concept Drift

## Abstract

Machine-learning intrusion detection systems are commonly evaluated as static classifiers, yet deployed security environments are sequential and non-stationary: new attack families appear, adversaries adapt, services change, and benign traffic drifts over time. Naive model updates can therefore create a continual-learning failure mode: a detector may adapt to recently observed threats while catastrophically forgetting older attack patterns that remain operationally relevant.

We study intrusion detection as a replay-based continual-learning problem under both attack-family drift and benign-traffic drift. Using UNSW-NB15, we construct a six-task sequential stream in which attack families are introduced over time: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. We further introduce a disjoint-normal setting in which benign traffic is partitioned across tasks, so the negative class changes along with the attack class. This setting makes false-positive behavior part of the continual-learning problem rather than a secondary static-classification metric.

We compare Naive Sequential SGD, Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay using average forgetting, Macro-F1, attack recall, and false-positive rate. Replay substantially reduces forgetting compared with naive sequential updates. Random Replay provides the strongest practical operating balance, reducing average forgetting from 0.1544 to 0.0577 while achieving Macro-F1 0.8587, attack recall 0.8384, and false-positive rate 0.0883. Hybrid Replay achieves strong retention and recall, but requires threshold tuning to control false positives. We also add a local explanation and false-positive root-cause analysis layer, showing that false alarms are repeatedly driven by timing, jitter, TTL, and connection-state features. These results suggest that adaptive intrusion detection should be evaluated as an operational continual-learning problem involving retention, recall, false-positive control, and analyst interpretability.

## 1. Introduction

Intrusion detection systems operate in environments that change over time. New attack families emerge, adversaries modify tactics, network services evolve, infrastructure changes, and benign user behavior shifts. However, many machine-learning intrusion detection studies are still evaluated as static supervised-learning problems: a model is trained once on a fixed dataset and tested on held-out samples drawn from the same benchmark distribution. This setting is useful for controlled comparison, but it does not capture a central operational challenge: security models must continue adapting without losing previously useful threat knowledge.

A straightforward response is to update the detector as new labeled data becomes available. Yet sequential updating can produce catastrophic forgetting, a well-known failure mode in continual learning in which performance on earlier tasks degrades after training on later tasks. In cybersecurity, this failure is especially concerning. An intrusion detector that adapts to a newly observed attack family but forgets older attacks may appear current while silently losing coverage for threats that remain active.

This paper studies intrusion detection as a continual-learning problem under concept drift. We focus on replay-based approaches because replay is simple, practical, and operationally interpretable: the memory buffer directly represents which prior examples are retained to preserve older threat knowledge. Unlike regularization-only methods, replay also allows memory-size analysis, memory-selection comparison, and later inspection of which examples or feature patterns may influence false-positive behavior.

This paper focuses on the replay-memory component of a broader Adaptive Threat Memory research agenda. In that broader framing, adaptive cybersecurity agents require governed memory mechanisms that decide when to update, replay, retrieve, freeze, or request human review under drift. The present study isolates one core empirical question within that agenda: whether replay-based memory can reduce catastrophic forgetting in intrusion detection while preserving operationally useful recall and false-positive behavior.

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

We formulate adaptive intrusion detection as a sequential binary classification problem. At each task, the model observes a new attack family together with a task-specific subset of benign traffic. The detector must learn the current task while preserving performance on previously observed attack families.

### 3.1 Dataset and Labeling

We use UNSW-NB15 as the experimental basis for this study. The dataset contains network-flow records labeled as Normal or Attack, with attack records further assigned to attack families such as Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, and Worms.

The prediction problem is binary intrusion detection. For every task, the classifier predicts whether a flow is Normal or Attack. Attack-family labels are not used as multiclass targets; instead, they define the order in which attack groups appear in the continual-learning stream.

### 3.2 Sequential Attack-Family Stream

We construct a six-task stream in which attack families are introduced sequentially. This simulates a setting where a detector encounters new threat categories over time rather than receiving all attack families during initial training.

| Task | Binary Task | Attack Group |
|---:|---|---|
| 1 | Normal vs Attack | Generic |
| 2 | Normal vs Attack | Exploits |
| 3 | Normal vs Attack | Fuzzers |
| 4 | Normal vs Attack | DoS |
| 5 | Normal vs Attack | Reconnaissance |
| 6 | Normal vs Attack | Rare attacks: Analysis, Backdoor, Shellcode, Worms |

After training on task t, the model is evaluated on all tasks seen so far and, for final evaluation, on the full set of task-specific test splits. This produces a task-by-task performance matrix that makes forgetting visible: if performance on an earlier attack group declines after later training, the model has lost prior threat knowledge.

### 3.3 Disjoint-Normal Drift

A key feature of our setup is the disjoint-normal condition. In many simplified continual-learning experiments, the positive class changes across tasks while the negative class remains fixed. For intrusion detection, this assumption is unrealistic. Benign traffic changes as services, user behavior, software, and infrastructure evolve.

To model benign drift, we partition normal traffic into disjoint subsets and assign a different normal subset to each task. Thus, each task contains both a new attack group and a different benign background. The detector must therefore adapt to two changes at once: attack-family drift and normal-traffic drift.

This design makes false-positive behavior central to the evaluation. If normal traffic shifts across tasks, a detector may preserve attack recall but still become operationally costly by misclassifying new benign behavior as malicious.

### 3.4 Continual-Learning Objective

Let the task sequence be T1, T2, ..., T6. At training step t, the model receives labeled training examples from task Tt. In the naive sequential setting, the model updates only on the current task. In replay-based settings, the model updates on the current task plus examples stored from previous tasks.

The objective is not only to maximize final classification performance. A useful adaptive detector should satisfy four operational goals:

1. learn the current attack family;
2. retain performance on earlier attack families;
3. adapt to changing benign traffic;
4. control false positives so alerts remain usable for analysts.

This framing treats intrusion detection as an operational continual-learning problem rather than a static benchmark classification task.


## 4. Methods

We compare five sequential learning strategies under the task stream defined in Section 3. All methods use the same feature preprocessing, model family, task order, and evaluation protocol. The methods differ only in how they handle prior-task information during sequential updates.

### 4.1 Model and Preprocessing

The detector is an incremental linear classifier trained with stochastic gradient descent. We use a linear model because it supports efficient task-by-task updates and enables coefficient-based explanation of global and local predictions. Categorical network-flow features are one-hot encoded, and numeric features are scaled before training. The model outputs an attack score that is converted into a binary Normal/Attack prediction using a decision threshold.

This model choice is intentionally simple. The goal is not to maximize static benchmark performance with a large nonlinear model, but to study how replay strategies affect forgetting, recall, false positives, and interpretability in a controlled continual-learning setting.

### 4.2 Naive Sequential SGD

Naive Sequential SGD is the baseline continual-learning method. At task t, the model is updated only on examples from the current task Tt. No examples from earlier tasks are stored or replayed.

This baseline measures catastrophic forgetting. If performance on earlier attack families declines after later training, then sequential updating alone is insufficient for adaptive intrusion detection.

### 4.3 Random Replay

Random Replay maintains a memory buffer of examples from previous tasks. During training on a new task, the model is updated using current-task examples mixed with randomly sampled memory examples. Examples are added to memory after each task using class-balanced sampling when possible, so that both Normal and Attack examples are represented.

Random Replay tests whether a simple, low-complexity replay buffer is sufficient to preserve older threat knowledge. It is also operationally interpretable: retained memory examples correspond directly to past traffic samples used to stabilize future updates.

### 4.4 Uncertainty Replay

Uncertainty Replay selects memory examples near the current decision boundary. For binary detection, uncertainty is estimated using the predicted attack probability. Examples with scores closest to 0.5 are treated as the most uncertain and are prioritized for memory.

The motivation is that boundary examples may be especially useful for preserving the distinction between attack-like benign traffic and true attacks. However, uncertainty-focused memory may underrepresent the broader task distribution if it stores too many borderline examples and too few typical examples.

### 4.5 Hybrid Replay

Hybrid Replay combines Random Replay and Uncertainty Replay. The random component preserves broad coverage of previous tasks, while the uncertainty component emphasizes difficult examples near the decision boundary.

This method tests whether combining broad coverage with boundary-focused memory improves retention or recall. We expect Hybrid Replay to help preserve difficult distinctions, but it may also increase false positives if the detector becomes overly sensitive to attack-like benign patterns.

### 4.6 Threshold-Tuned Hybrid Replay

The default binary decision threshold is 0.50. In intrusion detection, this threshold may not be operationally appropriate. Lower thresholds can increase attack recall but also increase false positives; higher thresholds can reduce false positives but may miss attacks.

Threshold-Tuned Hybrid Replay keeps the trained Hybrid Replay model fixed and changes only the decision threshold used at evaluation time. This isolates the effect of operating-point selection from the effect of training. The threshold analysis is important because security operations teams must balance detection coverage against analyst workload.


## 5. Experimental Design and Metrics

This section describes the evaluation protocol, replay-memory configuration, and metrics used to compare sequential learning methods. The goal is to evaluate both continual-learning behavior and operational intrusion-detection behavior.

### 5.1 Experimental Protocol

For each task in the sequence, the data is split into training and testing subsets using stratified sampling so that both Normal and Attack labels are represented. The same task order, preprocessing pipeline, and evaluation procedure are used for all methods.

Training proceeds sequentially. At step t, the model is updated using task Tt. For replay-based methods, the training batch also includes examples sampled from the replay memory. After each training step, the model is evaluated on every task-specific test set. This produces a performance matrix showing how each task's performance changes as later tasks are learned.

This protocol allows us to measure three behaviors simultaneously: current-task learning, retention of earlier attack families, and false-positive behavior under shifting benign traffic.

### 5.2 Replay Memory Configuration

Replay-based methods use a fixed-size memory buffer. In the main disjoint-normal experiments, the memory budget is 6000 examples. Examples are added to memory after each task, using class-balanced sampling when possible so that Normal and Attack examples are both represented.

Random Replay samples retained examples uniformly from memory. Uncertainty Replay prioritizes examples with predicted attack probabilities closest to 0.5. Hybrid Replay combines random and uncertainty-based memory selection.

We also evaluate Random Replay under memory sizes of 1000, 3000, 6000, and 10000 examples. Because the six-task setup adds up to 1000 examples per task, the effective maximum buffer size is 6000 examples; therefore, the 10000-example condition is expected to match the 6000-example condition.

### 5.3 Forgetting Metric

Forgetting measures how much performance on an earlier task declines after later tasks are learned. For each task i, we compute the difference between the best Macro-F1 achieved on that task during sequential training and the final Macro-F1 after the last task.

forgetting_i = best_macro_f1_i - final_macro_f1_i

average_forgetting = mean(forgetting_i)

Lower average forgetting indicates better retention of prior attack-family knowledge.

### 5.4 Detection Metrics

We report Macro-F1, attack recall, false-positive rate, precision, and accuracy. The main analysis emphasizes Macro-F1, attack recall, and false-positive rate.

Macro-F1 is used as the primary balanced performance metric because intrusion-detection data can be imbalanced. Accuracy alone may obscure poor performance on the minority class.

Attack recall measures the fraction of true attack examples correctly identified as Attack:

attack_recall = true_positives / (true_positives + false_negatives)

False-positive rate measures the fraction of normal examples incorrectly flagged as Attack:

false_positive_rate = false_positives / (false_positives + true_negatives)

False-positive rate is especially important in security operations because false alarms consume analyst time and can reduce trust in detection systems.

### 5.5 Operating-Point Evaluation

For Hybrid Replay, we evaluate multiple decision thresholds. The trained model is fixed; only the threshold used to convert attack scores into binary predictions changes. This separates model training from deployment-time operating-point selection.

Lower thresholds generally increase recall but produce more false positives. Higher thresholds generally reduce false positives but may miss more attacks. We therefore interpret Hybrid Replay through its recall/FPR tradeoff rather than a single default threshold.


## 6. Results

We evaluate the methods on the disjoint-normal task stream. The results show that replay substantially improves retention over naive sequential updating, but that retention alone is not sufficient for operational intrusion detection. The best method must also maintain recall while controlling false positives.

### 6.1 Replay Reduces Forgetting

Naive Sequential SGD suffers the highest average forgetting in the disjoint-normal setting. Its average forgetting is 0.1544, showing that updating only on the current task causes performance on earlier attack families to degrade as later tasks are learned.

Replay-based methods substantially reduce this forgetting. Random Replay reduces average forgetting to 0.0577, while Uncertainty Replay reduces it to 0.0906. Hybrid Replay achieves the lowest average forgetting, 0.0550. This supports the central continual-learning claim: retaining examples from earlier tasks helps preserve older threat knowledge when new attack families arrive.

![Average forgetting by method. Replay-based methods reduce forgetting compared with Naive Sequential SGD.](figures/v2_average_forgetting_by_method.png)

### 6.2 Final Macro-F1 Performance

Final Macro-F1 measures balanced detection performance after the complete task stream has been learned. Naive Sequential SGD has the weakest final Macro-F1, 0.7645, reflecting both forgetting and unstable adaptation. Uncertainty Replay improves final Macro-F1 to 0.8195, but remains below Random Replay.

Random Replay achieves the strongest default final Macro-F1, 0.8587. Hybrid Replay can reach a slightly higher Macro-F1 when evaluated at threshold 0.75, but this improvement comes with a substantially higher false-positive rate. This distinction matters operationally: a small Macro-F1 gain may not justify a large increase in false alarms.

![Average final Macro-F1 by method. Random Replay provides the strongest default balanced final performance.](figures/v2_average_final_macro_f1_by_method.png)

### 6.3 Operating-Point Comparison

Table 1 summarizes the main operating points. Random Replay provides the best practical balance across retention and deployment-relevant detection metrics. It achieves low forgetting, high Macro-F1, attack recall 0.8384, and false-positive rate 0.0883.

| Method                 | Forgetting | Macro-F1 | Attack Recall |    FPR |
| ---------------------- | ---------: | -------: | ------------: | -----: |
| Naive Sequential       |     0.1544 |   0.7645 |        0.7519 | 0.1256 |
| Uncertainty Replay     |     0.0906 |   0.8195 |        0.7408 | 0.0415 |
| Random Replay          |     0.0577 |   0.8587 |        0.8384 | 0.0883 |
| Hybrid, threshold 0.85 |     0.0550 |   0.8460 |        0.8197 | 0.0914 |
| Hybrid, threshold 0.75 |     0.0550 |   0.8609 |        0.9030 | 0.1619 |

Uncertainty Replay has the lowest false-positive rate, 0.0415, but this comes with lower attack recall and higher forgetting than Random Replay. Hybrid Replay at threshold 0.75 has the highest attack recall, 0.9030, but its false-positive rate increases to 0.1619. Hybrid Replay at threshold 0.85 reduces the false-positive rate to 0.0914, but also lowers recall and Macro-F1.

These results show why adaptive IDS evaluation cannot rely on a single metric. A detector with high recall may be too noisy for analysts, while a detector with low false-positive rate may miss too many attacks or forget older threats.

![Recall and false-positive operating-point tradeoff. Hybrid Replay is threshold-sensitive, while Random Replay gives the strongest practical balance.](figures/v2_final_operating_point_tradeoff.png)

### 6.4 Memory-Size Ablation

We evaluate Random Replay with memory sizes of 1000, 3000, 6000, and 10000 examples. The 1000-example memory produces higher forgetting and a higher false-positive rate. The 3000-example memory lowers the false-positive rate but also lowers attack recall. The 6000-example memory provides the best overall balance, with average forgetting 0.0577, Macro-F1 0.8587, attack recall 0.8384, and false-positive rate 0.0883.

The 10000-example condition matches the 6000-example condition because the six-task setup reaches an effective maximum of 6000 stored examples. This result emphasizes that replay-memory performance depends not only on nominal buffer size, but also on the task sequence and memory-update policy.

![Random Replay memory-size ablation. Performance improves up to the effective 6000-example memory limit.](figures/v2_random_replay_memory_size_vs_forgetting.png)

### 6.5 Summary of Findings

The main findings are:

1. Naive Sequential SGD suffers substantial forgetting under attack-family and benign-traffic drift.
2. Replay-based methods reduce forgetting and improve final detection performance.
3. Random Replay provides the strongest practical operating balance across forgetting, Macro-F1, recall, and false-positive rate.
4. Hybrid Replay can improve retention and recall, but requires threshold tuning to avoid excessive false positives.
5. Uncertainty Replay reduces false positives, but sacrifices recall and retention.
6. Memory size matters, but its effect depends on the replay-update policy and effective buffer capacity.

Overall, the results support the view that continual intrusion detection should be evaluated as an operational tradeoff. The best method is not simply the one with the lowest forgetting or highest recall, but the method that learns new threats, retains older threats, and controls false positives under shifting benign traffic.

## 7. Explainability and False-Positive Root-Cause Analysis

Aggregate metrics show whether a detector performs well, but they do not explain why specific alerts occur. For intrusion detection, this matters because false positives consume analyst time and can reduce trust in adaptive models. We therefore add an explanation and error-analysis layer for the final Random Replay model, which had the best practical operating balance in Section 6.

### 7.1 Global and Local Explanations

Because the detector is a linear SGD model, its learned coefficients can be inspected directly. Positive coefficients push predictions toward the Attack class, while negative coefficients push predictions toward the Normal class. The strongest attack-pushing feature groups include TTL, service, state, packet-count, byte-count, jitter, loss, and connection-count features.

![False-positive attack-pushing features. Timing, jitter, TTL, and connection-state features repeatedly pushed normal flows toward Attack.](figures/v2_false_positive_top_attack_pushing_features.png)

Global coefficients identify which features matter overall, but they do not explain individual alerts. For local explanations, we compute each feature contribution as:

local contribution = transformed feature value × model coefficient

Positive local contributions push a flow toward Attack, while negative contributions push it toward Normal. We generated local explanations for selected high-confidence alerts, including true positives and false positives across tasks.

### 7.2 False-Positive Root-Cause Analysis

The false-positive analysis shows that false alarms were not random. Normal flows were repeatedly pushed toward Attack by timing, jitter, TTL, and connection-state features.

The strongest attack-pushing features in false positives were:

| Feature            | False-positive interpretation                                                    |
| ------------------ | -------------------------------------------------------------------------------- |
| `sjit`             | Source jitter contributed strongly to false-positive attack predictions.         |
| `dttl`             | Destination TTL repeatedly pushed normal flows toward Attack.                    |
| `djit`             | Destination jitter contributed to false-positive predictions.                    |
| `ct_state_ttl`     | State/TTL count behavior pushed false positives toward Attack.                   |
| `sttl`             | Source TTL contributed to false-positive predictions.                            |
| `state_FIN`        | FIN connection state appeared repeatedly in false-positive explanations.         |
| `ct_dst_sport_ltm` | Recent destination service-port count contributed to false-positive predictions. |

True positives shared some TTL and connection-state signals, but they more often included stronger packet, byte, and loss-related evidence such as `sbytes`, `sloss`, `dpkts`, and `dloss`. This suggests a useful triage distinction: false positives were often driven by timing and state-like behavior, while true positives more often contained stronger traffic-volume or loss evidence.

### 7.3 Analyst-Facing Implications

These explanations are model-specific and should not be interpreted as causal proof that a flow is malicious. Their purpose is narrower: to identify recurring feature patterns that push the detector toward Attack and to help analysts understand why false alarms occur.

The results suggest that continual-learning IDS evaluation should include error analysis, not only aggregate metrics. A replay strategy may reduce forgetting and improve recall while still producing systematic false positives. Identifying recurring false-positive drivers can inform threshold tuning, calibration, memory selection, and analyst-facing summaries.

## 8. Limitations and Threats to Validity

This study has several limitations.

First, UNSW-NB15 is a static benchmark rather than a live deployment stream. The sequential task stream is constructed from attack-family labels, not from timestamped operational data. This makes the benchmark useful for controlled continual-learning evaluation, but it does not fully capture real-world temporal drift in enterprise networks.

Second, the task ordering is manually defined. Different attack-family orders may produce different forgetting patterns, especially if rare attacks appear earlier or if related attack families are grouped differently. Future work should evaluate multiple task orderings and, where possible, use timestamped intrusion datasets to construct more realistic temporal streams.

Third, the disjoint-normal setting approximates benign drift by partitioning normal traffic across tasks. This is more realistic than reusing the same normal examples across all tasks, but it is still a constructed drift setting. Real benign drift may be gradual, seasonal, organization-specific, or driven by changes in services and user behavior.

Fourth, rare attacks are underrepresented. The final task combines Analysis, Backdoor, Shellcode, and Worms into a rare-attack group, but these categories contain fewer examples than larger attack families such as Generic or Exploits. This may make rare-attack performance less stable and more sensitive to sampling.

Fifth, the detector is a linear SGD classifier. This choice supports efficient incremental updates and coefficient-based explanations, but it does not represent the full range of models used in modern intrusion detection. Future work should compare replay-based online learning with neural models, tree-based models, calibrated ensembles, and architectures with explicit multi-timescale memory, such as Nested Learning-style systems [6].

Sixth, this study focuses on replay-based continual learning. Additional baselines such as Elastic Weight Consolidation, Learning without Forgetting, strategic sample selection and forgetting, and other regularization-based or hybrid continual-learning methods would strengthen the comparison.

Seventh, replay memory can create operational constraints. Storing historical traffic examples may raise privacy, compliance, security, or storage concerns. Future work should study compressed memory, prototype memory, feature-level replay, privacy-preserving replay, and memory-refresh strategies that discard stale or sensitive examples.

Future work will extend this replay-based detector toward the broader Adaptive Threat Memory architecture. This includes drift-conditioned memory routing, correctness-gated retrieval memory, guarded LLM-based alert explanations, memory-poisoning simulations, and explicit governance states for trusted, pending-review, untrusted, and rejected examples. These components are not evaluated in the present paper and should be treated as future work rather than current claims.

Finally, the analyst-summary layer is a prototype. The main contribution of this paper is the continual-learning evaluation and false-positive root-cause analysis, not a validated SOC assistant. Future work should evaluate analyst-facing summaries for faithfulness, hallucination risk, calibration, and usefulness in realistic review workflows.

## 9. Conclusion

This paper presented Adaptive Threat Memory, a replay-based continual-learning study for intrusion detection under attack-family drift and benign-traffic drift. Using UNSW-NB15, we constructed a six-task stream in which new attack families arrive sequentially and normal traffic is partitioned across tasks. This setup evaluates not only whether a detector can learn new threats, but also whether it can retain older threat knowledge while controlling false positives under changing benign behavior.

The results show that naive sequential learning suffers substantial forgetting, while replay-based methods preserve earlier attack-family performance more effectively. Random Replay provides the strongest practical operating balance across average forgetting, final Macro-F1, attack recall, and false-positive rate. Hybrid Replay can improve retention and recall, but it requires threshold tuning to avoid excessive false positives. Uncertainty Replay reduces false positives, but sacrifices recall and retention.

The broader finding is that continual intrusion detection should be evaluated as an operational tradeoff rather than a single-score benchmark. A useful adaptive detector must learn new threats, remember older ones, adapt to benign drift, and remain usable for analysts. Replay memory offers a simple and interpretable mechanism for this goal, and false-positive root-cause analysis helps connect continual-learning behavior to security operations.

## References

[1] N. Moustafa and J. Slay, “UNSW-NB15: A comprehensive data set for network intrusion detection systems,” 2015 Military Communications and Information Systems Conference, IEEE, 2015.

[2] N. Moustafa and J. Slay, “The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 dataset and the comparison with the KDD99 dataset,” Information Security Journal: A Global Perspective, 2016.

[3] J. Kirkpatrick et al., “Overcoming catastrophic forgetting in neural networks,” Proceedings of the National Academy of Sciences, 2017.

[4] Z. Li and D. Hoiem, “Learning without Forgetting,” IEEE Transactions on Pattern Analysis and Machine Intelligence, 2018.

[5] X. Zhang, R. Zhao, Z. Jiang, H. Chen, Y. Ding, E. C. H. Ngai, and S.-H. Yang, “Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection,” IEEE INFOCOM, 2025.

[6] A. Behrouz, M. Razaviyayn, P. Zhong, and V. Mirrokni, “Nested Learning: The Illusion of Deep Learning Architectures,” Advances in Neural Information Processing Systems, 2025.

## Generative AI Use Statement

The author used generative AI tools for editorial assistance, including brainstorming, organization, wording suggestions, and formatting support. All experimental design decisions, code execution, result generation, analysis, interpretation, and final responsibility for the content remain with the author. Generative AI was not used to fabricate data, alter reported results, or replace verification of experimental outputs.