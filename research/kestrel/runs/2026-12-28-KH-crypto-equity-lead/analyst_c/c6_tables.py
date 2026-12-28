"""Prints the markdown tables of ANALYST_C.md from the result files (no new scoring)."""
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
from c_lib import *
A = f"{S}/analyst_c"; c2 = json.load(open(f"{A}/c2_results.json")); c3 = json.load(open(f"{A}/c3_results.json"))
c4 = json.load(open(f"{A}/c4_results.json")); c5 = json.load(open(f"{A}/c5_results.json"))
print("MDE", c2["mde"]); print("P0", c2["P0"]); 
for k in ("P0_raw_5", "P0_trig_5", "P0_raw_15", "P0_trig_15", "P0_raw_30", "P0_trig_30"): print(k, fmt(c2[k]))
print("\n### cells\n| cell | definition | set | h | n | sessions | day mean bp | day t | avg / event | w/o best day | w/o top 2 | best-day share | raw carry | trigger cont. | builder day mean / t | largest event diff bp | DEV bar |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in c2["cells"]:
    bs = "n/a" if r["best_share"] != r["best_share"] else f"{100*r['best_share']:.0f}%"
    print(f"| {r['cell']} | {r['def_id']} | {r['set']} | {r['h']} | {r['n']} | {r['sessions']} | {r['day_mean']:+.2f} | {r['day_t']:+.2f} | {r['avg']:+.2f} | {r['wo_best']:+.2f} | {r['wo_top2']:+.2f} | {bs} | {r['raw_day_mean']:+.2f} | {r['trig_day_mean']:+.2f} | {r['builder_day_mean']:+.2f} / {r['builder_day_t']:+.2f} | {r['max_abs_event_diff_bp']:.2f} | {'PASS' if r['pass_dev'] else 'no'} |")
print("\n### D rows\n" + MD_HEAD)
D = c2["D"]
for k, v in D.items():
    if isinstance(v, dict): print(md_row(k, v))
print({k: v for k, v in D.items() if not isinstance(v, dict)})
print("\nnull", json.dumps(c2["null"], indent=0)); print(md_row("all quiet", c2["all_quiet_minutes"]))
for k, v in c2["z_profile"].items(): print(md_row("z " + k, v))
print("\n### candidates")
for cell, r in c4.items():
    if cell == "n_exploratory_configs": continue
    print(f"\ncell {cell}\n" + MD_HEAD)
    for k in ("all", "up", "down", "no_spy2", "with_spy2", "wo_apr2025", "first_event_of_session", "later_events", "placebo_level", "placebo_excess", "ctl_1x_funds"):
        if k in r: print(md_row(k, r[k]))
    print(r["null_own_side"], r["cost_strict_bp"])
print("\n### leadlag\n| pair | sessions | " + " | ".join(f"{k:+d}" for k in range(-5, 6)) + " | t at +1 | t at +2 | t at -1 | delayed share of the response (lags 1-5) |\n|---|---|" + "---|" * 15)
for k, v in c3["corr"].items():
    rg = c3["reg"].get(k)
    print(f"| {k} | {v['sessions']} | " + " | ".join(f"{v[str(l)]['mean']:+.3f}" for l in range(-5, 6)) + f" | {v['1']['day_t']:+.1f} | {v['2']['day_t']:+.1f} | {v['-1']['day_t']:+.1f} | " + (f"{100*rg['delayed_share']:.1f}% (se {100*rg['delayed_share_se']:.1f})" if rg else "") + " |")
print("\n| pair | b0 | b1 | b2 | b3 | b4 | b5 |\n|---|---|---|---|---|---|---|")
for k, v in c3["reg"].items(): print(f"| {k} | " + " | ".join(f"{x:.3f}" for x in v["b"]) + " |")
print("\n| name | sessions | lag -1 | lag 0 | lag +1 | lag +2 | t at +1 |\n|---|---|---|---|---|---|---|")
for k, v in c3["names"].items(): print(f"| {k} | {v['sessions']} | {v['-1']:+.3f} | {v['0']:+.3f} | {v['1']:+.3f} | {v['2']:+.3f} | {v['t_plus1']:+.1f} |")
print("\n### capture")
for nm in ("catalogue", "catalogue_alt75"):
    c = c5[nm]; print(nm, c["top25_rows"], c["top25_in_STK"], c["top25_in_LEV_CTL_other_listed"])
    print("| form | moves in the 18 stocks | flagged by a P0 shock | recall | random-minute recall (mean, 5%-95%) | flags per event (day mean) | flags per placebo minute | event minus placebo (day mean, day t) |\n|---|---|---|---|---|---|---|---|")
    for k in ("C1_top25", "C1_top25_within90", "C1_big_1atr", "C1_big_1atr_within90"):
        r = c[k]; print(f"| {k} | {r['moves_in_STK_names']} | {r['flagged_moves']} | {100*r['recall']:.1f}% | {100*r['null_recall_mean']:.1f}% ({r['null_q05']:.0f}-{r['null_q95']:.0f} moves) | {r['flags_per_event']['day_mean']:.3f} | {r['flags_per_placebo_minute']['day_mean']:.3f} | {r['event_minus_placebo']['day_mean']:+.3f}, t {r['event_minus_placebo']['day_t']:+.2f} (n {r['event_minus_placebo']['n']} / {r['event_minus_placebo']['sessions']}) |")
    r = c["C2"]
    for k in ("precision_events", "base_rate_placebo", "lift", "precision_up", "precision_down"): print(md_row(k, r[k], 4))
    print(r["rows_events"], r["rows_placebo"])
