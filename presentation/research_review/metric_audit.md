# Audit of published confusion-matrix counts

Derived from manually transcribed figures in the user-supplied PDF. Blank cells are zero. These are arithmetic checks, not model reproductions. The source images are saved in evidence/ for checking the transcription.

| Dataset | Figure; PDF page | Figure accuracy | Table accuracy | Macro P | Macro R | Macro F1 | H(Macro P, Macro R) |
|---|---|---:|---:|---:|---:|---:|---:|
| Bot-IoT | Fig. 12; p. 14 | 0.983155 | 0.9832 | 0.969960 | 0.972383 | 0.971153 | 0.971170 |
| ToN-IoT | Fig. 14; p. 15 | 0.995944 | 0.9959 | 0.978778 | 0.982187 | 0.980430 | 0.980479 |
| Gas Pipeline | Fig. 16; p. 15 | 0.989744 | 0.9897 | 0.984377 | 0.965008 | 0.974405 | 0.974596 |
| SWaT | Fig. 18; p. 16 | 0.999226 | 0.9992 | 0.996163 | 0.996886 | 0.996524 | 0.996524 |

## Bot-IoT

Total: 733,705; diagonal: 721,346.

| Class | Support | Correct | Recall | 95% Wilson interval (IID only) |
|---|---:|---:|---:|---|
| DDoS | 330,112 | 326,133 | 98.79% | 98.76–98.83% |
| DoS | 385,309 | 377,025 | 97.85% | 97.80–97.90% |
| Normal | 107 | 104 | 97.20% | 92.08–99.04% |
| Recon | 18,163 | 18,071 | 99.49% | 99.38–99.59% |
| Theft | 14 | 13 | 92.86% | 68.53–98.73% |

Binary collapse (all attacks merged; separate from attack-family classification):

```json
{
  "attack_recall": 0.9999945474224302,
  "attack_precision": 0.9999959105612483,
  "attack_f1": 0.9999952289913746,
  "benign_false_alarm_rate": 0.028037383177570093,
  "missed_attacks": 4
}
```

## ToN-IoT

Total: 138,313; diagonal: 137,752.

| Class | Support | Correct | Recall | 95% Wilson interval (IID only) |
|---|---:|---:|---:|---|
| Backdoor | 6,000 | 6,000 | 100.00% | 99.94–100.00% |
| DDoS | 6,000 | 5,876 | 97.93% | 97.54–98.26% |
| DoS | 6,000 | 5,944 | 99.07% | 98.79–99.28% |
| Injection | 6,000 | 5,811 | 96.85% | 96.38–97.26% |
| Mitm | 313 | 285 | 91.05% | 87.37–93.74% |
| Normal | 90,000 | 89,999 | 100.00% | 99.99–100.00% |
| Password | 6,000 | 5,940 | 99.00% | 98.72–99.22% |
| Ransomware | 6,000 | 6,000 | 100.00% | 99.94–100.00% |
| Scanning | 6,000 | 5,944 | 99.07% | 98.79–99.28% |
| Xss | 6,000 | 5,953 | 99.22% | 98.96–99.41% |

Binary collapse (all attacks merged; separate from attack-family classification):

```json
{
  "attack_recall": 1.0,
  "attack_precision": 0.9999793020656539,
  "attack_f1": 0.9999896509257247,
  "benign_false_alarm_rate": 1.1111111111111112e-05,
  "missed_attacks": 0
}
```

## Gas Pipeline

Total: 19,404; diagonal: 19,205.

| Class | Support | Correct | Recall | 95% Wilson interval (IID only) |
|---|---:|---:|---:|---|
| CMRI | 3,093 | 3,089 | 99.87% | 99.67–99.95% |
| DoS | 367 | 365 | 99.46% | 98.04–99.85% |
| MFCI | 115 | 106 | 92.17% | 85.79–95.83% |
| MPCI | 1,528 | 1,493 | 97.71% | 96.83–98.35% |
| MSCI | 156 | 147 | 94.23% | 89.40–96.94% |
| NMRI | 553 | 504 | 91.14% | 88.48–93.23% |
| Normal | 12,231 | 12,168 | 99.48% | 99.34–99.60% |
| Recon | 1,361 | 1,333 | 97.94% | 97.04–98.57% |

Binary collapse (all attacks merged; separate from attack-family classification):

```json
{
  "attack_recall": 0.986198243412798,
  "attack_precision": 0.9911727616645649,
  "attack_f1": 0.9886792452830189,
  "benign_false_alarm_rate": 0.0051508462104488595,
  "missed_attacks": 99
}
```

## SWaT

Total: 184,664; diagonal: 184,521.

| Class | Support | Correct | Recall | 95% Wilson interval (IID only) |
|---|---:|---:|---:|---|
| Attack | 10,924 | 10,861 | 99.42% | 99.26–99.55% |
| Normal | 173,740 | 173,660 | 99.95% | 99.94–99.96% |

Binary collapse (all attacks merged; separate from attack-family classification):

```json
{
  "attack_recall": 0.9942328817283046,
  "attack_precision": 0.9926880541083996,
  "attack_f1": 0.9934598673679396,
  "benign_false_alarm_rate": 0.0004604581558650858,
  "missed_attacks": 63
}
```

## Interpretation

All four figure accuracy values agree with their tables after rounding. Gas Pipeline's displayed matrix is eight-class, not binary. The accompanying prose describes binary ability, but the figure actually evaluates attack-family classification.

Across the four figures, the reported P/R/F1 values are consistent with macro-averaged precision, recall, and per-class F1 within 0.0001 (rounding/truncation scale). The paper does not explicitly state this aggregation. This is a numerical inference, not access to its code. Use mean(per-class F1), not H(macro P, macro R), in the project.

Attack-family mistakes are not automatically missed intrusions: for example, TON_IoT MITM mistakes in Fig. 14 all go to other attack families; none go to Normal. Distinguish class recall from binary attack recall in new experiments.

The Wilson intervals only illustrate how little evidence a class with 14 samples provides. Flow dependence and selection bias are not covered; use independent capture/session blocks for the project's uncertainty estimates.
