# Independent audit of BPSO-AHDL-IDS and SOL's review

Date: 4 November 2026. Scope: original-paper analysis, independent arithmetic, selected primary-source verification, and assessment of the proposed research direction. No dataset experiment or model training was performed.

## Verdict

SOL was largely correct about the paper's objective, numerical results, rare-class supports, missing deployment measurements, and reproducibility gaps. Its proposal is a plausible experiment, but the evidence does not establish it as the best project or as a novel publishable method. SOL did explicitly qualify novelty and numerical improvement targets; those qualifications should be retained.

The more serious issues are the experimental comparison protocol, statistical inference, unspecified temporal representation, and inconsistent implementation descriptions. Improving the published headline accuracy before resolving those issues would be a weak research foundation.

## Audit procedure

- Extracted the original PDF text afresh and revisited its objective, algorithms, preprocessing, experimental settings, results, references, and conclusion.
- Rendered original PDF pages 7–9 and 14–16 afresh. Visually checked the four confusion matrices, Tables IV–VIII, encoding figure, and pseudocode.
- Independently added diagonal/error counts and reconstructed the Friedman calculation. The new script does not import SOL's metric functions.
- Rechecked primary records/text for the central novelty-overlap references. Some publisher HTML requests were rate-limited; indexed publisher passages were available. Verifying existence and stated methods does not verify a paper's experimental results.

Code: [astra_independent_checks.py](astra_independent_checks.py). Numerical output: [astra_independent_checks.json](astra_independent_checks.json).

Page references below are PDF page numbers; printed page = PDF page + 15858.

## What SOL got right

| Claim | Independent assessment |
|---|---|
| The outer objective maximizes validation F1 only | Confirmed: Section IV, Eq. 13, pages 5–6. No explicit energy/latency/memory objective. |
| The authors admit insufficient lightweightness | Confirmed: Section V.E, page 10. Conclusion, page 17, proposes model parameter count as a future objective. |
| About 600 candidate evaluations | Correct nominal count: 20×30, or 30×20 for SWaT. Algorithm 1 evaluates each current particle once per generation. Unique architectures and actual training reuse remain unspecified. |
| Four GPUs describe the experiment, not a proven inference requirement | Correct. Their use does not quantify search energy or establish necessary deployment hardware. |
| Exact split/preprocessing/sequence details are insufficiently documented | Confirmed reporting gap. This is not proof of leakage or random splitting. |
| No demonstrated cross-dataset transfer or explicit unseen-family evaluation | Correct. Separately searching a model on each dataset supports applicability of the procedure, not transfer of the learned detector. |
| Rare-class counts and recalls | Correct: MITM 285/313; Theft 13/14; NMRI 504/553. |
| Gas Pipeline's displayed matrix is multiclass | Correct: Fig. 16 has eight classes. Nearby binary wording is inconsistent with that presentation. |
| Confusion-matrix accuracies agree with published tables | Confirmed independently below. |

| Dataset | Correct / total in displayed figure | Recomputed accuracy | Paper accuracy |
|---|---:|---:|---:|
| Bot-IoT | 721346 / 733705 | 98.315536% | 98.32% |
| ToN-IoT | 137752 / 138313 | 99.594398% | 99.59% |
| Gas Pipeline | 19205 / 19404 | 98.974438% | 98.97% |
| SWaT | 184521 / 184664 | 99.922562% | 99.92% |

This checks arithmetic consistency, not whether the experiments generalize or whether the training/test pipeline was correct.

## Stronger findings from the independent audit

### 1. Table V's significance claim has a reproducible methodological problem

Using the four columns of Table IV as four blocks and the nine algorithms as treatments gives these mean ranks:

SVM 8.25; RNN 6.125; LSTM 3.75; NB 7.25; Bi-LSTM 2.5; CNN 4.625; VCDL 3.25; GA-CNN-IDS 7.75; BPSO-AHDL-IDS 1.5.

They exactly match Table V. Applying the tie-corrected Friedman statistic gives **25.503131524**, with eight degrees of freedom and **p = 0.001276835**, which rounds to the reported **0.0013**.

This strongly indicates that accuracy, precision, recall, and F1 on the same dataset were used as the four blocks. These are dependent summaries of the same predictions, with F1 derived from precision and recall at the class level. They are not independent experimental tasks/replications. Thus the displayed p-value does not provide the claimed kind of evidence for general algorithm superiority. In addition, an omnibus Friedman rejection alone does not prove that the best-ranked algorithm beats each particular competitor.

SOL noticed the ranks correspondence but did not reproduce the p-value. The new calculation makes this concern substantially stronger. The appropriate redesign uses a declared metric on independent tasks or a suitable paired evaluation within the deployment's independent sampling units. Repeated seeds measure training variability, but do not magically turn one test dataset into multiple independent datasets. See [Demšar, Statistical Comparisons of Classifiers over Multiple Data Sets](https://jmlr.org/papers/v7/demsar06a.html).

### 2. SWaT's reported metrics are not attack-positive metrics

Section VI.A defines TP using abnormal samples, which suggests attack-positive binary precision/recall. But Fig. 18 has TP=10861, FN=63, FP=80, TN=173660. Its arithmetic gives:

| Metric | Attack-positive | Macro average over Attack and Normal | Reported |
|---|---:|---:|---:|
| Precision | 99.268805% | 99.616270% | 99.62% |
| Recall | 99.423288% | 99.688621% | 99.69% |
| F1 | 99.345987% | 99.652416% | 99.65% |

The table is consistent with macro averaging, not the literal attack-positive definitions. This is a reporting/definition inconsistency, not arithmetic fabrication. SOL's macro-averaging inference was correct but did not emphasize the discrepancy with the binary definitions.

For comparison with other papers, verify metric convention, sampling unit, attack interval handling, and test partition. It is not established that every row in Table VIII follows the same convention. Do not claim a particular comparator used an incompatible convention without inspecting it.

### 3. Weak attack-family recall and missed attacks must remain separate

MITM: 285/313 = 91.05% family recall, but the remaining 28 go to other attack classes. Theft: 13/14 = 92.86% family recall, but the remaining sample is classified as DDoS. Neither example demonstrates a missed intrusion in the binary sense.

Gas Pipeline NMRI is different: 49 of 553 NMRI examples are classified Normal. Here the 91.14% family recall also reflects an actual detection miss rate for that family. NMRI is a better direct example for motivating protection against missed intrusions.

The original F1 values already closely reproduce macro F1, so proposing macro F1 instead of accuracy is not a new objective relative to this paper. A worst-class constraint or a specified false-negative cost would change the optimization problem. Rare does not automatically mean operationally critical; priority needs a stated threat model.

### 4. Several implementation descriptions disagree

These findings concern the document. Without author code they do not establish what implementation generated the results.

- **Search values:** Fig. 5 and the page-7 encoding example list batch sizes 256, 512, 1024, 2048; Fig. 11 reports 4096. The example lists CNN kernel counts up to 512; Fig. 17 includes 1024. The earlier ranges may be illustrative rather than final experimental ranges. Either way, the experimental search space is not unambiguously specified.
- **SWaT architecture:** Fig. 17 lists sigmoid for the first CNN in the parameter block but labels that activation ReLU in the drawn network. Its active LSTM parameter entry specifies tanh, whereas the drawn following activation is sigmoid. Exact reproduction requires choosing which representation is authoritative.
- **Velocity reset:** Eq. 19 resets out-of-range velocity to a random value in [0,1], whereas the explanatory prose describes drawing within [v_min,v_max]. Table III gives [-10,10]. These rules differ. Under the written [0,1] rule and sigmoid transfer, reset bits have P(1) between 0.5 and 0.7311, averaging about 0.6201 if reset values are uniform. Thus the reset is biased toward 1. This does not automatically make the algorithm invalid or force larger models, because encoded fields have different meanings; it is an unexamined implementation choice.
- **Illustrative scaling:** The prose gives v_max×(v/v_max) as a scaling example. This equals v and does not bound it. The authors say they chose random reset instead, so this error need not affect the implemented algorithm.
- **Final selection:** Algorithm 1 evaluates P_t, updates to P_(t+1), increments t, and then selects the best particle from P_t after the loop. Literally, that last population has not been evaluated by the loop. Returning stored gbest would resolve this ambiguity. Do not infer that the code actually returned an unevaluated model.
- **Dataset links:** Section VI.B swaps the Bot-IoT and ToN-IoT download URLs.

These are concrete reasons to maintain an implementation-decision log when reproducing the method. Correcting notation or obvious pseudocode issues alone would be a weak novelty claim.

### 5. Comparison-table provenance deserves more scrutiny

Table VI includes FedHealth, citing reference 70. The [original FedHealth record](https://arxiv.org/abs/1907.09173) describes wearable healthcare and activity-recognition applications. That does not make adaptation to IDS impossible, but an adaptation protocol and common evaluation are necessary to interpret the ToN-IoT score. The BPSO paper does not clearly supply that protocol.

More generally, a referenced architecture is not automatically a reproduced baseline. The result tables need common splits, features, tuning budgets, training information, label mapping, and metric definitions. The paper does not establish all of these for every row. This is not evidence that scores were fabricated or copied from unrelated tasks.

### 6. Temporal modelling remains a hypothesis to verify

An RNN can process time-ordered traffic windows, feature positions inside one record, or sequences of learned CNN activations. Those representations imply different semantics and inference costs. The paper's temporal motivation is stronger than its input/window specification.

A fair extension needs to show which temporal information is used, how samples are ordered, which data are available at decision time, and how sequence boundaries prevent leakage. Compare the hybrid against a capacity-matched CNN/MLP and a time-shuffled ablation before attributing gains to temporal reasoning.

## Verification of SOL's central related-work claims

| Work | Evidence rechecked | Assessment |
|---|---|---|
| MODEO-CNN, DOI 10.1109/TDSC.2025.3545363 | Base paper ref. 54 and [institutional publication record](https://scholars.ln.edu.hk/en/publications/multi-objective-discrete-extremal-optimization-of-variable-length/) | Real and directly relevant to automated lightweight design. A performance/complexity objective is not a fresh contribution by itself. |
| Diab et al., hardware-aware IoT IDS | [Author preprint](https://arxiv.org/abs/2512.02272) | Hardware-constrained CNN search and tree comparisons confirmed at abstract level; numerical findings were not independently reproduced. |
| Simioni et al., SAC 2025 early-exit IDS | [Author PDF](https://secplab.ppgia.pucpr.br/files/papers/2025_6.pdf) | Early exits, reject option, and multi-objective thresholds are explicitly present. Strong overlap with a generic early-exit proposal. |
| Edge-Prioritize IDS | [Publisher record/passages](https://www.mdpi.com/2078-2489/17/5/451) | Class-prioritized exits, cost-sensitive training, and device measurements are present. Direct page was rate-limited, indexed publisher text accessible. |
| Aggregate–Worst-Class Trade-Off | [Publisher record/passages](https://www.mdpi.com/2079-3197/14/10/232) | Explicitly addresses worst-class performance, feature selection, and identifier effects. Direct page was rate-limited, indexed publisher text accessible. |

The central overlap references are supported. This does not certify every additional citation in SOL's long report or the scientific quality of all their experiments. No exhaustive novelty clearance has been completed.

## Where SOL's recommendation goes beyond the evidence

**Energy-aware rare-class protection is reasonable, but choosing CNN–GRU plus early exits now is premature.** There is no local baseline showing that recurrence is needed, that the GRU dominates energy, or that benign/attack confidence separates safe early exits. Macro F1 alone also cannot protect every attack class.

**The 20–40% savings range is an arbitrary target.** SOL labelled it as a target, not a measured result; it should not be used as a forecast. In an idealized additive model, baseline energy is E_CNN+E_GRU and gated energy is E_CNN+E_gate+(1-p)E_GRU. Savings are pE_GRU−E_gate. If the GRU is cheap or the gate rarely exits, savings can be negligible or negative. Actual device energy includes shared overhead and must be measured.

**Feature extraction may dominate.** For illustration, if inference is 10% of total energy, halving inference energy only reduces the total by 5% when other costs stay fixed. This is hypothetical arithmetic, not a measured IDS result.

**Skipping a stateful GRU creates another problem.** If the GRU carries state across flows, bypassing its update can make later state stale. Independent windows with reset state avoid that specific problem but incur different compute and observation costs. The method must choose and justify its semantics.

**Risk calibration is established machinery with assumptions.** Finite-sample checks require independent/exchangeable units or a justified dependent-data treatment, sufficient examples, and correction for adaptive policy selection. A rare-class binomial bound cannot be claimed from duplicated windows or under arbitrary future drift. SOL acknowledged much of this; it should remain an optional, carefully scoped contribution rather than a guarantee.

## Recommended next research decision

The strongest immediate action is a controlled reproduction and feasibility pilot:

1. Freeze one dataset version, label task, feature list, and split protocol. Use both a declared benchmark split and a grouped/chronological split where metadata supports it.
2. Implement the published selected architecture with every ambiguity recorded. Separately reproduce the search if making claims about BPSO itself.
3. Compare a boosted tree, compact CNN, and CNN–GRU under the same protocol. Inspect per-family errors, binary errors, and confidence failures.
4. Measure where deployment time/energy is spent and whether recurrence adds useful signal.
5. Choose the extension from the result: resource-constrained search if the hybrid adds value but is expensive; temporal/robustness work if performance collapses under realistic splits; or a smaller model if it dominates.

If the early-exit direction survives, the publishable question should identify a precise mechanism and compare it against ordinary calibrated exits, class-prioritized exits, and static compact models at matched security requirements. Better plots or a new acronym do not establish methodological novelty, although a rigorous systems evaluation can itself be valuable if its scope is clear.

SOL's paper critique is a useful starting point. Its suggested architecture should remain a candidate until the pilot and closest-work comparison support it.
