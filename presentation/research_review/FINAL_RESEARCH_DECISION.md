# Research decision after comparing the supplied chat with the independent audit

Date: 4 November 2026. This is a research recommendation, not an experimental result or an exhaustive novelty clearance. No training was performed for this decision.

## Decision

Choose **compute-efficient architecture search for BPSO-AHDL-IDS**, assuming access to a GPU for experiments and no confirmed edge measurement setup. Study how to allocate training effort without losing architectures that eventually detect attacks well. Keep energy-aware deployment as a separate possible project.

Do not commit the publication claim to “adaptive multi-fidelity BPSO.” Both multi-fidelity PSO and predictive early termination in PSO neural-network tuning already exist. The exact contribution must emerge from a demonstrated failure of established methods, a distinct response, and controlled evidence.

Working research question: **Under a fixed measured search budget, can an IDS-specific evaluation policy improve the final detection performance of BPSO relative to fixed-budget evaluation and established multi-fidelity search?**

The earlier independent audit recommended a controlled reproduction and pilot before committing to a mechanism. That recommendation still applies. Choosing the problem now does not establish that a particular solution is novel.

## What the supplied chat gets right, and what needs correction

- The paper optimizes validation F1, with nominally about 600 candidate evaluations and 30 epochs per candidate, followed by 200-epoch training of the selected model. Search cost is a direct extension point.
- The original already uses a cheaper evaluation proxy: 30 epochs instead of the final 200. The extension changes allocation and ranking reliability; it does not introduce the first approximate evaluation.
- “High novelty” and “high feasibility” are premature. A debugging implementation is manageable; repeated, fair search experiments can require substantial GPU time. No runtime or savings percentage is established.
- Fewer search GPU-hours do not establish lower inference power, inference energy, or deployment latency. Energy claims require measurement and a declared system boundary.
- SWaT accuracy is omitted from Table VIII but is reported as 99.92% in Table IX. The confusion matrix independently gives 99.922562%.
- The paper's SWaT F1 of 99.65% matches macro F1; attack-positive F1 from the matrix is about 99.35%. The other displayed multiclass results also closely match macro aggregation. Switching to macro F1 is not itself a new contribution.
- The pasted code is a starter, as it acknowledges. Its median imputation and categorical vocabulary are constructed before splitting; learned preprocessing should be fitted on training data only. Removing one target column is insufficient if other label/category columns remain. Its fixed CNN–LSTM, abbreviated encoding, and velocity clipping are not the complete published method. Row-wise sklearn Normalizer must not be assumed equivalent to the paper's feature-wise normalization equation.

Full paper-specific evidence and caveats: [independent audit](ASTRA_INDEPENDENT_REVIEW.md).

## Closest verified prior art

1. [Hyperband, JMLR 2018](https://www.jmlr.org/papers/v18/16-558.html): adaptive training-resource allocation and early stopping. A 3/10/30 epoch promotion schedule is an established type of approach.
2. [BOHB, ICML 2018](https://proceedings.mlr.press/v80/falkner18a.html): combines model-based configuration selection with bandit-based allocation.
3. [DEHB, 2021 author paper](https://arxiv.org/abs/2105.09821): combines differential evolution with Hyperband and evaluates architecture-search benchmarks. Evolution plus adaptive budgets is established.
4. [Wang, Jin and Doherty, A Generic Test Suite for Evolutionary Multi-Fidelity Optimization, IEEE TEVC, DOI 10.1109/TEVC.2017.2758360](https://openresearch.surrey.ac.uk/esploro/outputs/journalArticle/A-Generic-Test-Suite-for-Evolutionary/99511902402346): explicitly embeds three fidelity-adjustment strategies in PSO. Indexed author-manuscript text also discusses misleading low-fidelity search, high-fidelity global-best assessment, and individual ranking-based fidelity adjustment. Leader verification alone cannot be claimed as unprecedented.
5. [cPSO-CNN, Swarm and Evolutionary Computation 2019](https://www.sciencedirect.com/science/article/pii/S2210650218310083): uses prediction of candidate rankings to terminate CNN training early and reduce PSO fitness-evaluation costs. Publisher abstract/introduction verified; a full-method comparison remains necessary.

These sources are more direct novelty checks for the proposed scheduler than papers that only use PSO for IDS accuracy. Searching only for IoT/IDS papers would miss important prior art. The present review does not certify every reference in the supplied chat.

## Candidate mechanism to investigate, not an established novelty claim

Short training can favor fast initial learners over eventual winners. In a swarm this can also change the personal/global best and redirect later exploration. For an imbalanced IDS task, early aggregate improvements may additionally obscure classes learned later. Whether either phenomenon is material here must be measured.

A candidate policy could allocate additional epochs according to uncertainty about final rankings and per-class learning progress, verify consequential leader changes at comparable fidelity, and reserve some budget to audit candidates ordinary pruning would discard. Each component has related prior art. The research burden is to specify a distinctive policy, explain when it should help, and isolate its benefit over existing ranking/promotion strategies. Adding all these components without ablations would not meet that burden.

Do not compare a candidate's 3-epoch score directly with another candidate's 30-epoch score as if they were equivalent fitness observations. Record fidelity and training seed for every observation. Resume promoted candidates with model and optimizer state; a cumulative 3→10→30 schedule uses 30 training epochs, while restarting each stage uses 43. Account for the implemented behavior.

## First experiment and decision criteria

1. Freeze one dataset version, features, multiclass labels, independent split units, and preprocessing. ToN-IoT network data is a reasonable starting target; Gas Pipeline is suitable only after identifying the actual version and artifacts. Use a reduced, documented development sample if necessary, without presenting it as the paper's exact benchmark.
2. Train a modest diagnostic panel, for example 20–30 varied valid configurations, to 30 epochs. Save validation predictions and per-class metrics at 3, 10, and 30 epochs. Measure training cost. Use a few repeated training seeds to distinguish learning behavior from initialization noise.
3. Train a validation-selected shortlist plus a sample of early rejected candidates to the final budget. Inspect whether rankings at 30 epochs predict 200-epoch quality as well as whether 3/10 predict 30. This diagnostic sample is not a complete characterization of the search space.
4. Measure rank correlation, retention of eventual strong candidates, erroneous leader choices, per-class learning delays, and the cost of correcting decisions. Diagnose against ordinary successive halving and a predictive-ranking strategy.
5. Continue with a new scheduler only if the diagnosis identifies a material failure and a proposed mechanism improves it within the measured budget. If ordinary Hyperband/DEHB already solves it, report that honestly and revise the contribution rather than inventing novelty.

Count any learned surrogate or calibration data collection in search cost, or declare an amortized scenario and give all methods equivalent access. Diagnostic development cost should also be reported separately.

## Required evidence for the main study

Use identical features, splits, search space, metric conventions, hardware, and worker count where applicable. A reduced search space is acceptable for a resource-limited study if it is explicit and shared; it is not an exact reproduction of the original search.

Baselines: published-style BPSO with 30-epoch evaluation; fixed shorter-budget BPSO; BPSO with ordinary successive halving; random search/Hyperband; a strong model-based or evolutionary multi-fidelity method such as BOHB or DEHB; and a relevant predictive-ranking PSO baseline. Include ablations of the proposed mechanism. Compact fixed models provide a separate check on the practical value of architecture search.

Compare best achieved quality versus consumed GPU time, and time to a predeclared validation-quality target. Account for validation, scheduler overhead, failures, and checkpoint operations consistently. Report final retraining cost separately as well as total cost. Give every selected winner the same final training protocol. Select configurations and thresholds on validation data; use a frozen test set for final assessment.

Report macro F1, per-class recall, binary missed-attack rate, false-positive rate, search time and compute, and variation across independent search runs. Pilot with a few runs; estimate variance and available budget before setting the final replication count. Repeated seeds are not independent datasets, and accuracy/precision/recall/F1 are not independent statistical blocks. Add a second dataset before making broad IDS claims.

Choose an acceptable final-quality loss before inspecting test results if claiming non-inferiority. Do not promise a 40–60% saving. Success is demonstrated advantage over strong budget-matched methods, not merely fewer epochs than vanilla BPSO.

## Scope and computing expectations

CPU: preprocessing, model/decoder checks, and small smoke tests. GPU: practical main search studies, subject to measured pilot cost and chosen search-space size. No specific VRAM amount or completion time is guaranteed by the PDF. Edge hardware is unnecessary for the search-efficiency claim. Hardware energy savings require a separate measured study.

Suggested working title: **Budget-Constrained Architecture Search for Reliable IoT Intrusion Detection**. Add the eventual algorithm name only after its mechanism and evidence are settled.
