"""SOLO-1130 report tables from out/results.json (markdown to stdout). Educational only - not financial advice."""
import json
import sys

R = json.load(open(sys.argv[1]))
S = R["solo"]
short = lambda s: s if len(s) <= 34 else s[:34] + "…"
print("Educational only - not financial advice.\n")
print("sessions", R["sessions"], "weeks", R["weeks"], "SPY % (compounded)", R["spy_pct"], "t bar", round(R["t_bar"], 2))
order = sorted(S, key=lambda s: -min(S[s]["CHECK"]["r_wk"], S[s]["T2"]["r_wk"]))
print("\n## Solo headline (R/week; green weeks of traded weeks; book % vs SPY %)\n")
print("| # | Setup | T2 R/wk | T2 tr/wk | T2 green wk | CHECK R/wk | CHECK tr/wk | CHECK green wk | FIT R/wk | EARLY R/wk | T2 book % vs SPY % | CHECK book % vs SPY % | t (C+T2) | Holm p | bar passes | Viable |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for i, s in enumerate(order, 1):
    x = S[s]; c, t, f, e, b = x["CHECK"], x["T2"], x["FIT"], x["EARLY"], x["bar"]
    print(f"| {i} | `{short(s)}` | {t['r_wk']:+.2f} | {t['trades_wk']} | {t['green_wk']:.0%} | {c['r_wk']:+.2f} | {c['trades_wk']} | {c['green_wk']:.0%} | "
          f"{f['r_wk']:+.2f} | {e['r_wk']:+.2f} | {t['book_pct']:+.1f} vs {t['spy_pct']:+.1f} | {c['book_pct']:+.1f} vs {c['spy_pct']:+.1f} | "
          f"{b['t_ct']} | {b.get('holm_p', '')} | {b['n_pass']}/7 | {'YES' if b['viable'] else 'no'} |")
print("\n## Solo detail per split\n")
print("| Setup | Split | trades | tr/wk | total R | R/wk | avg R | green wk (traded) | green wk (all) | green 3-sess | worst wk | max DD | R w/o best wk | avg R w/o best day | best-day share | t | book %/yr | SPY %/yr |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for s in order:
    for sp in ("EARLY", "T2", "FIT", "CHECK"):
        z = S[s][sp]
        print(f"| `{short(s)}` | {sp} | {z['trades']} | {z['trades_wk']} | {z['total_r']:+.1f} | {z['r_wk']:+.2f} | {z['avg_r'] if z['avg_r'] is not None else ''} | "
              f"{z['green_wk']:.0%} | {z['green_wk_all']:.0%} | {'' if z['green_3s'] is None else format(z['green_3s'], '.0%')} | {z['worst_wk']:+.1f} | {z['max_dd']:+.1f} | "
              f"{z['r_wo_best_wk']:+.1f} | {'' if z['avg_r_wobd'] is None else z['avg_r_wobd']} | {'' if z['best_day_share'] is None else z['best_day_share']}{' (1 day)' if z['one_day'] else ''} | "
              f"{z['t_day']} | {z['book_pct_yr']:+.1f} | {z['spy_pct_yr']:+.1f} |")
print("\n## Pairs / triples (best 4 solos: " + ", ".join(R["best4"]) + ")\n")
print("| Combo | T2 one acct R/wk | T2 separate R/wk (per $100k) | CHECK one acct R/wk | CHECK separate R/wk (per $100k) | green wk C+T2 one / sep | skipped in one acct (netting, slots, halt) | shared sym-days | opposite | corr daily R |")
print("|---|---|---|---|---|---|---|---|---|---|")
for k, e in R["combos"].items():
    o, sp = e["one"], e["sep"]
    pr = e["pairs"]
    sk = e["skips_one"]
    print(f"| {k} | {o['T2']['r_wk']:+.2f} | {sp['T2']['r_wk']:+.2f} ({sp['T2']['r_wk_per_100k']:+.2f}) | {o['CHECK']['r_wk']:+.2f} | "
          f"{sp['CHECK']['r_wk']:+.2f} ({sp['CHECK']['r_wk_per_100k']:+.2f}) | {o['CHECK_T2_wk_green']:.0%} / {sp['CHECK_T2_wk_green']:.0%} | "
          f"{sk.get('netting', 0)}, {sk.get('slots', 0)}, {sk.get('halt', 0)} | {', '.join(str(p['shared_symday']) for p in pr)} | "
          f"{', '.join(str(p['opposite']) for p in pr)} | {', '.join(str(p['corr_all']) for p in pr)} |")
