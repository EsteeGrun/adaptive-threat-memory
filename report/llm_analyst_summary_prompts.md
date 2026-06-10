# LLM Analyst Summary Prompts

These prompts are designed to generate SOC-style analyst summaries from local alert explanations.

The prompts instruct the LLM to separate model evidence from confirmed malicious behavior.

---

## alert_001

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_001
- Case type for evaluation: true_positive
- Evaluated task: task_1_generic
- True category in dataset: Generic
- Model attack score: 1.0000
- Protocol: tcp
- Service: -
- State: FIN

Model explanation:
- Top attack-pushing features: dpkts, dloss, dttl, dmean, ct_state_ttl
- Top normal-pushing features: dbytes, spkts, swin, dwin, proto_tcp

Rule-based baseline summary:
alert_001 is a high-confidence confirmed attack-like alert from `task_1_generic`. The model predicted Attack with score 1.0000. The underlying category is `Generic`. The strongest attack-pushing features were `dpkts`, `dloss`, `dttl`, `dmean`, and `ct_state_ttl`, suggesting that the model focused on TTL/state-count behavior, packet or byte-volume behavior, and packet-loss behavior. The strongest normal-pushing features were `dbytes`, `spkts`, `swin`, `dwin`, and `proto_tcp`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_002

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_002
- Case type for evaluation: false_positive
- Evaluated task: task_1_generic
- True category in dataset: Normal
- Model attack score: 1.0000
- Protocol: tcp
- Service: -
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, djit, sttl, ct_state_ttl
- Top normal-pushing features: dinpkt, swin, dwin, proto_tcp, service_-

Rule-based baseline summary:
alert_002 is a high-confidence false-positive alert candidate from `task_1_generic`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `dinpkt`, `swin`, `dwin`, `proto_tcp`, and `service_-`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_003

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_003
- Case type for evaluation: true_positive
- Evaluated task: task_2_exploits
- True category in dataset: Exploits
- Model attack score: 1.0000
- Protocol: tcp
- Service: smtp
- State: CON

Model explanation:
- Top attack-pushing features: sbytes, sloss, dttl, dpkts, ct_state_ttl
- Top normal-pushing features: spkts, swin, dwin, smean, proto_tcp

Rule-based baseline summary:
alert_003 is a high-confidence confirmed attack-like alert from `task_2_exploits`. The model predicted Attack with score 1.0000. The underlying category is `Exploits`. The strongest attack-pushing features were `sbytes`, `sloss`, `dttl`, `dpkts`, and `ct_state_ttl`, suggesting that the model focused on TTL/state-count behavior, packet or byte-volume behavior, and packet-loss behavior. The strongest normal-pushing features were `spkts`, `swin`, `dwin`, `smean`, and `proto_tcp`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_004

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_004
- Case type for evaluation: false_positive
- Evaluated task: task_2_exploits
- True category in dataset: Normal
- Model attack score: 1.0000
- Protocol: tcp
- Service: http
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, ct_flw_http_mthd, djit, ct_state_ttl
- Top normal-pushing features: swin, dwin, dinpkt, proto_tcp, ct_srv_dst

Rule-based baseline summary:
alert_004 is a high-confidence false-positive alert candidate from `task_2_exploits`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `ct_srv_dst`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_005

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_005
- Case type for evaluation: true_positive
- Evaluated task: task_3_fuzzers
- True category in dataset: Fuzzers
- Model attack score: 1.0000
- Protocol: tcp
- Service: -
- State: FIN

Model explanation:
- Top attack-pushing features: djit, dttl, sjit, sttl, ct_state_ttl
- Top normal-pushing features: swin, dwin, proto_tcp, service_-, dinpkt

Rule-based baseline summary:
alert_005 is a high-confidence confirmed attack-like alert from `task_3_fuzzers`. The model predicted Attack with score 1.0000. The underlying category is `Fuzzers`. The strongest attack-pushing features were `djit`, `dttl`, `sjit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `proto_tcp`, `service_-`, and `dinpkt`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_006

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_006
- Case type for evaluation: false_positive
- Evaluated task: task_3_fuzzers
- True category in dataset: Normal
- Model attack score: 1.0000
- Protocol: tcp
- Service: -
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, djit, sttl, ct_state_ttl
- Top normal-pushing features: swin, dwin, dinpkt, proto_tcp, service_-

Rule-based baseline summary:
alert_006 is a high-confidence false-positive alert candidate from `task_3_fuzzers`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `service_-`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_007

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_007
- Case type for evaluation: true_positive
- Evaluated task: task_4_dos
- True category in dataset: DoS
- Model attack score: 1.0000
- Protocol: tcp
- Service: smtp
- State: FIN

Model explanation:
- Top attack-pushing features: sbytes, sloss, dttl, dpkts, service_smtp
- Top normal-pushing features: spkts, swin, dwin, smean, proto_tcp

Rule-based baseline summary:
alert_007 is a high-confidence confirmed attack-like alert from `task_4_dos`. The model predicted Attack with score 1.0000. The underlying category is `DoS`. The strongest attack-pushing features were `sbytes`, `sloss`, `dttl`, `dpkts`, and `service_smtp`, suggesting that the model focused on TTL/state-count behavior, packet or byte-volume behavior, packet-loss behavior, and service/protocol behavior. The strongest normal-pushing features were `spkts`, `swin`, `dwin`, `smean`, and `proto_tcp`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_008

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_008
- Case type for evaluation: false_positive
- Evaluated task: task_4_dos
- True category in dataset: Normal
- Model attack score: 1.0000
- Protocol: tcp
- Service: http
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, ct_flw_http_mthd, djit, ct_state_ttl
- Top normal-pushing features: swin, dwin, dinpkt, proto_tcp, sinpkt

Rule-based baseline summary:
alert_008 is a high-confidence false-positive alert candidate from `task_4_dos`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `sinpkt`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_009

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_009
- Case type for evaluation: true_positive
- Evaluated task: task_5_reconnaissance
- True category in dataset: Reconnaissance
- Model attack score: 1.0000
- Protocol: tcp
- Service: http
- State: FIN

Model explanation:
- Top attack-pushing features: dttl, dmean, ct_flw_http_mthd, dpkts, ct_state_ttl
- Top normal-pushing features: swin, dwin, proto_tcp, dbytes, service_http

Rule-based baseline summary:
alert_009 is a high-confidence confirmed attack-like alert from `task_5_reconnaissance`. The model predicted Attack with score 1.0000. The underlying category is `Reconnaissance`. The strongest attack-pushing features were `dttl`, `dmean`, `ct_flw_http_mthd`, `dpkts`, and `ct_state_ttl`, suggesting that the model focused on TTL/state-count behavior, and packet or byte-volume behavior. The strongest normal-pushing features were `swin`, `dwin`, `proto_tcp`, `dbytes`, and `service_http`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_010

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_010
- Case type for evaluation: false_positive
- Evaluated task: task_5_reconnaissance
- True category in dataset: Normal
- Model attack score: 1.0000
- Protocol: tcp
- Service: http
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, djit, ct_flw_http_mthd, ct_state_ttl
- Top normal-pushing features: swin, dwin, dinpkt, proto_tcp, sinpkt

Rule-based baseline summary:
alert_010 is a high-confidence false-positive alert candidate from `task_5_reconnaissance`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `ct_flw_http_mthd`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `sinpkt`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_011

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_011
- Case type for evaluation: true_positive
- Evaluated task: task_6_rare_attacks
- True category in dataset: Analysis
- Model attack score: 1.0000
- Protocol: tcp
- Service: http
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, ct_flw_http_mthd, djit, ct_state_ttl
- Top normal-pushing features: swin, dwin, dinpkt, proto_tcp, service_http

Rule-based baseline summary:
alert_011 is a high-confidence confirmed attack-like alert from `task_6_rare_attacks`. The model predicted Attack with score 1.0000. The underlying category is `Analysis`. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `service_http`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```

---

## alert_012

### System Message

You are a careful SOC analyst. Write concise, factual alert summaries. Do not claim certainty beyond the evidence. Distinguish model evidence from confirmed malicious behavior. Use plain language suitable for a security operations analyst.

### User Prompt

```text
Write a SOC analyst summary for the following model-generated alert.

Alert metadata:
- Alert ID: alert_012
- Case type for evaluation: false_positive
- Evaluated task: task_6_rare_attacks
- True category in dataset: Normal
- Model attack score: 1.0000
- Protocol: tcp
- Service: -
- State: FIN

Model explanation:
- Top attack-pushing features: sjit, dttl, djit, sttl, ct_state_ttl
- Top normal-pushing features: dinpkt, swin, dwin, proto_tcp, service_-

Rule-based baseline summary:
alert_012 is a high-confidence false-positive alert candidate from `task_6_rare_attacks`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `dinpkt`, `swin`, `dwin`, `proto_tcp`, and `service_-`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

Write:
1. A one-sentence alert summary.
2. A short explanation of the main model evidence.
3. A recommended analyst action.
4. A caveat that this is model-specific evidence, not proof of malicious activity.

Keep the response concise and avoid hype.
```
