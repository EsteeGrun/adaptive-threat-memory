# Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift

## Project Summary

This project studies continual learning for cyber threat detection under concept drift. The central question is whether a machine learning model can adapt to new attack categories over time without catastrophically forgetting previously learned threats, while still controlling false positives.

Using the UNSW-NB15 intrusion detection dataset, I constructed a sequential task stream where the model learns attack categories over time: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. A second, more realistic version of the experiment used disjoint normal traffic across tasks so that both attack behavior and benign traffic distributions shift over time.

I compared several continual-learning strategies:

* naive sequential SGD
* random replay
* uncertainty-based replay
* hybrid replay
* threshold-tuned hybrid replay

The results show that naive sequential learning suffers from catastrophic forgetting. Random replay provided the strongest practical operating balance, combining low forgetting, high Macro F1, strong attack recall, and an acceptable false-positive rate. Hybrid replay achieved the lowest forgetting and highest recall, but required threshold tuning to control false positives.

A memory-size ablation showed that increasing replay memory from 1000 to 6000 examples substantially improved average forgetting and Macro F1. The 6000-example replay memory was the best overall setting in this experiment.

The project also includes explainability and error-analysis layers. Global coefficient-based feature importance showed that the model relies heavily on protocol, service, state, TTL, packet, byte, jitter, loss, and connection-count features. Local alert explanations were then generated for individual true-positive and false-positive alerts. A false-positive root-cause analysis showed that false alarms were repeatedly pushed toward the Attack class by timing, TTL, and connection-state features such as `sjit`, `dttl`, `djit`, `ct_state_ttl`, `sttl`, and `state_FIN`.

Overall, the project shows that replay strategy, memory size, and threshold choice jointly affect the operational tradeoff between catastrophic forgetting, attack recall, and false-positive control in adaptive cyber threat detection.

# Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift

## Project Summary

This project studies continual learning for cyber threat detection under concept drift. The central question is whether a machine learning model can adapt to new attack categories over time without catastrophically forgetting previously learned threats, while still controlling false positives.

Using the UNSW-NB15 intrusion detection dataset, I constructed a sequential task stream where the model learns attack categories over time: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. A second, more realistic version of the experiment used disjoint normal traffic across tasks so that both attack behavior and benign traffic distributions shift over time.

I compared several continual-learning strategies:

* naive sequential SGD
* random replay
* uncertainty-based replay
* hybrid replay
* threshold-tuned hybrid replay

The results show that naive sequential learning suffers from catastrophic forgetting. Random replay provided the strongest practical operating balance, combining low forgetting, high Macro F1, strong attack recall, and an acceptable false-positive rate. Hybrid replay achieved the lowest forgetting and highest recall, but required threshold tuning to control false positives.

A memory-size ablation showed that increasing replay memory from 1000 to 6000 examples substantially improved average forgetting and Macro F1. The 6000-example replay memory was the best overall setting in this experiment.

The project also includes explainability and error-analysis layers. Global coefficient-based feature importance showed that the model relies heavily on protocol, service, state, TTL, packet, byte, jitter, loss, and connection-count features. Local alert explanations were then generated for individual true-positive and false-positive alerts. A false-positive root-cause analysis showed that false alarms were repeatedly pushed toward the Attack class by timing, TTL, and connection-state features such as `sjit`, `dttl`, `djit`, `ct_state_ttl`, `sttl`, and `state_FIN`.

Overall, the project shows that replay strategy, memory size, and threshold choice jointly affect the operational tradeoff between catastrophic forgetting, attack recall, and false-positive control in adaptive cyber threat detection.
## Analyst-Summary Layer

A rule-based analyst-summary layer was added to convert local alert explanations into SOC-style text. For each selected alert, the system summarizes the model attack score, top attack-pushing features, top normal-pushing features, and a recommended analyst review action.

This stage creates a reproducible baseline before adding LLM-generated analyst summaries. It also helps separate the core machine-learning evidence from the language-generation layer.

