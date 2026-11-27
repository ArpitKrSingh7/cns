# CNS project: extending BPSO-AHDL-IDS

Review date: 4 November 2026. Status: literature review, arithmetic audit, and proposed experiments; no new IDS has been trained or measured.

## Recommendation

Investigate **energy-aware automated hybrid intrusion detection with explicit protection for rare attack classes**. Retain the original paper's automated design idea, but change the question from maximizing one aggregate F1 score to finding the lowest-cost deployable detector that meets declared detection requirements.

A promising candidate is a CNN–GRU with a shallow exit: easy cases finish after the CNN; ambiguous cases continue through the GRU. Search architecture and exit settings together, evaluate exported models on the target hardware, and reject configurations that degrade rare-class performance. An independent calibration step can test limits on harmful early exits. This is a research hypothesis, not an established novel contribution or a promised accuracy gain.

The strongest contribution would be demonstrating an energy–security trade-off beyond simple compression and existing early-exit methods under the same data, hardware, and error constraints. Merely replacing BPSO with another animal-inspired optimizer, adding attention, or attaching distillation is a weak publication argument.

## What the base paper actually does

Lu et al., *BPSO-AHDL-IDS: Binary Particle Swarm Optimization-Based Automated Hybrid Deep Learning Model for Intrusion Detection of Internet of Things*, IEEE TASE, 2025, DOI [10.1109/TASE.2025.3572510](https://doi.org/10.1109/TASE.2025.3572510).

I read the supplied 19-page PDF, including the methodology, discussion, conclusion, and figures/tables. Page locators below give **PDF page / printed page**.

- BPSO encodes training hyperparameters and CNN/recurrent architectures. The recurrent choices include simple RNN, LSTM, GRU, and linear layers.
- The outer search maximizes validation F1; network weights use training cross-entropy. The paper explicitly distinguishes training, validation, and test data in Section IV.
- Each dataset gets its own searched model. Four independently trained dataset results do not establish transfer of one trained detector to another network.
- Table III gives 20 particles, 30 generations, 30 search-training epochs, and 200 final-training epochs. The text changes the SWaT population/generation pair to 30/20. Both imply roughly 600 candidate evaluations, subject to initialization, reuse, and implementation details.
- Experiments use four GTX 1080 Ti GPUs. This describes the experimental training environment; it does not establish that inference requires four GPUs.

| Dataset | Paper accuracy | Paper F1 | Evidence |
|---|---:|---:|---|
| Bot-IoT | 98.32% | 97.12% | Table IV, PDF 14 / 15872 |
| ToN-IoT | 99.59% | 98.04% | Table VI, PDF 16 / 15874 |
| Gas Pipeline | 98.97% | 97.44% | Table VII, PDF 16 / 15874 |
| SWaT | 99.92% | 99.65% | Tables VIII–IX, PDF 16–17 / 15874–15875 |

These are published values, not results from our implementation. Their comparability depends on matching datasets, features, splits, and metric definitions.

## Evidence-based limitations and opportunities

| Finding | Evidence in the supplied paper | What we could improve or test |
|---|---|---|
| **Resource use is absent from the search objective.** | Section IV, Eq. 13, PDF 5–6 / 15863–15864, maximizes F1. Section V.E, PDF 10 / 15868, acknowledges that complexity was not optimized and the model is insufficiently lightweight. | Optimize measured joules per flow alongside macro-F1, with latency and memory constraints. Parameter count and FLOPs remain descriptive proxies. |
| **Rare attack-family performance is weaker than aggregate accuracy suggests.** | Fig. 12: Theft 13/14 = 92.86%. Fig. 14: MITM 285/313 = 91.05%. Fig. 16: NMRI 504/553 = 91.14%; MFCI 106/115 = 92.17%. | Class weighting, balanced minibatches, or focal loss as baselines; protected per-class recall in model/exit selection. Report per-class support and uncertainty. |
| **Some rare-class estimates rest on very little evidence.** | Bot-IoT Fig. 12 contains 14 Theft and 107 Normal test samples. | Use more independent benign/rare-attack captures where available. Training oversampling does not create independent test evidence. |
| **Split construction and preprocessing are incompletely specified.** | Section IV names train/validation/test partitions; Section VI.B describes normalization but not exact split construction, seeds, grouping, or whether scalers are fitted exclusively on training data. | Publish split manifests; fit transforms on training only; group related flows/captures; add chronological evaluation where timestamps permit. This is a reporting gap, not proof that leakage occurred. |
| **Temporal semantics are not sufficiently reproducible.** | CNN/RNN structures are described, but the exact input tensor, sequence construction, window length, stride, reset boundaries, and treatment of related flows are not clearly specified. | Compare a per-flow MLP/CNN with genuine causal, time-ordered CNN–GRU windows. Do not call arbitrary feature-column ordering a traffic time sequence. |
| **Real deployment cost is discussed rather than demonstrated quantitatively.** | Sections V.E and VI.E discuss overhead, pruning, energy efficiency, and deployment; the results tables report predictive metrics. | Measure device energy, latency distribution, memory, sustained throughput, and queueing/drops. Separate inference from feature acquisition and observation delay. |
| **Search cost and selection reliability need stronger evidence.** | About 600 nominal candidate evaluations; 30-epoch search versus 200-epoch final training. No quantitative search-energy or wall-time study is reported. | Equal-budget random search and BGA controls; record GPU-hours, actual candidate counts, and training energy. Test whether low-budget rankings survive full training. |
| **Baseline comparability is insufficiently documented.** | Tables IV–VIII cite prior methods; exact common preprocessing, splits, tuning budgets, and retraining conditions for every method are not established. | Retrain a manageable set of strong baselines under one fixed protocol. Label literature-reported and locally reproduced numbers separately. |
| **Statistical tests do not resolve run-to-run uncertainty.** | Table V reports Friedman/Quade ranks and p-values. Its Friedman ranks match the averages of the four metric ranks in Table IV: for BPSO, (1+3+1+1)/4 = 1.5. | Independent search/training seeds and capture/session-level uncertainty are still needed. Four correlated metrics on one task are not four independent replications. The rank correspondence is an inference from the displayed tables. |
| **Unknown attacks and future traffic remain untested.** | Experiments evaluate known labelled datasets; no explicit leave-one-family-out or future-traffic adaptation study is presented. | Optional held-out-attack-family and chronological experiments. A classifier's confidence alone does not demonstrate unknown-attack detection. |

### Important distinctions from the figure audit

I manually transcribed all four published confusion matrices and recomputed accuracy, macro metrics, class recall, and binary normal/attack metrics. The script and saved source-page images allow the arithmetic to be checked.

1. **The four accuracy values agree with the tables after rounding.** There is no arithmetic basis here for dismissing the reported accuracies.
2. **P/R/F1 closely reproduce macro-averaged metrics**, within 0.0001 of the displayed values. Macro averaging is inferred numerically; the paper does not clearly state its multiclass convention.
3. **Attack-family recall differs from detecting any attack.** All 28 MITM misclassifications in Fig. 14 go to other attack families, with none assigned Normal. Its 91.05% MITM recall is a family-identification limitation, not evidence that 8.95% of MITM traffic escaped intrusion detection. The collapsed ToN-IoT figure has zero missed attacks; that also makes an easy random-split binary accuracy improvement an unpromising primary target.
4. **Bot-IoT's Normal class has 3/107 false alarms, about 2.80%.** This is potentially operationally relevant, but 107 benign examples give limited precision. Do not project this rate to real traffic without measuring deployment conditions.
5. **Gas Pipeline Fig. 16 is an eight-class matrix.** Although the nearby prose discusses binary capability, the figure evaluates individual attack families. The existing local README describes the matrix as binary; that description should not be carried into the new paper.
6. Bot-IoT Table II lists 6,706,455 dataset samples, while Fig. 12 contains 733,705 test samples. Without the exact subset and split recipe, these counts alone do not identify the train/test proportion. Document dataset versions and row counts explicitly.

See [metric_audit.md](metric_audit.md), [metric_audit.json](metric_audit.json), and [audit_reported_metrics.py](audit_reported_metrics.py).

## Related work: what is already occupied

These primary sources establish relevant overlap. Access depth is stated so that an abstract-level reading is not mistaken for a full method reproduction. Detailed secondary results should be verified from full texts before being included in a manuscript.

| Work | What it contributes to our study | Consequence for novelty / access |
|---|---|---|
| Lu et al., **Multi-Objective Discrete Extremal Optimization of Variable-Length Blocks-Based CNN by Joint NAS and HPO for Intrusion Detection in IIoT** (2025), [DOI](https://doi.org/10.1109/TDSC.2025.3545363) | Automated lightweight CNN design balancing predictive performance and complexity. | Already cited as ref. 54 and discussed in Section II.C of our supplied base paper. Adding a complexity objective alone is already occupied. Full related-paper text was not accessed. |
| Diab et al., **Intrusion Detection on Resource-Constrained IoT Devices with Hardware-Aware ML and DL** (2025), [author preprint](https://arxiv.org/abs/2512.02272) | Hardware-constrained CNN search and comparisons with tree models on Edge-IIoTset. | Use as a hardware-aware design baseline; the record reports acceptance at ETECOM 2025. Author abstract inspected. |
| Simioni et al., **An Early Exit Deep Neural Network for Fast Inference Intrusion Detection**, SAC 2025, [author PDF](https://secplab.ppgia.pucpr.br/files/papers/2025_6.pdf), [DOI](https://doi.org/10.1145/3672608.3707974) | Early exits, rejection, multi-objective threshold optimization, and evaluation over evolving traffic. | An early exit plus optimized thresholds is already published. Full author PDF inspected. |
| Pawar and Epiphaniou, **Edge-Prioritize IDS: Zero-Retraining Class Prioritization for Real-Time Edge Intrusion Detection** (2026), [publisher](https://www.mdpi.com/2078-2489/17/5/451) | Class-prioritized early exits and device energy/latency evaluation. | Class-aware routing alone is insufficient novelty. Publisher-indexed abstract and contribution passages inspected; direct HTML fetch rate-limited. |
| Sirhan et al., **The Aggregate–Worst-Class Trade-Off in Feature Selection for IoT Intrusion Detection: A Multi-Objective Study on TON_IoT** (2026), [publisher](https://www.mdpi.com/2079-3197/14/10/232) | Aggregate versus worst-class performance, identifier shortcuts, controls, and feature-acquisition costs. | Rare-class Pareto objectives and fewer features alone are also occupied. Publisher-indexed method/results passages inspected; direct HTML fetch rate-limited. |
| Abbasi et al., **A routing-signal study of confidence-gated conditional computation for lightweight IoT intrusion detection** (2026), [article](https://ore.eu/ore/article/view/1456?tab=metrics), [code/results](https://zenodo.org/records/21237294) | Compares routing signals at matched escalation cost and examines confidently wrong predictions. | A simple calibrated gate is a necessary baseline. The inspected article version is marked **under review**, not completed peer review. Indexed method/results passages inspected. |
| Azam et al., **A Reliability-Aware Edge–Cloud Framework for Early Intrusion Detection in IoT Networks** (2026), [publisher](https://doi.org/10.3390/electronics15163506) | Causal packet prefixes, separate benign/malicious thresholds, calibration, and selective escalation. | Causal early inference or asymmetric thresholds alone are insufficient novelty. Publisher-indexed method passages and version metadata inspected. |
| Benaddi et al., **Lightweight Intrusion Detection in IoT via SHAP-Guided Feature Pruning and Knowledge-Distilled Kronecker Networks** (2025), [author preprint](https://arxiv.org/abs/2512.19488) | Explainability-guided feature reduction and teacher–student compression. | SHAP plus distillation is already occupied. Author abstract inspected; record links a CommNet 2025 proceedings DOI. |
| Angelopoulos et al., **Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control** (2021; revised 2022), [author preprint](https://arxiv.org/abs/2110.01052) | Statistical risk calibration through hypothesis testing. | A possible tool for independently checking exit risk. We would borrow the statistical framework, not claim to invent it. Author abstract and method description inspected. |

The original paper's own conclusion already proposes including model size in the fitness function. Its discussion already mentions pruning and continuous learning. These are useful ingredients, but not sufficient novelty claims.

Search coverage is focused, not exhaustive. A secondary-index lead also surfaced *Risk-Controlled Lightweight IoT Intrusion Detection via SHAP-Guided Feature Pruning and Conformal Prediction* (SmartIoT 2026). Its primary paper was not accessed, so I have not used its technical claims. Obtain it before claiming that risk-controlled lightweight IDS is new.

## Proposed method and precise research question

Working title: **Energy-Aware Automated CNN–GRU Intrusion Detection with Rare-Attack Constraints**.

Research question: *At a fixed false-alarm limit and declared per-class recall requirements, does joint search of a compact hybrid architecture and its exit policy reduce measured energy per processed flow beyond a static compact model and a conventional confidence exit? Does this benefit survive future/capture-held-out traffic?*

```mermaid
flowchart LR
    A[Flow features or causal traffic window] --> B[Compact CNN]
    B --> C[Shallow classifier and calibrated gate]
    C -->|Exit allowed| D[Final class]
    C -->|Continue| E[GRU and final classifier]
    E --> D
```

For the initial project, put both paths on one gateway. Cloud networking and online adaptation can be separate later studies. Using existing CSVs supports an inference study; a claim about capture-to-alert performance needs raw traffic and an actual feature extractor.

### Mechanism to implement

1. Train a shared CNN with a shallow prediction head and a GRU-based final head. Compare with a CNN-only model to establish whether recurrence helps. Start with a small explicit search space.
2. Encode CNN depth/width, GRU width, and a small set of exit thresholds in BPSO. Use a Pareto archive or a constrained objective rather than pretending ordinary single-best BPSO automatically becomes multi-objective.
3. Use class weighting as the initial imbalance baseline. Add more elaborate losses only if this baseline leaves a measurable problem.
4. Calibrate confidence and select exit settings using development data. A predicted class can select a runtime threshold; the true class is used only offline to evaluate recall/risk. The router must not require true labels at inference.
5. Evaluate every retained configuration in its actual exported precision. FP32 versus INT8 is an ablation or optional search choice. Verify supported GRU kernels and mixed-precision fallback before promising fully INT8 inference.
6. Freeze the candidate policy and check harmful exits on independent calibration data. For a stronger statistical version, adapt established risk-control methods with appropriate dependence assumptions and correction for selecting multiple policies/classes.

Example formulation, with numerical limits chosen before final testing:

\[
\min_{a,q,\tau}\;(1-F1_{macro},\ E_{flow})
\]

subject to model memory and p95 latency budgets, a benign false-alarm limit, and protected class recalls \(Recall_c\ge r_c\). Here \(a\) is architecture, \(q\) is precision, and \(\tau\) is the exit policy. Alternatively, minimize energy subject to all accuracy/risk constraints; that is simpler to explain than many competing objectives.

Measure two different risks:

- Attack-family error: \(P(\widehat y\ne c\mid y=c)\).
- Harmful benign exit: \(P(\text{early exit as Normal}\mid y=c)\), for each protected attack class.

A benign-only shallow exit simplifies the second risk, but may save little on attack-heavy benchmarks. A class-specific exit can handle more flows but needs class-family error controls. Compare both with matched error limits rather than assuming one is superior.

### What could become the contribution

- A jointly searched hybrid and routing policy that moves the **measured energy versus protected-class performance frontier**, beyond matched-budget existing methods.
- An explicitly tested exit-risk rule that prevents aggregate F1 from hiding degradation of a chosen rare class. The advanced version uses independent statistical calibration, with the assumptions and sample requirements stated.
- A reproducible characterization of when energy savings disappear: distribution shift, heavy-path saturation, feature-extraction overhead, or insufficient rare-class evidence.

The mechanism must beat conventional gates and static compact models under the same constraints. If it does not, simply renaming the combination would not establish novelty. Any claim of being the first needs a broader final literature search and full-text comparisons with the closest papers above.

### Rare data can make a strict risk claim impossible

For a fixed policy with zero harmful exits among \(n\) independent examples, the one-sided 95% exact binomial upper risk bound is \(1-0.05^{1/n}\). Even zero errors among 14 examples only supports an upper bound of about **19.26%**. To support a 1% upper bound with zero errors needs at least **299 independent examples for one preselected class/policy**, or **517 per class** for nine classes with a simple Bonferroni correction. These are illustrative calculations, not guarantees for dependent traffic.

Related flow windows are not independent trials. Use capture/session units or an appropriate dependent-data method. Do not duplicate or SMOTE calibration/test samples to satisfy a count. If data cannot support the bound, report empirical uncertainty and the limitation. If no early-exit policy passes calibration, disable early exits; this does not automatically certify the full model. Chronological drift can invalidate distribution-matching assumptions, so any formal claim must be separated from empirical shift testing.

## Experiments needed for credible proof of work

### Data and leakage controls

- Begin with **TON_IoT Network** to connect to the base paper and examine MITM. Obtain the exact source/version from the [official UNSW portal](https://research.unsw.edu.au/projects/toniot-datasets), which provides network and other modalities; do not accidentally mix them.
- Add **CICIoT2023** or Edge-IIoTset for independently repeated validation. The [official CICIoT2023 page](https://www.unb.ca/cic/datasets/iotdataset-2023.html) describes a 105-device testbed and 33 attacks. Pick a declared binary, family, or full attack-label task consistently.
- Use Bot-IoT as an additional historical comparison if resources permit. Its tiny Theft and benign supports make it a weak sole basis for rare-class conclusions. SWaT access and process-specific modelling add scope; it is not required for a first prototype.
- Split by capture/session/time before creating overlapping windows. Preserve a purge interval at boundaries where needed. Do not infer chronological order from row order unless verified.
- Separate training, search validation, calibration, and final test roles. Exact percentages depend on independent group counts and rare-class support; publish the actual manifest, timestamps, and per-class counts.
- Use training-fitted preprocessing and training-only feature selection/resampling. Exclude target columns such as both `label` and `type` from predictors, plus record IDs. Inspect identifier shortcuts; test ports/addresses separately instead of assuming every port is useless.
- If a class is absent from early training periods, report it as unseen in that evaluation. Do not shuffle it back into training while calling the split chronological.
- Training separately on two datasets validates repeatability across datasets; it does not demonstrate cross-dataset transfer. A transfer experiment needs compatible causal features, units, label meanings, and a separately specified adaptation policy.

### Essential baselines and ablations

| Variant | Question it answers |
|---|---|
| Logistic regression / small tree, Random Forest, and LightGBM or equivalent boosting | Does deep hybrid modelling add value for these tabular features? |
| Fixed compact CNN and fixed CNN–GRU | What do recurrence and architecture search each contribute? |
| Original-style F1-only BPSO hybrid | Is the proposed objective better than the base design under a common protocol? |
| BPSO with static energy constraints, no early exit | Does dynamic routing add value beyond a compact static model? |
| Ordinary maximum-softmax/entropy exit | Does the proposed risk/rare-class rule add value beyond a simple gate? |
| Class-prioritized/rare-class-aware exit control | Does the proposed policy improve on the closest class-aware approach? |
| Proposed model without protected-class constraints | Do aggregate-only savings sacrifice any rare classes? |
| FP32 versus actual supported INT8/mixed export | How much improvement comes from quantization alone? |
| Equal-budget random search and BGA | Does BPSO earn its search cost? |

Start with the core baselines; reproduce the nearest published method where code/details permit, and clearly label any inspired approximation. Matching only the number of candidates is insufficient when architectures have different training costs: report both candidate counts and wall-clock/GPU-hour budgets.

Run initial feasibility checks with three seeds. For final evidence, aim for five independent training seeds and repeat stochastic searches if making a claim about optimizer quality. Repeating only inference on one trained model does not establish search/training reliability. Use the same independent test groups across variants, paired comparisons, effect sizes, and session/capture-level confidence intervals. Do not use correlated windows as millions of independent trials.

### Metrics

| Detection | Deployment | Search/reproducibility |
|---|---|---|
| Accuracy; macro and weighted F1 | Joules per processed flow | Wall time and GPU-hours |
| Every class's precision/recall/F1/support | p50/p95/p99 batch-one latency | Candidate evaluations and cache hits |
| Worst protected-class recall | Sustained flows/s and drops | Training/search energy if measurable |
| Attack-vs-benign recall and benign FPR | Peak RAM and serialized model size | Configuration and seed manifests |
| Per-class PR-AUC where informative | Heavy-path fraction overall and by class | Dataset hashes and code revision |
| Calibration and confidence failures | Capture-to-alert delay if raw pipeline exists | Export/runtime versions |

Any rejected or deferred flow remains part of workload accounting. If a reject option is added, report coverage and its handling cost; do not inflate accuracy by silently excluding uncertain flows.

### Measuring energy correctly

Lower average power does not necessarily mean lower energy: a slower method can run longer. Use:

\[
E_{flow}^{total}=\frac{\int_0^T P_{device}(t)dt}{N_{processed}}.
\]

Also report idle-subtracted energy if useful, with the idle protocol stated. For pipeline claims include acquisition, feature extraction, preprocessing, routing, and classification. If timing starts from ready-made CSV features, label the result as feature-to-decision inference cost.

Prefer a Raspberry Pi/gateway with a logged external power meter if available. Keep CPU frequency policy, cores/threads, runtime, batch size, offered load, cooling, and background activity consistent; warm up and repeat sufficiently long runs to overcome meter resolution. Measure the actual exported model. Report whole-device and idle-subtracted scopes separately.

With a laptop only, use available hardware energy counters and name their scope, for example CPU-package energy. A software estimate can support an exploratory comparison if its method is disclosed; it is not a substitute for measured whole-board battery savings. Fewer FLOPs, fewer parameters, lower latency, or lower GPU training power do not alone establish lower edge-device energy.

Test both benign-heavy and attack-heavy mixes and enough offered loads to reveal saturation. A routing method that sends nearly everything to the GRU under hard traffic can lose its savings or incur queueing. If search consumes more energy, compute the deployment break-even flow count from added search energy divided by per-flow inference savings, where both are measured comparably.

### Targets and stopping decisions

Possible pilot targets are **20–40% lower measured inference energy**, at most **one percentage point macro-F1 loss**, and no material degradation of predeclared protected classes. These are targets, not expected or obtained results. Absolute recall/FPR targets must follow the application and available evidence, rather than being chosen to flatter a final test score.

- If a tree or small CNN already meets all constraints with lower energy, keep it as the strongest baseline and reassess the hybrid premise.
- If the full hybrid cannot classify rare attacks reliably, improve representations/data before enabling early exits.
- If a confidence exit matches the proposed rule, there is no demonstrated benefit from a more elaborate router.
- If protected constraints make every early exit infeasible, report that finding and revisit sample support or the operating requirement without tuning against the final test.
- If model-only savings vanish after feature extraction, narrow the claim or investigate acquisition costs in a separate, properly instrumented extension.

## Feasible sequence and alternatives

Assuming approximately six to eight weeks and access to a modest training GPU at least intermittently:

1. **Week 1:** Freeze datasets/tasks, create leakage checks/manifests, run tabular and compact neural baselines.
2. **Week 2:** Reimplement the published selected architecture and then a limited original-style BPSO. Record deviations; a smaller search is not an exact reproduction.
3. **Weeks 3–4:** Build the shallow/final heads, simple exit baseline, and constrained search. Establish whether there is an energy/accuracy trade-off worth pursuing.
4. **Weeks 5–6:** Add independent calibration if sample support permits, export and profile on hardware, and run the second dataset and chronological/grouped splits.
5. **Weeks 7–8:** Finish independent seeds, essential ablations, uncertainty analysis, artifact packaging, and writing.

The full published search may be costly; estimate runtime from a small pilot before scheduling all experiments. For a three-to-four-week project, freeze the architecture and study the exit-risk policy first; do not claim joint NAS results without implementing it.

Other plausible directions:

| Direction | Useful improvement | Main difficulty |
|---|---|---|
| Accuracy-oriented: causal sequence modelling plus rare-class training/selection | Better attack-family recall under grouped/chronological evaluation | Must beat weighting/boosting/CNN baselines; focal loss or attention alone is familiar. |
| Search-efficiency-oriented: staged candidate evaluation and promotion | Lower search GPU-hours at matched final F1 | Multi-fidelity search is established; measure ranking failures and equal-budget search controls. |
| Unknown-attack-oriented: supervised hybrid plus anomaly/rejection component | Explicit unseen-family handling | More difficult evaluation; unknown detection needs attack-held-out data and cannot be inferred from softmax confidence. |

Do not combine federated learning, transformers, adversarial training, explanations, and online learning into the first paper. Each introduces a separate hypothesis, workload, and comparison requirement.

## What the publication should contain

Use the target venue's current IEEE template when the venue is chosen. The base article's structure is a suitable starting point: abstract; introduction and explicit contributions; related work; formulation; proposed method/pseudocode; experimental results and analysis; discussion/limitations; conclusion; references. Formatting can follow its organization, while prose, figures, and results should describe our own implementation.

The proof-of-work package should include data source/version hashes and split manifests, preprocessing, all model/search configurations, trained checkpoints, calibration decisions, raw per-seed predictions, measured power traces, latency logs, and scripts regenerating every result table/figure. Include a small repeatable demo and exact runtime setup.

The central figures should be an architecture/search diagram, measured energy versus macro-F1 frontiers with protected-class constraints identified, per-class recall/support comparisons, and workload/shift behavior. Tables should distinguish published baseline scores, reproduced scores, ablations, and deployment measurements.

A defensible contribution statement, **only if the experiments support it**, would be:

> We jointly select a hybrid architecture and its inference policy under explicit class-level detection constraints, and demonstrate reduced measured energy at matched security requirements across independent IoT traffic evaluations.

Report the measured conditions and exceptions. Do not write an abstract claiming numerical improvements before experiments exist. Today's completed work is the evidence review and metric audit; the model and novelty claim remain to be tested.
