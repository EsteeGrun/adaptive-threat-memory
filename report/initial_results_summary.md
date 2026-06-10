# Initial Results Summary

## Project

Adaptive Threat Memory: Continual Learning for Cyber Threat Detection Under Concept Drift

## Research Question

How can continual-learning methods help cyber threat detection models adapt to evolving attack patterns while minimizing catastrophic forgetting and maintaining useful detection performance?

## Dataset

This project uses the UNSW-NB15 intrusion detection dataset. The data was divided into six sequential binary classification tasks based on attack category:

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

## Key Results

Naive sequential training showed substantial catastrophic forgetting, with average forgetting of 0.1534.

Random replay achieved the lowest average forgetting at 0.0595 and the highest average final macro F1 at 0.8192.

Uncertainty replay achieved average forgetting of 0.0726 and average final macro F1 of 0.8119.

## Interpretation

Random replay reduced forgetting by approximately 61.2% compared with naive sequential training.

Uncertainty replay did not outperform random replay overall. However, it reduced forgetting more effectively for Exploits, Fuzzers, and Reconnaissance. This suggests that different replay-selection strategies may preserve different types of cyber threat knowledge.

## Preliminary Conclusion

Replay-based continual learning substantially improves retention in sequential cyber threat detection. Random replay is the strongest overall baseline in this experiment, but uncertainty-based replay may be useful for preserving more ambiguous or difficult attack categories.

## Next Steps

1. Add drift-aware replay.
2. Add visualizations of final macro F1 and forgetting.
3. Evaluate false positive rate across tasks.
4. Add explainability using feature importance or SHAP.
5. Write a GitHub README with research motivation, methods, and results.