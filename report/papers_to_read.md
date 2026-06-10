# Papers to Read

## Core Paper

1. Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection
   - Main anchor paper.
   - Relevant because it studies continual learning, replay, selection, forgetting, and IDS.

## Dataset

2. UNSW-NB15 Dataset
   - Dataset used in this project.
   - Includes Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, and Worms.

## Concept Drift and Malware

3. ADAPT: A Pseudo-labeling Approach to Combat Concept Drift in Malware Detection
4. MADCAT: Combating Malware Detection Under Concept Drift with Test-Time Adaptation
5. DRMD: Deep Reinforcement Learning for Malware Detection under Concept Drift
6. SEED: Semi-supervised Continual Malware Detection for Tackling Concept Drift on a Budget

## LLMs for Cybersecurity

7. ExCyTIn-Bench: Evaluating LLM Agents on Cyber Threat Investigation
8. CyberSOCEval: Benchmarking LLMs for Malware Analysis and Threat Intelligence Reasoning
9. When LLMs Meet Cybersecurity: A Systematic Literature Review

# Papers to Read

## Core Continual Learning and Intrusion Detection

### 1. Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection

This is the main anchor paper for this project.

Why it matters:

* It studies continual learning for intrusion detection.
* It uses strategic sample selection and strategic forgetting.
* It evaluates on NSL-KDD and UNSW-NB15.
* It is directly related to the replay-buffer methods in this project.

How it connects to this project:

The current project compares naive sequential learning, random replay, and uncertainty replay. This paper motivates the next step: drift-aware replay with strategic memory selection and forgetting.

---

## Dataset

### 2. UNSW-NB15 Dataset

This is the dataset used in the project.

Attack categories used:

* Normal
* Generic
* Exploits
* Fuzzers
* DoS
* Reconnaissance
* Analysis
* Backdoor
* Shellcode
* Worms

How it connects to this project:

The attack categories are used to create sequential continual-learning tasks.

---

## Concept Drift and Malware Detection

### 3. ADAPT: A Pseudo-labeling Approach to Combat Concept Drift in Malware Detection

Why it matters:

* Real cybersecurity data changes over time.
* Labels are often delayed or expensive.
* Pseudo-labeling can help models adapt when human labels are limited.

---

### 4. MADCAT: Combating Malware Detection Under Concept Drift with Test-Time Adaptation

Why it matters:

* It studies adaptation under concept drift.
* It is useful for future work beyond replay buffers.
* It helps connect continual learning with test-time adaptation.

---

### 5. DRMD: Deep Reinforcement Learning for Malware Detection under Concept Drift

Why it matters:

* It frames malware detection as a decision problem.
* The model can classify, reject, or request manual review.
* This is relevant to SOC workflows where analysts cannot inspect everything.

---

### 6. SEED: Semi-supervised Continual Malware Detection for Tackling Concept Drift on a Budget

Why it matters:

* It studies continual learning with limited labeling resources.
* It connects directly to real-world security operations.
* It is useful for future PhD-level extensions.

---

## LLMs for Cybersecurity and SOC Investigation

### 7. ExCyTIn-Bench: Evaluating LLM Agents on Cyber Threat Investigation

Why it matters:

* It evaluates LLM agents on cyber threat investigation.
* It connects to the future LLM analyst-summary layer of this project.

---

### 8. CyberSOCEval: Benchmarking LLMs for Malware Analysis and Threat Intelligence Reasoning

Why it matters:

* It benchmarks LLMs on SOC-relevant reasoning tasks.
* It is useful for evaluating LLM-generated security explanations.

---

### 9. When LLMs Meet Cybersecurity: A Systematic Literature Review

Why it matters:

* It gives a broader map of LLMs in cybersecurity.
* It is useful for writing the literature review section later.

---

## Reading Order

Immediate reading:

1. Continual Learning with Strategic Selection and Forgetting for Network Intrusion Detection
2. UNSW-NB15 dataset description
3. ADAPT

Later reading:

4. MADCAT
5. DRMD
6. SEED
7. ExCyTIn-Bench
8. CyberSOCEval
9. When LLMs Meet Cybersecurity
