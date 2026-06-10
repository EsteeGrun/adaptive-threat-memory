# Local Alert Explanations

Model: Version 2 Random Replay SGD

These explanations are coefficient-based local explanations for a linear model.
For each alert, contribution = transformed feature value × model coefficient.

Positive contributions push the prediction toward Attack.
Negative contributions push the prediction toward Normal.

These are model-specific explanations, not causal explanations.

---

## alert_001 — true_positive

- Evaluated on: `task_1_generic`
- True label: `1`
- Attack category: `Generic`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `-`
- state: `FIN`
- dur: `41.915348`
- sbytes: `24148`
- dbytes: `4608159`
- rate: `92.925388`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| dpkts | dpkts | 29.4816 | 2.3062 | 67.9891 |
| dloss | dloss | 30.5598 | 1.5996 | 48.8826 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| dmean | dmean | 5.3994 | 1.5347 | 8.2863 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| dur | dur | 6.9880 | 0.2795 | 1.9533 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.1717 | 2.1626 | 0.3713 |
| sbytes | sbytes | 0.1482 | 1.9587 | 0.2903 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| dbytes | dbytes | 30.9074 | -1.9858 | -61.3771 |
| spkts | spkts | 4.1852 | -2.9657 | -12.4123 |
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| service_- | service | 1.0000 | -3.0279 | -3.0279 |
| dload | dload | 0.3649 | -5.5593 | -2.0283 |
| ct_srv_dst | ct_srv_dst | 0.2756 | -2.0943 | -0.5772 |
| tcprtt | tcprtt | 1.3943 | -0.4025 | -0.5612 |
| synack | synack | 1.0805 | -0.4596 | -0.4967 |

### Analyst-style interpretation

This alert was correctly classified as an attack. The strongest model-specific evidence came from features such as `dpkts`, `dloss`, `dttl`, `dmean`, `ct_state_ttl`.

---

## alert_002 — false_positive

- Evaluated on: `task_1_generic`
- True label: `0`
- Attack category: `Normal`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `-`
- state: `FIN`
- dur: `0.629868`
- sbytes: `534`
- dbytes: `268`
- rate: `23.814515`
- sttl: `254`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 22.5175 | 1.8160 | 40.8920 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| djit | djit | 10.1400 | 0.8001 | 8.1127 |
| sttl | sttl | 2.4800 | 1.2090 | 2.9984 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.3434 | 2.1626 | 0.7426 |
| dmean | dmean | 0.1772 | 1.5347 | 0.2720 |
| ct_src_dport_ltm | ct_src_dport_ltm | 0.2451 | 0.7512 | 0.1841 |
| dtcpb | dtcpb | 0.5707 | 0.2841 | 0.1621 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| dinpkt | dinpkt | 17.2438 | -0.7660 | -13.2095 |
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| service_- | service | 1.0000 | -3.0279 | -3.0279 |
| sinpkt | sinpkt | 1.6278 | -1.0570 | -1.7206 |
| synack | synack | 1.5264 | -0.4596 | -0.7016 |
| tcprtt | tcprtt | 1.6006 | -0.4025 | -0.6443 |
| ct_srv_dst | ct_srv_dst | 0.2756 | -2.0943 | -0.5772 |
| ct_dst_src_ltm | ct_dst_src_ltm | 0.2695 | -1.7584 | -0.4740 |

### Analyst-style interpretation

This alert was a false positive: the model classified normal traffic as attack. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, `ct_state_ttl`. This type of case is useful for studying analyst workload and false-alarm behavior.

---

## alert_003 — true_positive

- Evaluated on: `task_2_exploits`
- True label: `1`
- Attack category: `Exploits`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `smtp`
- state: `CON`
- dur: `59.989513`
- sbytes: `8457221`
- dbytes: `42150`
- rate: `121.604587`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sbytes | sbytes | 51.9097 | 1.9587 | 101.6740 |
| sloss | sloss | 51.5027 | 1.6930 | 87.1960 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| dpkts | dpkts | 8.4584 | 2.3062 | 19.5064 |
| ct_state_ttl | ct_state_ttl | 3.0250 | 2.0994 | 6.3507 |
| service_smtp | service | 1.0000 | 3.1119 | 3.1119 |
| dur | dur | 10.0013 | 0.2795 | 2.7955 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.1717 | 2.1626 | 0.3713 |
| dmean | dmean | 0.1733 | 1.5347 | 0.2659 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| spkts | spkts | 49.4420 | -2.9657 | -146.6314 |
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| smean | smean | 6.5098 | -0.6044 | -3.9346 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| state_CON | state | 1.0000 | -3.1774 | -3.1774 |
| synack | synack | 2.0373 | -0.4596 | -0.9364 |
| tcprtt | tcprtt | 1.8156 | -0.4025 | -0.7308 |
| stcpb | stcpb | 2.1635 | -0.2761 | -0.5974 |
| dbytes | dbytes | 0.2827 | -1.9858 | -0.5614 |

### Analyst-style interpretation

This alert was correctly classified as an attack. The strongest model-specific evidence came from features such as `sbytes`, `sloss`, `dttl`, `dpkts`, `ct_state_ttl`.

---

## alert_004 — false_positive

- Evaluated on: `task_2_exploits`
- True label: `0`
- Attack category: `Normal`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `http`
- state: `FIN`
- dur: `0.571399`
- sbytes: `810`
- dbytes: `1090`
- rate: `29.751541`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 19.1414 | 1.8160 | 34.7610 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| ct_flw_http_mthd | ct_flw_http_mthd | 13.4982 | 0.5955 | 8.0379 |
| djit | djit | 7.6541 | 0.8001 | 6.1238 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.5151 | 2.1626 | 1.1140 |
| dmean | dmean | 0.5356 | 1.5347 | 0.8220 |
| dtcpb | dtcpb | 2.7931 | 0.2841 | 0.7936 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| dinpkt | dinpkt | 11.0047 | -0.7660 | -8.4301 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| ct_srv_dst | ct_srv_dst | 0.9187 | -2.0943 | -1.9239 |
| ct_dst_src_ltm | ct_dst_src_ltm | 0.8985 | -1.7584 | -1.5798 |
| sinpkt | sinpkt | 1.3848 | -1.0570 | -1.4637 |
| service_http | service | 1.0000 | -1.2743 | -1.2743 |
| stcpb | stcpb | 2.9004 | -0.2761 | -0.8009 |
| synack | synack | 0.8752 | -0.4596 | -0.4023 |

### Analyst-style interpretation

This alert was a false positive: the model classified normal traffic as attack. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, `ct_state_ttl`. This type of case is useful for studying analyst workload and false-alarm behavior.

---

## alert_005 — true_positive

- Evaluated on: `task_3_fuzzers`
- True label: `1`
- Attack category: `Fuzzers`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `-`
- state: `FIN`
- dur: `32.022003`
- sbytes: `1442`
- dbytes: `1522`
- rate: `1.092998`
- sttl: `254`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| djit | djit | 57.8806 | 0.8001 | 46.3085 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| sjit | sjit | 4.8484 | 1.8160 | 8.8047 |
| sttl | sttl | 2.4800 | 1.2090 | 2.9984 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| dur | dur | 5.3386 | 0.2795 | 1.4922 |
| dtcpb | dtcpb | 2.6197 | 0.2841 | 0.7443 |
| dmean | dmean | 0.3348 | 1.5347 | 0.5137 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.1717 | 2.1626 | 0.3713 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| service_- | service | 1.0000 | -3.0279 | -3.0279 |
| dinpkt | dinpkt | 1.7350 | -0.7660 | -1.3291 |
| ct_srv_dst | ct_srv_dst | 0.2756 | -2.0943 | -0.5772 |
| stcpb | stcpb | 1.5196 | -0.2761 | -0.4196 |
| spkts | spkts | 0.1405 | -2.9657 | -0.4168 |
| synack | synack | 0.8920 | -0.4596 | -0.4100 |
| tcprtt | tcprtt | 1.0091 | -0.4025 | -0.4062 |

### Analyst-style interpretation

This alert was correctly classified as an attack. The strongest model-specific evidence came from features such as `djit`, `dttl`, `sjit`, `sttl`, `ct_state_ttl`.

---

## alert_006 — false_positive

- Evaluated on: `task_3_fuzzers`
- True label: `0`
- Attack category: `Normal`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `-`
- state: `FIN`
- dur: `1.104199`
- sbytes: `6186`
- dbytes: `556`
- rate: `26.263381`
- sttl: `254`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 16.7129 | 1.8160 | 30.3508 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| djit | djit | 8.5637 | 0.8001 | 6.8516 |
| sttl | sttl | 2.4800 | 1.2090 | 2.9984 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.3434 | 2.1626 | 0.7426 |
| dtcpb | dtcpb | 1.4573 | 0.2841 | 0.4141 |
| dmean | dmean | 0.2205 | 1.5347 | 0.3385 |
| dpkts | dpkts | 0.0877 | 2.3062 | 0.2023 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| dinpkt | dinpkt | 10.9036 | -0.7660 | -8.3526 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| service_- | service | 1.0000 | -3.0279 | -3.0279 |
| smean | smean | 1.5056 | -0.6044 | -0.9100 |
| sinpkt | sinpkt | 0.8576 | -1.0570 | -0.9065 |
| spkts | spkts | 0.1562 | -2.9657 | -0.4631 |
| synack | synack | 0.9643 | -0.4596 | -0.4432 |
| tcprtt | tcprtt | 1.0517 | -0.4025 | -0.4233 |

### Analyst-style interpretation

This alert was a false positive: the model classified normal traffic as attack. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, `ct_state_ttl`. This type of case is useful for studying analyst workload and false-alarm behavior.

---

## alert_007 — true_positive

- Evaluated on: `task_4_dos`
- True label: `1`
- Attack category: `DoS`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `smtp`
- state: `FIN`
- dur: `55.074406`
- sbytes: `10187247`
- dbytes: `51218`
- rate: `160.818803`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sbytes | sbytes | 62.5285 | 1.9587 | 122.4727 |
| sloss | sloss | 62.4739 | 1.6930 | 105.7706 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| dpkts | dpkts | 10.3010 | 2.3062 | 23.7557 |
| service_smtp | service | 1.0000 | 3.1119 | 3.1119 |
| dur | dur | 9.1819 | 0.2795 | 2.5665 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.1717 | 2.1626 | 0.3713 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| spkts | spkts | 59.9988 | -2.9657 | -177.9400 |
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| smean | smean | 6.4611 | -0.6044 | -3.9051 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| dbytes | dbytes | 0.3435 | -1.9858 | -0.6822 |
| synack | synack | 1.1564 | -0.4596 | -0.5315 |
| tcprtt | tcprtt | 1.2481 | -0.4025 | -0.5023 |
| stcpb | stcpb | 1.6387 | -0.2761 | -0.4525 |
| ackdat | ackdat | 1.1772 | -0.2793 | -0.3287 |

### Analyst-style interpretation

This alert was correctly classified as an attack. The strongest model-specific evidence came from features such as `sbytes`, `sloss`, `dttl`, `dpkts`, `service_smtp`.

---

## alert_008 — false_positive

- Evaluated on: `task_4_dos`
- True label: `0`
- Attack category: `Normal`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `http`
- state: `FIN`
- dur: `0.695555`
- sbytes: `912`
- dbytes: `1050`
- rate: `27.316317`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 20.1752 | 1.8160 | 36.6384 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| ct_flw_http_mthd | ct_flw_http_mthd | 13.4982 | 0.5955 | 8.0379 |
| djit | djit | 8.8289 | 0.8001 | 7.0637 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.5151 | 2.1626 | 1.1140 |
| dmean | dmean | 0.5159 | 1.5347 | 0.7918 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |
| dtcpb | dtcpb | 2.3860 | 0.2841 | 0.6779 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| dinpkt | dinpkt | 12.7020 | -0.7660 | -9.7304 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| sinpkt | sinpkt | 1.3329 | -1.0570 | -1.4088 |
| service_http | service | 1.0000 | -1.2743 | -1.2743 |
| ct_srv_dst | ct_srv_dst | 0.3675 | -2.0943 | -0.7696 |
| ct_dst_src_ltm | ct_dst_src_ltm | 0.3594 | -1.7584 | -0.6319 |
| synack | synack | 1.2015 | -0.4596 | -0.5523 |
| stcpb | stcpb | 1.9388 | -0.2761 | -0.5354 |

### Analyst-style interpretation

This alert was a false positive: the model classified normal traffic as attack. The strongest attack-pushing features were `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, `ct_state_ttl`. This type of case is useful for studying analyst workload and false-alarm behavior.

---

## alert_009 — true_positive

- Evaluated on: `task_5_reconnaissance`
- True label: `1`
- Attack category: `Reconnaissance`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `http`
- state: `FIN`
- dur: `3.239451`
- sbytes: `3322`
- dbytes: `168722`
- rate: `49.69978`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| dmean | dmean | 5.1907 | 1.5347 | 7.9660 |
| ct_flw_http_mthd | ct_flw_http_mthd | 5.9992 | 0.5955 | 3.5724 |
| dpkts | dpkts | 1.1231 | 2.3062 | 2.5901 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| dloss | dloss | 1.1305 | 1.5996 | 1.8083 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| dtcpb | dtcpb | 2.6589 | 0.2841 | 0.7554 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.3434 | 2.1626 | 0.7426 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| dbytes | dbytes | 1.1316 | -1.9858 | -2.2472 |
| service_http | service | 1.0000 | -1.2743 | -1.2743 |
| ct_srv_dst | ct_srv_dst | 0.4593 | -2.0943 | -0.9620 |
| dload | dload | 0.1715 | -5.5593 | -0.9537 |
| spkts | spkts | 0.2655 | -2.9657 | -0.7873 |
| ct_dst_src_ltm | ct_dst_src_ltm | 0.3594 | -1.7584 | -0.6319 |
| stcpb | stcpb | 1.8499 | -0.2761 | -0.5108 |

### Analyst-style interpretation

This alert was correctly classified as an attack. The strongest model-specific evidence came from features such as `dttl`, `dmean`, `ct_flw_http_mthd`, `dpkts`, `ct_state_ttl`.

---

## alert_010 — false_positive

- Evaluated on: `task_5_reconnaissance`
- True label: `0`
- Attack category: `Normal`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `http`
- state: `FIN`
- dur: `0.662717`
- sbytes: `846`
- dbytes: `1088`
- rate: `25.651976`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 22.3546 | 1.8160 | 40.5962 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| djit | djit | 8.9387 | 0.8001 | 7.1516 |
| ct_flw_http_mthd | ct_flw_http_mthd | 5.9992 | 0.5955 | 3.5724 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| dmean | dmean | 0.5356 | 1.5347 | 0.8220 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.3434 | 2.1626 | 0.7426 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |
| dtcpb | dtcpb | 2.0220 | 0.2841 | 0.5745 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| dinpkt | dinpkt | 12.8471 | -0.7660 | -9.8415 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| sinpkt | sinpkt | 1.6173 | -1.0570 | -1.7094 |
| service_http | service | 1.0000 | -1.2743 | -1.2743 |
| ct_srv_dst | ct_srv_dst | 0.2756 | -2.0943 | -0.5772 |
| tcprtt | tcprtt | 1.2766 | -0.4025 | -0.5138 |
| ct_dst_src_ltm | ct_dst_src_ltm | 0.2695 | -1.7584 | -0.4740 |
| ackdat | ackdat | 1.5248 | -0.2793 | -0.4258 |

### Analyst-style interpretation

This alert was a false positive: the model classified normal traffic as attack. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `ct_flw_http_mthd`, `ct_state_ttl`. This type of case is useful for studying analyst workload and false-alarm behavior.

---

## alert_011 — true_positive

- Evaluated on: `task_6_rare_attacks`
- True label: `1`
- Attack category: `Analysis`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `http`
- state: `FIN`
- dur: `0.589385`
- sbytes: `832`
- dbytes: `1282`
- rate: `28.843626`
- sttl: `62`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 13.9107 | 1.8160 | 25.2619 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| ct_flw_http_mthd | ct_flw_http_mthd | 37.4951 | 0.5955 | 22.3274 |
| djit | djit | 5.5643 | 0.8001 | 4.4518 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.8585 | 2.1626 | 1.8566 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| dmean | dmean | 0.6301 | 1.5347 | 0.9670 |
| dtcpb | dtcpb | 3.1045 | 0.2841 | 0.8821 |
| sttl | sttl | 0.6054 | 1.2090 | 0.7319 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| dinpkt | dinpkt | 8.0147 | -0.7660 | -6.1396 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| service_http | service | 1.0000 | -1.2743 | -1.2743 |
| ct_srv_dst | ct_srv_dst | 0.5512 | -2.0943 | -1.1544 |
| sinpkt | sinpkt | 1.0089 | -1.0570 | -1.0664 |
| ct_dst_src_ltm | ct_dst_src_ltm | 0.5391 | -1.7584 | -0.9479 |
| stcpb | stcpb | 2.1121 | -0.2761 | -0.5832 |
| tcprtt | tcprtt | 1.4313 | -0.4025 | -0.5761 |

### Analyst-style interpretation

This alert was correctly classified as an attack. The strongest model-specific evidence came from features such as `sjit`, `dttl`, `ct_flw_http_mthd`, `djit`, `ct_state_ttl`.

---

## alert_012 — false_positive

- Evaluated on: `task_6_rare_attacks`
- True label: `0`
- Attack category: `Normal`
- Predicted label: `Attack`
- Attack probability: `1.0000`

### Raw network-flow fields

- proto: `tcp`
- service: `-`
- state: `FIN`
- dur: `0.841166`
- sbytes: `2516`
- dbytes: `268`
- rate: `17.832389`
- sttl: `254`
- dttl: `252`

### Top features pushing toward Attack

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| sjit | sjit | 22.5978 | 1.8160 | 41.0379 |
| dttl | dttl | 2.2338 | 11.0373 | 24.6552 |
| djit | djit | 10.1732 | 0.8001 | 8.1392 |
| sttl | sttl | 2.4800 | 1.2090 | 2.9984 |
| ct_state_ttl | ct_state_ttl | 1.0083 | 2.0994 | 2.1169 |
| state_FIN | state | 1.0000 | 1.5447 | 1.5447 |
| ct_dst_sport_ltm | ct_dst_sport_ltm | 0.3434 | 2.1626 | 0.7426 |
| dmean | dmean | 0.1772 | 1.5347 | 0.2720 |
| ct_src_dport_ltm | ct_src_dport_ltm | 0.2451 | 0.7512 | 0.1841 |
| ct_dst_ltm | ct_dst_ltm | 0.2447 | 0.6370 | 0.1559 |

### Top features pushing toward Normal

| Feature | Original Feature | Value | Coefficient | Contribution |
|---|---|---:|---:|---:|
| dinpkt | dinpkt | 17.3380 | -0.7660 | -13.2817 |
| swin | swin | 2.0020 | -6.1313 | -12.2750 |
| dwin | dwin | 2.0041 | -4.9117 | -9.8436 |
| proto_tcp | proto | 1.0000 | -3.7431 | -3.7431 |
| service_- | service | 1.0000 | -3.0279 | -3.0279 |
| sinpkt | sinpkt | 1.6373 | -1.0570 | -1.7306 |
| synack | synack | 2.2874 | -0.4596 | -1.0514 |
| tcprtt | tcprtt | 1.9753 | -0.4025 | -0.7951 |
| smean | smean | 1.2279 | -0.6044 | -0.7421 |
| ct_srv_dst | ct_srv_dst | 0.2756 | -2.0943 | -0.5772 |

### Analyst-style interpretation

This alert was a false positive: the model classified normal traffic as attack. The strongest attack-pushing features were `sjit`, `dttl`, `djit`, `sttl`, `ct_state_ttl`. This type of case is useful for studying analyst workload and false-alarm behavior.
