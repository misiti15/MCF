"""STEADY-1201 rules: report tables from out/finalists.json + out/oos_results.json (no new scoring). Closest 5 =
highest mean of CHECK and T2 after-cost R/trade (post-hoc ordering, descriptive only). Writes out/tables.md.
Educational only - not financial advice."""
import json
import os
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/out"
F = json.load(open(OUT + "/finalists.json")); R = json.load(open(OUT + "/oos_results.json"))
L = ["# STEADY-1201 rules: finalist tables", "", "*Educational only — not financial advice.*", "",
     "Pass bars per block: R>0 and Bonferroni-20 z ≥ 2.5 (raw day-t ≥ 3.42); green days ≥ 60%; green weeks ≥ 70%; "
     "positive months ≥ 75%; positive on SPY up/down/flat days; best-day share < 20%; mean R > random p95.", ""]
L += ["## FIT (search block, 170 sessions)", "", "| F | side | rule | n | trades/day | avg R | day-t | green days |", "|---|---|---|---|---|---|---|---|"]
for f in F:
    x = f["fit"]
    L.append(f"| F{f['rank']:02d} | {'L' if f['side'] > 0 else 'S'} | {f['desc']} | {x['n']} | {x['tpd']:.1f} | {x['avg']:+.3f} | {x['t']:.2f} | {x['green']:.0%} |")
def cell(o):
    if o["n"] < 3:
        return ["0"] + ["—"] * 11
    b = o["by_spy"]
    return [str(o["n"]), f"{o['tpd']:.1f}", f"{o['avg']:+.3f}", f"{o['gross']:+.3f}", f"{o['t']:.2f}" if o['t'] == o['t'] else "nan",
            f"{o['green']:.0%}", f"{o['green_weeks']:.0%}", f"{o['pos_months']:.0%}", f"{b['up']:+.0f}/{b['down']:+.0f}/{b['flat']:+.0f}",
            "n/a (total ≤ 0)" if o["best_share"] is None else f"{o['best_share']:.0%}", f"{o['rand_mean']:+.3f} / {o['rand_p95']:+.3f}",
            f"{sum(o['pass'].values())}/7"]
for P in ["CHECK", "T2"]:
    L += ["", f"## {P} (scored once)", "", "| F | n | trades/day | avg R | gross R | day-t | green days | green weeks | + months | SPY up/down/flat total R | best-day share | random mean / p95 | bars met |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for o in R[P]:
        L.append(f"| F{o['rank']:02d} | " + " | ".join(cell(o)) + " |")
def m(o, k, d=-9):
    return o.get(k, d) if o["n"] >= 3 else d
score = sorted(range(len(F)), key=lambda i: -(m(R["CHECK"][i], "avg") + m(R["T2"][i], "avg")) / 2)
L += ["", "## The 5 closest (highest mean after-cost R/trade over CHECK and T2; post-hoc ordering)", ""]
for i in score[:5]:
    f = F[i]; L.append(f"**F{f['rank']:02d}** {'long' if f['side'] > 0 else 'short'}: {f['desc']}")
    for P in ["CHECK", "T2"]:
        o = R[P][i]
        miss = []
        miss.append(f"R/trade {o['avg']:+.3f} (need > 0 with raw t ≥ 3.42; t {o['t']:.2f}, short by {3.42 - o['t']:.2f})")
        if o["green"] < .6: miss.append(f"green days {o['green']:.0%} (−{.6 - o['green']:.0%})")
        if o["green_weeks"] < .7: miss.append(f"green weeks {o['green_weeks']:.0%} (−{.7 - o['green_weeks']:.0%})")
        if o["pos_months"] < .75: miss.append(f"+months {o['pos_months']:.0%} (−{.75 - o['pos_months']:.0%})")
        neg = [k for k, v in o["by_spy"].items() if v <= 0]
        if neg: miss.append("negative on SPY " + "/".join(f"{k} ({o['by_spy'][k]:+.0f}R)" for k in neg))
        if not o["pass"]["one_day"]: miss.append("one-big-day n/a (total R ≤ 0)" if o["best_share"] is None else f"best-day {o['best_share']:.0%}")
        miss.append(("beats" if o["pass"]["random"] else "does not beat") + f" random p95 ({o['avg']:+.3f} vs {o['rand_p95']:+.3f})")
        L.append(f"- {P}: misses " + "; ".join(miss))
    L.append("")
open(OUT + "/tables.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[-20:]))
