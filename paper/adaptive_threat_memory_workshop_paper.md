# Adaptive Threat Memory: Replay-Based Continual Learning for Intrusion Detection Under Concept Drift

## Abstract

Cyber threat detection models must adapt as attack behavior changes, but naive sequential updates can cause catastrophic forgetting of previously learned threats. This paper studies intrusion detection as a continual-learning problem under both attack drift and benign-traffic drift. Using the UNSW-NB15 dataset, we construct a six-task sequential stream in which attack families are introduced over time: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. We further introduce a disjoint-normal setting in which benign traffic is partitioned across tasks, making the evaluation more realistic than settings where only the attack class changes.

We compare Naive Sequential SGD, Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay using operational metrics: average forgetting, Macro-F1, attack recall, and false-positive rate. Across five random seeds, Random Replay provides the strongest practical operating balance, reducing average forgetting from 0.2329 ± 0.0125 to 0.0798 ± 0.0108 compared with Naive Sequential learning, while achieving the highest Macro-F1, 0.8487 ± 0.0091, and highest attack recall, 0.8038 ± 0.0249. Hybrid Replay is competitive but does not significantly outperform Random Replay. Threshold tuning reduces false positives but also lowers recall and Macro-F1.

We also add an explainability and error-analysis layer using coefficient-based feature importance, local alert explanations, and false-positive root-cause analysis. The analysis shows that false positives are often driven by timing, jitter, TTL, and connection-state features, while true positives more often include packet, byte, and loss-related evidence. These results frame adaptive intrusion detection as an operational continual-learning problem involving retention, recall, false-positive control, and analyst interpretability.

## 1. Introduction

Cyber threat detection systems operate in non-stationary environments. New attack families appear over time, adversaries modify their behavior, services evolve, and benign network traffic shifts as users, infrastructure, and applications change. A detector trained once on historical data may therefore become unreliable as the deployment environment changes.

A common response is to update the model as new data becomes available. However, naive sequential updating can introduce catastrophic forgetting: the model adapts to newly observed threats while losing performance on previously learned attack categories. In cybersecurity, this failure mode is operationally serious. A detector that learns a new attack family but forgets older threats can create a false sense of security.

This paper studies intrusion detection as a continual-learning problem under concept drift. Rather than treating intrusion detection as a static supervised-learning benchmark, we ask whether a detector can learn attack families sequentially while retaining prior threat knowledge and controlling false positives.

We use the UNSW-NB15 intrusion detection dataset and reorganize its attack categories into a sequential task stream. The model encounters attack families in sequence: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. The prediction task remains binary intrusion detection: each flow is classified as Normal or Attack. The attack category is used to define the continual-learning task stream.

A key design choice is the disjoint-normal setting. In many simplified continual-learning benchmarks, only the positive class changes across tasks while the negative or normal class remains fixed. This is unrealistic for cyber defense because benign traffic also changes over time. We therefore partition normal traffic across tasks so that both attack traffic and benign traffic shift throughout the sequence. This makes false-positive control more meaningful because the detector must adapt to new attacks while also avoiding false alarms on changing normal traffic.

We compare Naive Sequential SGD with replay-based continual-learning methods: Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay. We evaluate each method using operational metrics: average forgetting, final Macro-F1, attack recall, false-positive rate, precision, and accuracy. We also run the main disjoint-normal experiment across five random seeds and report mean, standard deviation, and paired comparisons.

The main result is that simple Random Replay provides the strongest practical operating balance. Across five seeds, Random Replay substantially reduces forgetting relative to Naive Sequential learning while achieving the highest Macro-F1 and attack recall among the tested methods. Hybrid Replay is competitive but does not significantly outperform Random Replay. Threshold tuning can sharply reduce false positives, but it also reduces attack recall and Macro-F1, showing that operating-point choice is central to deployment.

Finally, we add an analyst-facing explanation layer. Using coefficient-based global feature importance, local alert explanations, and false-positive root-cause analysis, we examine why the model flags individual flows. This analysis connects continual-learning behavior with SOC-style concerns: a useful adaptive detector must not only retain older threats, but also explain alerts and manage false-positive burden.

This paper makes the following contributions:

1. We construct a sequential attack-family task stream from UNSW-NB15 for continual intrusion detection.
2. We introduce a disjoint-normal setting where benign traffic is partitioned across tasks, allowing both attack and normal traffic distributions to shift.
3. We compare Naive Sequential SGD, Random Replay, Uncertainty Replay, Hybrid Replay, and threshold-tuned Hybrid Replay under the same task stream.
4. We evaluate methods across five random seeds using retention and operational metrics: average forgetting, Macro-F1, attack recall, and false-positive rate.
5. We show that Random Replay provides the strongest practical balance of retention, detection performance, and false-positive control in this setting.
6. We add an explainability and false-positive root-cause analysis layer to connect continual-learning behavior with analyst-facing security concerns.

Overall, this work frames adaptive intrusion detection as an operational continual-learning problem: a useful detector must learn new threats, retain older ones, control false positives, and provide explanations that support analyst review.

## 2. Related Work

This work connects four areas: intrusion detection datasets, continual learning, concept drift in security, and explainable analyst-facing security AI.

### 2.1 Intrusion Detection Benchmarks

Network intrusion detection has often been evaluated using benchmark datasets. UNSW-NB15 is a widely used intrusion detection dataset [1,2] containing normal traffic and multiple attack categories. It was designed as a more modern benchmark than older datasets such as KDD99 and includes attack families such as Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, and Worms.

Most uses of UNSW-NB15 treat the dataset as a static supervised-learning benchmark. In that setting, the model is trained and tested on a fixed distribution. Our work instead reorganizes the dataset into a sequential task stream. This allows us to study how a detector behaves when attack families arrive over time and when benign traffic also shifts across tasks.

### 2.2 Continual Learning and Catastrophic Forgetting

Continual learning studies how models can learn from a sequence of tasks without losing performance on previous tasks. A central challenge is catastrophic forgetting, where learning a new task degrades performance on earlier tasks.

Regularization-based methods such as Elastic Weight Consolidation [3] reduce forgetting by discouraging changes to parameters that are important for previous tasks. Distillation-based approaches such as Learning without Forgetting [4] preserve previous capabilities by using prior model outputs as soft targets while learning new tasks. Replay-based approaches instead store or generate examples from previous tasks and mix them with new data during training.

This project focuses on replay because replay is simple, operationally interpretable, and directly related to the question of what past threat examples should be retained in memory.

### 2.3 Continual Learning for Intrusion Detection

Continual learning is especially relevant for intrusion detection because both attacker behavior and benign network behavior change over time. Recent work on continual learning for network intrusion detection [5]has proposed strategic sample selection and forgetting mechanisms to adapt to concept drift while maintaining a refreshed memory buffer.

Our work is related to this direction, but it emphasizes a simpler replay comparison and an operational evaluation focused on retention, recall, false-positive rate, threshold behavior, memory size, and analyst-facing explanations. Rather than proposing a complex memory-selection algorithm, we compare naive sequential learning, random replay, uncertainty replay, hybrid replay, and threshold-tuned hybrid replay under a constructed attack-family stream.

### 2.4 Concept Drift in Security

Concept drift occurs when the data distribution changes over time. In cybersecurity, drift can arise from new attack techniques, changes in attacker infrastructure, software updates, user behavior, service changes, and evolving benign traffic patterns.

Many security studies focus on attack drift, but benign drift is also important. If the normal class changes over time, a detector may produce false positives even when attack detection appears strong. This motivates the disjoint-normal setting in this paper, where normal traffic is partitioned across tasks rather than reused unchanged.

### 2.5 Explainability and Analyst-Facing Security AI

Operational security systems must support analyst decision-making. Aggregate metrics such as accuracy and F1 are not enough to explain why a model generated an alert or why a normal flow was misclassified as malicious.

This project adds coefficient-based global feature importance, local alert explanations, and false-positive root-cause analysis. These explanations are model-specific rather than causal, but they help identify which network-flow features repeatedly push predictions toward Attack. The analyst-summary prototype further explores how structured explanations could be converted into SOC-style summaries while preserving a clear distinction between model evidence and confirmed malicious behavior.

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

### 6.1 Five-Seed Main Results

To evaluate the stability of the observed trends, we repeated the disjoint-normal continual-learning experiment across five random seeds. Table X reports the mean and standard deviation for average forgetting, final Macro-F1, attack recall, and false-positive rate.

| Method                       |      Avg Forgetting |            Macro-F1 |       Attack Recall |                 FPR |
| ---------------------------- | ------------------: | ------------------: | ------------------: | ------------------: |
| Naive Sequential             |     0.2329 ± 0.0125 |     0.7007 ± 0.0118 |     0.5969 ± 0.0313 |     0.0381 ± 0.0141 |
| Random Replay                | **0.0798 ± 0.0108** | **0.8487 ± 0.0091** | **0.8038 ± 0.0249** |     0.0608 ± 0.0163 |
| Uncertainty Replay           |     0.1523 ± 0.0588 |     0.7682 ± 0.0549 |     0.7068 ± 0.0991 |     0.0838 ± 0.0519 |
| Hybrid Replay                |     0.0853 ± 0.0276 |     0.8334 ± 0.0250 |     0.7854 ± 0.0905 |     0.0783 ± 0.0659 |
| Hybrid Replay threshold 0.75 |     0.1606 ± 0.0379 |     0.7510 ± 0.0413 |     0.6093 ± 0.0711 | **0.0142 ± 0.0135** |
| Hybrid Replay threshold 0.85 |     0.1817 ± 0.0419 |     0.7007 ± 0.0247 |     0.5327 ± 0.0343 | **0.0061 ± 0.0050** |

Random Replay provided the strongest overall operating balance across seeds. It reduced average forgetting from 0.2329 ± 0.0125 for Naive Sequential learning to 0.0798 ± 0.0108, while also achieving the highest final Macro-F1, 0.8487 ± 0.0091, and the highest attack recall, 0.8038 ± 0.0249. Its false-positive rate, 0.0608 ± 0.0163, remained moderate.

Hybrid Replay performed competitively but did not outperform Random Replay in the five-seed evaluation. At the default threshold, Hybrid Replay achieved average forgetting of 0.0853 ± 0.0276 and Macro-F1 of 0.8334 ± 0.0250. This suggests that combining random and uncertainty-selected examples can preserve prior-task performance, but the added boundary-focused memory did not improve over simple Random Replay in this setting.

Uncertainty Replay was less stable across seeds. It achieved average forgetting of 0.1523 ± 0.0588 and Macro-F1 of 0.7682 ± 0.0549, indicating that uncertainty-selected memory alone may overemphasize difficult boundary cases without preserving broad task coverage.

Threshold tuning reduced false positives for Hybrid Replay, but at the cost of attack recall and Macro-F1. At threshold 0.75, the false-positive rate fell to 0.0142 ± 0.0135, but attack recall dropped to 0.6093 ± 0.0711. At threshold 0.85, the false-positive rate fell further to 0.0061 ± 0.0050, but attack recall dropped to 0.5327 ± 0.0343. These results show that threshold tuning can control analyst workload, but overly conservative thresholds may suppress useful attack detection.

Overall, the five-seed evaluation supports the conclusion that replay-based continual learning substantially improves adaptive intrusion detection under disjoint benign and attack drift. Among the tested methods, Random Replay offers the best practical balance of retention, detection performance, and false-positive control.

### 6.2 Statistical Comparison

We also performed paired comparisons across the five random seeds using Random Replay as the reference method. Random Replay significantly reduced average forgetting compared with Naive Sequential learning, with Naive Sequential showing substantially higher forgetting, 0.2329 versus 0.0798, under a paired test with (p = 1.07 \times 10^{-5}). Random Replay also significantly improved final Macro-F1 over Naive Sequential learning, 0.8487 versus 0.7007, with (p = 1.92 \times 10^{-5}).

Hybrid Replay did not significantly improve over Random Replay. The paired comparison for average forgetting produced (p = 0.727), and the comparison for final Macro-F1 produced (p = 0.305). This supports the interpretation that Hybrid Replay is competitive but not superior to Random Replay in this setting.

Threshold-tuned Hybrid Replay significantly reduced false positives relative to Random Replay, but this came with a significant reduction in Macro-F1 and attack recall. Thus, threshold tuning is best interpreted as an operating-point control mechanism rather than a direct improvement in continual-learning performance.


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
## Main Five-Seed Result

The main disjoint-normal continual-learning experiment was repeated across five random seeds. Random Replay provided the strongest overall operating balance.

| Method                       |      Avg Forgetting |            Macro-F1 |       Attack Recall |                 FPR |
| ---------------------------- | ------------------: | ------------------: | ------------------: | ------------------: |
| Naive Sequential             |     0.2329 ± 0.0125 |     0.7007 ± 0.0118 |     0.5969 ± 0.0313 |     0.0381 ± 0.0141 |
| Random Replay                | **0.0798 ± 0.0108** | **0.8487 ± 0.0091** | **0.8038 ± 0.0249** |     0.0608 ± 0.0163 |
| Uncertainty Replay           |     0.1523 ± 0.0588 |     0.7682 ± 0.0549 |     0.7068 ± 0.0991 |     0.0838 ± 0.0519 |
| Hybrid Replay                |     0.0853 ± 0.0276 |     0.8334 ± 0.0250 |     0.7854 ± 0.0905 |     0.0783 ± 0.0659 |
| Hybrid Replay threshold 0.75 |     0.1606 ± 0.0379 |     0.7510 ± 0.0413 |     0.6093 ± 0.0711 | **0.0142 ± 0.0135** |
| Hybrid Replay threshold 0.85 |     0.1817 ± 0.0419 |     0.7007 ± 0.0247 |     0.5327 ± 0.0343 | **0.0061 ± 0.0050** |

Random Replay substantially reduced catastrophic forgetting compared with Naive Sequential learning and achieved the highest Macro-F1 and attack recall across seeds. Hybrid Replay was competitive, but it did not significantly outperform Random Replay. Threshold tuning reduced false positives, but it also reduced attack recall and Macro-F1.

To reproduce the five-seed experiment:

```bash
python scripts/run_v2_multiseed.py --seeds 1 2 3 4 5
```

The main outputs are saved in:

```text
results/v2_multiseed/v2_multiseed_mean_std_summary.csv
results/v2_multiseed/v2_multiseed_paired_tests_vs_random.csv
results/v2_multiseed/publication_table.csv
results/v2_multiseed/figures/
```

The UNSW-NB15 dataset is not stored in this repository. Download the dataset separately and place the CSV files in:

```text
data/raw/
```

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

Fourth, the current models are linear SGD classifiers. This choice supports efficient incremental updates and coefficient-based explainability, but it does not capture the full range of nonlinear models used in modern intrusion detection. Future work should compare replay-based online learning with neural models, tree-based models, and calibrated ensembles.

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
