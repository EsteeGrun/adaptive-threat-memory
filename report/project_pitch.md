# Short Project Pitch

I’m working on a project called Adaptive Threat Memory. It studies continual learning for cyber threat detection under concept drift.

The idea is that threat detection models need to learn new attack patterns over time, but if you update them naively, they can forget older threats. I used the UNSW-NB15 intrusion detection dataset and turned the attack categories into a sequential task stream.

I compared naive sequential learning, random replay, uncertainty-based replay, hybrid replay, and threshold tuning. The main result is that replay-based methods reduce catastrophic forgetting. Random replay gave the best practical tradeoff, while hybrid replay had strong recall and retention but needed threshold tuning to reduce false positives.

I also added explainability layers: global feature importance, local alert explanations, and false-positive root-cause analysis. That lets me look not only at whether the model made an alert, but why it made that alert.

# Short Project Pitch

I’m working on a project called Adaptive Threat Memory. It studies continual learning for cyber threat detection under concept drift.

The idea is that threat detection models need to learn new attack patterns over time, but if you update them naively, they can forget older threats. I used the UNSW-NB15 intrusion detection dataset and turned the attack categories into a sequential task stream.

I compared naive sequential learning, random replay, uncertainty-based replay, hybrid replay, and threshold tuning. The main result is that replay-based methods reduce catastrophic forgetting. Random replay gave the best practical tradeoff, while hybrid replay had strong recall and retention but needed threshold tuning to reduce false positives.

I also added explainability layers: global feature importance, local alert explanations, and false-positive root-cause analysis. That lets me look not only at whether the model made an alert, but why it made that alert.