I’ve been building a PhD-relevant AI research project called **Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift**.

The project studies whether a cyber threat detection model can adapt to new attack patterns over time without catastrophically forgetting older threats.

I used the UNSW-NB15 intrusion detection dataset and turned the attack categories into a sequential learning stream: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. I compared naive sequential learning, random replay, uncertainty-based replay, hybrid replay, and threshold-tuned hybrid replay.

The main finding so far: naive sequential learning forgets badly, while replay-based methods substantially improve retention. Random replay gave the best practical balance of low forgetting, strong Macro F1, strong attack recall, and acceptable false-positive rate. Hybrid replay reduced forgetting and improved recall, but needed threshold tuning to control false positives.

I also added memory-size ablation, global feature importance, local alert explanations, and false-positive root-cause analysis. The explainability layer showed that false positives were often driven by timing, TTL, and connection-state features that made normal traffic resemble attack-like behavior.

This project has been especially interesting because it connects continual learning, concept drift, cybersecurity, explainability, and operational AI evaluation.

I’ve been building a PhD-relevant AI research project called **Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift**.

The project studies whether a cyber threat detection model can adapt to new attack patterns over time without catastrophically forgetting older threats.

I used the UNSW-NB15 intrusion detection dataset and turned the attack categories into a sequential learning stream: Generic, Exploits, Fuzzers, DoS, Reconnaissance, and rare attacks. I compared naive sequential learning, random replay, uncertainty-based replay, hybrid replay, and threshold-tuned hybrid replay.

The main finding so far: naive sequential learning forgets badly, while replay-based methods substantially improve retention. Random replay gave the best practical balance of low forgetting, strong Macro F1, strong attack recall, and acceptable false-positive rate. Hybrid replay reduced forgetting and improved recall, but needed threshold tuning to control false positives.

I also added memory-size ablation, global feature importance, local alert explanations, and false-positive root-cause analysis. The explainability layer showed that false positives were often driven by timing, TTL, and connection-state features that made normal traffic resemble attack-like behavior.

This project has been especially interesting because it connects continual learning, concept drift, cybersecurity, explainability, and operational AI evaluation.
