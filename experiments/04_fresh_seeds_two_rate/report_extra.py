# builds results/report_extra.md (recovery, paired key comparisons, two-rate trade-off, gap closure, outlier) from the CSV/JSON outputs
import csv, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda f: list(csv.DictReader(open('results/' + f)))
L = []
f0 = lambda x: f"{float(x):.0f}"; f3 = lambda x: f"{float(x):.3f}"
L.append("\n## Recovery after abrupt switches (36 switches = 12 seeds x 3; mean samples to trailing-100 clean nRMSE <= threshold, censored at 4000; [95% bootstrap CI over seeds]; never = switches not recovered)\n")
L.append("| rank | noise | method | <=0.10 | never | <=0.20 | never |"); L.append("|---|---|---|---|---|---|---|")
for x in rd('recovery_abrupt.csv'):
    if x['unit'] in ('squared_k1x', 'squared_k2x', 'tworate', 'tworate_accsum', 'fq_nlms', 'rls_trunc', 'rls_full', 'rt_win', 'frozen', 'relu', 'static'):
        L.append(f"| {x['rank']} | {x['noise']} | {x['unit']} | {f0(x['rec_0.1_mean'])} [{f0(x['rec_0.1_ci_lo'])}, {f0(x['rec_0.1_ci_hi'])}] | {x['rec_0.1_never']} | {f0(x['rec_0.2_mean'])} [{f0(x['rec_0.2_ci_lo'])}, {f0(x['rec_0.2_ci_hi'])}] | {x['rec_0.2_never']} |")
L.append("\n## Key paired comparisons (A - B in mean clean nRMSE, negative = A better; 95% paired bootstrap CI; margin 0.01; ops ratio = B ops / A ops)\n")
L.append("| A | B | scenario | rank | noise | diff [CI] | verdict | A better (of 12) | ops B/A |"); L.append("|---|---|---|---|---|---|---|---|---|")
keep = {('squared_k1x', 'rls_trunc'), ('squared_k1x', 'rt_win'), ('squared_k1x', 'fq_nlms'), ('tworate', 'squared_k1x'), ('tworate', 'rls_trunc'), ('tworate', 'rt_win'), ('tworate', 'fq_nlms'), ('frozen', 'rls_trunc'), ('frozen', 'fq_nlms'), ('frozen', 'tworate')}
for x in rd('paired_comparisons.csv'):
    if (x['A'], x['B']) in keep:
        L.append(f"| {x['A']} | {x['B']} | {x['scenario']} | {x['rank']} | {x['noise']} | {float(x['diff_mean']):+.3f} [{float(x['ci_lo']):+.3f}, {float(x['ci_hi']):+.3f}] | {x['verdict']} | {x['A_better_seeds']} | {float(x['ops_ratio_B_over_A']):.1f} |")
L.append("\n## Two-rate trade-off vs P (mean clean nRMSE; ops/update amortised). Single-step = main variant; * = paired CI upper bound within +0.01 of squared NLMS\n")
L.append("| scenario | rank | noise | variant | P=1 | P=4 | P=16 | P=64 | P=256 | squared NLMS | fq-NLMS | frozen |"); L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
from collections import defaultdict
D = defaultdict(dict); ref = {}
for x in rd('tworate_tradeoff.csv'):
    k = (x['scenario'], x['rank'], x['noise'], x['variant']); D[k][x['P']] = x
    if x.get('sq_k1x_nrmse'): ref[k[:3]] = x
for k, v in D.items():
    cells = []
    for P in ('1', '4', '16', '64', '256'):
        if P in v: cells.append(f"{f3(v[P]['nrmse'])} ({f0(v[P]['ops_total'])}){'*' if v[P].get('within_0p01_of_sq') == 'True' else ''}")
        else: cells.append("-")
    r = ref[k[:3]]
    L.append(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | " + " | ".join(cells) + f" | {f3(r['sq_k1x_nrmse'])} ({r['sq_k1x_ops']}) | {f3(r['fq_nlms_nrmse'])} | {f3(r['frozen_nrmse'])} |")
L.append("\n## Sign-change gap closure (fraction of the squared-NLMS minus reference gap closed; only where gap > 0.01)\n")
L.append("| scenario | rank | noise | sq NLMS | two-rate (sel. P) | frozen | sq k=2r | fq-NLMS | RLS trunc | best window | closed vs RLS trunc | closed vs fq-NLMS | frozen closed vs RLS trunc |"); L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
g_ = lambda v: "-" if v in ("", "None") else f"{float(v):.2f}"
for x in rd('gap_closure.csv'):
    if x['scenario'] in ('eigdrift', 'mixed'):
        L.append(f"| {x['scenario']} | {x['rank']} | {x['noise']} | {f3(x['sq_k1x'])} | {f3(x['tworate'])} (P={x['tworate_P']}) | {f3(x['frozen'])} | {f3(x['sq_k2x'])} | {f3(x['fq_nlms'])} | {f3(x['rls_trunc'])} | {f3(x['rt_win'])} | {g_(x['frac_gap_closed_vs_rls_trunc'])} | {g_(x['frac_gap_closed_vs_fq'])} | {g_(x['frozen_frac_gap_closed_vs_rls_trunc'])} |")
o = json.load(open('results/rank8_outlier/outlier_summary.json'))
L.append("\n## Rank-8 outlier re-runs (exp02 recipe; candidate = one of 9 Adam runs per call; success = test nRMSE < 0.01)\n")
L.append("| run | candidates | candidate success rate | calls whose val-selected model succeeded | success by final #positive a_j |"); L.append("|---|---|---|---|---|")
for g, v in o['groups'].items():
    L.append(f"| {g} | {v['n_candidates']} | {v['frac_candidates_success']:.2f} | {v['frac_calls_selected_success']:.2f} ({v['n_calls']} calls) | {v['success_by_final_npos']} |")
open('results/report_extra.md', 'w').write("\n".join(L) + "\n"); print("ok", len(L))
