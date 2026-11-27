"""Recompute metrics from manually transcribed published confusion matrices.

This audits the figures, not a trained model. Blank cells are read as zero.
Run from any directory: python3 research_review/audit_reported_metrics.py
Only the Python standard library is required.
"""

import json
from math import sqrt
from pathlib import Path


DATA = {
    "Bot-IoT": {
        "figure": 12, "pdf_page": 14, "printed_page": 15872,
        "labels": ["DDoS", "DoS", "Normal", "Recon", "Theft"],
        "matrix": [
            [326133, 3953, 1, 25, 0],
            [8189, 377025, 1, 94, 0],
            [1, 0, 104, 1, 1],
            [87, 3, 2, 18071, 0],
            [1, 0, 0, 0, 13],
        ],
        "reported": {"accuracy": .9832, "precision": .9700,
                     "recall": .9724, "f1": .9712},
    },
    "ToN-IoT": {
        "figure": 14, "pdf_page": 15, "printed_page": 15873,
        "labels": ["Backdoor", "DDoS", "DoS", "Injection", "Mitm",
                   "Normal", "Password", "Ransomware", "Scanning", "Xss"],
        "matrix": [
            [6000, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 5876, 4, 68, 4, 0, 5, 0, 6, 37],
            [0, 6, 5944, 8, 3, 0, 4, 0, 34, 1],
            [0, 43, 14, 5811, 5, 0, 1, 0, 14, 112],
            [1, 3, 2, 4, 285, 0, 2, 2, 4, 10],
            [0, 0, 0, 0, 0, 89999, 0, 0, 0, 1],
            [0, 6, 17, 7, 22, 0, 5940, 0, 3, 5],
            [0, 0, 0, 0, 0, 0, 0, 6000, 0, 0],
            [0, 4, 20, 6, 6, 0, 17, 0, 5944, 3],
            [0, 17, 2, 25, 1, 0, 2, 0, 0, 5953],
        ],
        "reported": {"accuracy": .9959, "precision": .9788,
                     "recall": .9822, "f1": .9804},
    },
    "Gas Pipeline": {
        "figure": 16, "pdf_page": 15, "printed_page": 15873,
        "labels": ["CMRI", "DoS", "MFCI", "MPCI", "MSCI", "NMRI",
                   "Normal", "Recon"],
        "matrix": [
            [3089, 0, 0, 0, 0, 0, 4, 0],
            [0, 365, 0, 0, 0, 0, 2, 0],
            [0, 0, 106, 9, 0, 0, 0, 0],
            [0, 0, 0, 1493, 0, 0, 35, 0],
            [0, 0, 0, 0, 147, 0, 9, 0],
            [0, 0, 0, 0, 0, 504, 49, 0],
            [23, 0, 0, 35, 4, 1, 12168, 0],
            [0, 0, 0, 0, 0, 28, 0, 1333],
        ],
        "reported": {"accuracy": .9897, "precision": .9843,
                     "recall": .9650, "f1": .9744},
    },
    "SWaT": {
        "figure": 18, "pdf_page": 16, "printed_page": 15874,
        "labels": ["Attack", "Normal"],
        "matrix": [[10861, 63], [80, 173660]],
        "reported": {"accuracy": .9992, "precision": .9962,
                     "recall": .9969, "f1": .9965},
    },
}


def ratio(a, b):
    return a / b if b else 0.0


def wilson(successes, count, z=1.959963984540054):
    """Illustrative binomial interval; correlated traffic violates IID assumption."""
    p = successes / count
    denom = 1 + z * z / count
    centre = (p + z * z / (2 * count)) / denom
    radius = z * sqrt(p * (1 - p) / count + z * z / (4 * count**2)) / denom
    return [centre - radius, centre + radius]


def compute(item):
    cm, labels = item["matrix"], item["labels"]
    n = len(labels)
    assert len(cm) == n and all(len(row) == n for row in cm)
    assert all(isinstance(v, int) and v >= 0 for row in cm for v in row)
    supports = [sum(row) for row in cm]
    predicted = [sum(cm[i][j] for i in range(n)) for j in range(n)]
    total = sum(supports)
    per_class = []
    for i, label in enumerate(labels):
        tp = cm[i][i]
        precision, recall = ratio(tp, predicted[i]), ratio(tp, supports[i])
        per_class.append({"class": label, "support": supports[i], "tp": tp,
                          "precision": precision, "recall": recall,
                          "f1": ratio(2 * precision * recall, precision + recall),
                          "recall_wilson95_iid_only": wilson(tp, supports[i])})
    macro = {key: sum(row[key] for row in per_class) / n
             for key in ["precision", "recall", "f1"]}
    weighted = {key: sum(row[key] * row["support"] for row in per_class) / total
                for key in ["precision", "recall", "f1"]}
    normal = labels.index("Normal")
    benign_fp = supports[normal] - cm[normal][normal]
    attack_fn = predicted[normal] - cm[normal][normal]
    attack_support = total - supports[normal]
    attack_tp = attack_support - attack_fn
    binary_p = ratio(attack_tp, attack_tp + benign_fp)
    binary_r = ratio(attack_tp, attack_support)
    return {
        "figure": item["figure"], "pdf_page": item["pdf_page"],
        "printed_page": item["printed_page"], "total": total,
        "correct": sum(cm[i][i] for i in range(n)),
        "accuracy": sum(cm[i][i] for i in range(n)) / total,
        "macro": macro, "weighted": weighted,
        "harmonic_mean_of_macro_precision_recall": ratio(
            2 * macro["precision"] * macro["recall"],
            macro["precision"] + macro["recall"]),
        "binary_attack_vs_normal": {
            "attack_recall": binary_r, "attack_precision": binary_p,
            "attack_f1": ratio(2 * binary_p * binary_r, binary_p + binary_r),
            "benign_false_alarm_rate": ratio(benign_fp, supports[normal]),
            "missed_attacks": attack_fn,
        },
        "per_class": per_class, "reported_in_tables": item["reported"],
        "accuracy_difference_figure_minus_table":
            sum(cm[i][i] for i in range(n)) / total - item["reported"]["accuracy"],
    }


def main():
    results = {name: compute(item) for name, item in DATA.items()}
    out = Path(__file__).resolve().parent
    (out / "metric_audit.json").write_text(json.dumps(results, indent=2) + "\n")
    lines = [
        "# Audit of published confusion-matrix counts", "",
        "Derived from manually transcribed figures in the user-supplied PDF. "
        "Blank cells are zero. These are arithmetic checks, not model reproductions. "
        "The source images are saved in evidence/ for checking the transcription.", "",
        "| Dataset | Figure; PDF page | Figure accuracy | Table accuracy | "
        "Macro P | Macro R | Macro F1 | H(Macro P, Macro R) |", 
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, r in results.items():
        m = r["macro"]
        lines.append(f"| {name} | Fig. {r['figure']}; p. {r['pdf_page']} | "
                     f"{r['accuracy']:.6f} | {r['reported_in_tables']['accuracy']:.4f} | "
                     f"{m['precision']:.6f} | {m['recall']:.6f} | {m['f1']:.6f} | "
                     f"{r['harmonic_mean_of_macro_precision_recall']:.6f} |")
    for name, r in results.items():
        lines += ["", f"## {name}", "",
                  f"Total: {r['total']:,}; diagonal: {r['correct']:,}.", "",
                  "| Class | Support | Correct | Recall | 95% Wilson interval (IID only) |",
                  "|---|---:|---:|---:|---|" ]
        for c in r["per_class"]:
            lo, hi = c["recall_wilson95_iid_only"]
            lines.append(f"| {c['class']} | {c['support']:,} | {c['tp']:,} | "
                         f"{100*c['recall']:.2f}% | {100*lo:.2f}–{100*hi:.2f}% |")
        lines += ["", "Binary collapse (all attacks merged; separate from attack-family classification):",
                  "", "```json", json.dumps(r["binary_attack_vs_normal"], indent=2), "```"]
    lines += ["", "## Interpretation", "",
              "All four figure accuracy values agree with their tables after rounding. "
              "Gas Pipeline's displayed matrix is eight-class, not binary. "
              "The accompanying prose describes binary ability, but the figure "
              "actually evaluates attack-family classification.", "",
              "Across the four figures, the reported P/R/F1 values are consistent "
              "with macro-averaged precision, recall, and per-class F1 within "
              "0.0001 (rounding/truncation scale). The paper does not explicitly state "
              "this aggregation. This is a numerical inference, not access to its code. "
              "Use mean(per-class F1), not H(macro P, macro R), in the project.", "",
              "Attack-family mistakes are not automatically missed intrusions: "
              "for example, TON_IoT MITM mistakes in Fig. 14 all go to other attack "
              "families; none go to Normal. Distinguish class recall from binary "
              "attack recall in new experiments.", "",
              "The Wilson intervals only illustrate how little evidence a class with "
              "14 samples provides. Flow dependence and selection bias are not covered; "
              "use independent capture/session blocks for the project's uncertainty estimates.", ""]
    (out / "metric_audit.md").write_text("\n".join(lines))
    print("Wrote metric_audit.json and metric_audit.md")
    for name, r in results.items():
        print(f"{name}: figure ACC={r['accuracy']:.6f}; "
              f"table ACC={r['reported_in_tables']['accuracy']:.4f}; "
              f"macro F1={r['macro']['f1']:.6f}; "
              f"H(macro P,R)={r['harmonic_mean_of_macro_precision_recall']:.6f}")


if __name__ == "__main__":
    main()
