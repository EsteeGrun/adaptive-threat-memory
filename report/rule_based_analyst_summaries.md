# Rule-Based Analyst Summaries

Model: Version 2 Random Replay SGD

This report converts local alert explanations into SOC-style analyst summaries.

These summaries are rule-based, not LLM-generated. They provide a reproducible baseline before adding an LLM layer.

Each summary uses the alert score, task, true category, top attack-pushing features, top normal-pushing features, and a suggested review action.

---

## alert_001 — true_positive

- Task: `task_1_generic`
- True category: `Generic`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `-` / `FIN`

### Short Summary

alert_001: high-confidence Attack prediction. Top attack drivers: dpkts, dloss, dttl, dmean, ct_state_ttl.

### Analyst Summary

alert_001 is a high-confidence confirmed attack-like alert from `task_1_generic`. The model predicted Attack with score 1.0000. The underlying category is `Generic`. The strongest attack-pushing features were `dpkts`, `dloss`, `dttl`, `dmean`, and `ct_state_ttl`, suggesting that the model focused on TTL/state-count behavior, packet or byte-volume behavior, and packet-loss behavior. The strongest normal-pushing features were `dbytes`, `spkts`, `swin`, `dwin`, and `proto_tcp`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

---

## alert_002 — false_positive

- Task: `task_1_generic`
- True category: `Normal`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `-` / `FIN`

### Short Summary

alert_002: high-confidence Attack prediction. Top attack drivers: sjit, dttl, djit, sttl, ct_state_ttl.

### Analyst Summary

alert_002 is a high-confidence false-positive alert candidate from `task_1_generic`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `dinpkt`, `swin`, `dwin`, `proto_tcp`, and `service_-`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

---

## alert_003 — true_positive

- Task: `task_2_exploits`
- True category: `Exploits`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `smtp` / `CON`

### Short Summary

alert_003: high-confidence Attack prediction. Top attack drivers: sbytes, sloss, dttl, dpkts, ct_state_ttl.

### Analyst Summary

alert_003 is a high-confidence confirmed attack-like alert from `task_2_exploits`. The model predicted Attack with score 1.0000. The underlying category is `Exploits`. The strongest attack-pushing features were `sbytes`, `sloss`, `dttl`, `dpkts`, and `ct_state_ttl`, suggesting that the model focused on TTL/state-count behavior, packet or byte-volume behavior, and packet-loss behavior. The strongest normal-pushing features were `spkts`, `swin`, `dwin`, `smean`, and `proto_tcp`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

---

## alert_004 — false_positive

- Task: `task_2_exploits`
- True category: `Normal`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `http` / `FIN`

### Short Summary

alert_004: high-confidence Attack prediction. Top attack drivers: sjit, dttl, ct_flw_http_mthd, djit, ct_state_ttl.

### Analyst Summary

alert_004 is a high-confidence false-positive alert candidate from `task_2_exploits`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `ct_srv_dst`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

---

## alert_005 — true_positive

- Task: `task_3_fuzzers`
- True category: `Fuzzers`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `-` / `FIN`

### Short Summary

alert_005: high-confidence Attack prediction. Top attack drivers: djit, dttl, sjit, sttl, ct_state_ttl.

### Analyst Summary

alert_005 is a high-confidence confirmed attack-like alert from `task_3_fuzzers`. The model predicted Attack with score 1.0000. The underlying category is `Fuzzers`. The strongest attack-pushing features were `djit`, `dttl`, `sjit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `proto_tcp`, `service_-`, and `dinpkt`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

---

## alert_006 — false_positive

- Task: `task_3_fuzzers`
- True category: `Normal`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `-` / `FIN`

### Short Summary

alert_006: high-confidence Attack prediction. Top attack drivers: sjit, dttl, djit, sttl, ct_state_ttl.

### Analyst Summary

alert_006 is a high-confidence false-positive alert candidate from `task_3_fuzzers`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `service_-`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

---

## alert_007 — true_positive

- Task: `task_4_dos`
- True category: `DoS`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `smtp` / `FIN`

### Short Summary

alert_007: high-confidence Attack prediction. Top attack drivers: sbytes, sloss, dttl, dpkts, service_smtp.

### Analyst Summary

alert_007 is a high-confidence confirmed attack-like alert from `task_4_dos`. The model predicted Attack with score 1.0000. The underlying category is `DoS`. The strongest attack-pushing features were `sbytes`, `sloss`, `dttl`, `dpkts`, and `service_smtp`, suggesting that the model focused on TTL/state-count behavior, packet or byte-volume behavior, packet-loss behavior, and service/protocol behavior. The strongest normal-pushing features were `spkts`, `swin`, `dwin`, `smean`, and `proto_tcp`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

---

## alert_008 — false_positive

- Task: `task_4_dos`
- True category: `Normal`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `http` / `FIN`

### Short Summary

alert_008: high-confidence Attack prediction. Top attack drivers: sjit, dttl, ct_flw_http_mthd, djit, ct_state_ttl.

### Analyst Summary

alert_008 is a high-confidence false-positive alert candidate from `task_4_dos`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `sinpkt`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

---

## alert_009 — true_positive

- Task: `task_5_reconnaissance`
- True category: `Reconnaissance`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `http` / `FIN`

### Short Summary

alert_009: high-confidence Attack prediction. Top attack drivers: dttl, dmean, ct_flw_http_mthd, dpkts, ct_state_ttl.

### Analyst Summary

alert_009 is a high-confidence confirmed attack-like alert from `task_5_reconnaissance`. The model predicted Attack with score 1.0000. The underlying category is `Reconnaissance`. The strongest attack-pushing features were `dttl`, `dmean`, `ct_flw_http_mthd`, `dpkts`, and `ct_state_ttl`, suggesting that the model focused on TTL/state-count behavior, and packet or byte-volume behavior. The strongest normal-pushing features were `swin`, `dwin`, `proto_tcp`, `dbytes`, and `service_http`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

---

## alert_010 — false_positive

- Task: `task_5_reconnaissance`
- True category: `Normal`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `http` / `FIN`

### Short Summary

alert_010: high-confidence Attack prediction. Top attack drivers: sjit, dttl, djit, ct_flw_http_mthd, ct_state_ttl.

### Analyst Summary

alert_010 is a high-confidence false-positive alert candidate from `task_5_reconnaissance`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `ct_flw_http_mthd`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `sinpkt`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.

---

## alert_011 — true_positive

- Task: `task_6_rare_attacks`
- True category: `Analysis`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `http` / `FIN`

### Short Summary

alert_011: high-confidence Attack prediction. Top attack drivers: sjit, dttl, ct_flw_http_mthd, djit, ct_state_ttl.

### Analyst Summary

alert_011 is a high-confidence confirmed attack-like alert from `task_6_rare_attacks`. The model predicted Attack with score 1.0000. The underlying category is `Analysis`. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `swin`, `dwin`, `dinpkt`, `proto_tcp`, and `service_http`. Review as a likely malicious or attack-like flow. Prioritize inspection of the top attack-pushing fields and compare them against surrounding flows from the same source, destination, service, and time window.

---

## alert_012 — false_positive

- Task: `task_6_rare_attacks`
- True category: `Normal`
- Attack score: `1.0000`
- Proto/service/state: `tcp` / `-` / `FIN`

### Short Summary

alert_012: high-confidence Attack prediction. Top attack drivers: sjit, dttl, djit, sttl, ct_state_ttl.

### Analyst Summary

alert_012 is a high-confidence false-positive alert candidate from `task_6_rare_attacks`. The model predicted Attack with score 1.0000. The underlying category is `Normal`. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, and `ct_state_ttl`, suggesting that the model focused on timing or jitter behavior, and TTL/state-count behavior. The strongest normal-pushing features were `dinpkt`, `swin`, `dwin`, `proto_tcp`, and `service_-`. Review as a likely false alarm candidate. The model strongly associated this normal flow with attack-like behavior, so this case is useful for threshold tuning, calibration, and false-positive reduction.
