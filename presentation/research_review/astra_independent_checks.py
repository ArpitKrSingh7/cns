"""Independent arithmetic checks from original PDF tables/figures.

Does not import SOL's audit implementation. Counts and scores were checked
against fresh renders of PDF pages 14–16. No model is trained here.
"""
import json
import math
from pathlib import Path

names = ['SVM', 'RNN', 'LSTM', 'NB', 'Bi-LSTM', 'CNN', 'VCDL', 'GA-CNN-IDS', 'BPSO-AHDL-IDS']
# Table IV: accuracy, precision, recall, F1.
scores = [
    [.9131, .9142, .9013, .9077],
    [.9214, .9394, .9284, .9339],
    [.9613, .9552, .9443, .9498],
    [.9204, .9215, .9137, .9169],
    [.9667, .9592, .9612, .9602],
    [.9289, .9711, .9284, .9493],
    [.9344, .9752, .9344, .9544],
    [.9443, .5378, .5481, .5424],
    [.9832, .9700, .9724, .9712],
]
rank_columns = []
tie_sum = 0
for j in range(4):
    col = [row[j] for row in scores]
    rank_columns.append([
        1 + sum(v > x for v in col) + (col.count(x) - 1) / 2
        for x in col
    ])
    tie_sum += sum(col.count(x)**3 - col.count(x) for x in set(col))
mean_ranks = [sum(col[i] for col in rank_columns)/4 for i in range(9)]
q = 12*4/(9*10)*sum(r*r for r in mean_ranks)-3*4*10
q /= 1-tie_sum/(4*(9**3-9))
# Chi-square survival for 8 degrees of freedom (integer gamma shape 4).
p = math.exp(-q/2)*sum((q/2)**j/math.factorial(j) for j in range(4))
assert mean_ranks == [8.25, 6.125, 3.75, 7.25, 2.5, 4.625, 3.25, 7.75, 1.5]
assert round(p, 4) == .0013

# Diagonal and off-diagonal totals independently added from Figures 12,14,16,18.
accuracy_counts = {
    'Bot-IoT': (326133+377025+104+18071+13,
                3953+1+25+8189+1+94+1+1+1+87+3+2+1),
    'ToN-IoT': (6000+5876+5944+5811+285+89999+5940+6000+5944+5953,
                124+56+189+28+1+60+56+47),
    'Gas Pipeline': (3089+365+106+1493+147+504+12168+1333,
                     4+2+9+35+9+49+23+35+4+1+28),
    'SWaT': (10861+173660, 63+80),
}
tp, fn, fp, tn = 10861, 63, 80, 173660
attack_p, attack_r = tp/(tp+fp), tp/(tp+fn)
attack_f1 = 2*tp/(2*tp+fp+fn)
normal_p, normal_r = tn/(tn+fn), tn/(tn+fp)
normal_f1 = 2*tn/(2*tn+fp+fn)

result = {
    'scope': 'Arithmetic audit of published numbers; no training or replication of experiments',
    'friedman_reconstructed_from_four_metrics': {
        'mean_ranks': dict(zip(names, mean_ranks)), 'chi_square': q,
        'degrees_of_freedom': 8, 'p_value': p,
        'interpretation': 'Matches Table V; the four metrics are not independent experimental blocks.'
    },
    'figure_accuracies': {
        k: {'correct': correct, 'errors': errors, 'total': correct+errors,
            'accuracy': correct/(correct+errors)}
        for k, (correct, errors) in accuracy_counts.items()
    },
    'SWaT': {
        'attack_precision': attack_p, 'attack_recall': attack_r, 'attack_F1': attack_f1,
        'macro_precision': (attack_p+normal_p)/2,
        'macro_recall': (attack_r+normal_r)/2,
        'macro_F1': (attack_f1+normal_f1)/2,
    },
    'rare_class_checks': {'TON_MITM_recall': 285/313, 'Bot_Theft_recall': 13/14,
                          'Gas_NMRI_recall': 504/553, 'Bot_benign_FPR': 3/107},
    'velocity_reset': {
        'probability_one_range_for_uniform_0_1': [0.5, 1/(1+math.exp(-1))],
        'mean_probability_one_for_uniform_0_1': math.log1p(math.e)-math.log(2),
    },
}
path = Path(__file__).with_name('astra_independent_checks.json')
path.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
