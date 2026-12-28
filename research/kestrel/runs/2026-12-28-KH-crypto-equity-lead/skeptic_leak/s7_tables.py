"""KH-03 skeptic (LEAK): markdown tables for SKEPTIC_LEAK.md from the JSON results of s1..s5 (no new computation).
Educational only - not financial advice."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
J = {k: json.load(open(f"{HERE}/{k}.json")) for k in ("s1_recompute", "s3_robust", "s4_rows_facts", "s5_estimator")}
HEAD = "| row | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t |\n|---|---|---|---|---|---|---|---|"

def row(label, s):
    label = label.replace("|z|", "abs z").replace("|", ", ")
    if not s.get("n"):
        return f"| {label} | 0 | | | | | | |"
    bs = "n/a (total <= 0)" if s["best_share"] is None else f"{100 * s['best_share']:.0f}%"
    f = lambda v: "n/a" if v is None or v != v else f"{v:+.2f}"
    return f"| {label} | {s['n']} / {s['sessions']} | {f(s['avg_day'])} | {f(s['avg_event'])} | {f(s['wo_best'])} | {f(s['wo_top2'])} | {bs} | {s['day_t']:+.2f} |"

NAME = {"P0_cell2": "P0 = cell 2 (IBIT 1m 3 sigma, 18 stocks, 15 min)", "F2_cell7": "cell 7 (IBIT 1m 4 sigma, 18 stocks, 5 min)",
        "F1_cell22": "cell 22 (ETHA 1m 3 sigma, ether set, 5 min)"}
print("### A1. The three frozen cells, own code (hedged drift, bp before costs)\n\n" + HEAD)
for k, nm in NAME.items():
    r = J["s1_recompute"][k]
    for sp, lab in (("dev", "DEV"), ("holdout", "HOLDOUT"), ("holdout_2y", "HOLDOUT, 2-year history bars"), ("holdout_live", "HOLDOUT, Live session bars")):
        s = r[sp]["H"] if "H" in r[sp] else r[sp]
        print(row(f"{nm} - {lab}", s))
print("\n### A2. Stocks' raw carry and the trigger's own continuation (bp)\n\n" + HEAD)
for k, nm in NAME.items():
    r = J["s1_recompute"][k]
    for sp in ("dev", "holdout"):
        print(row(f"{nm} - {sp.upper()} stocks' raw carry", r[sp]["raw"]))
        print(row(f"{nm} - {sp.upper()} trigger's own continuation", r[sp]["trig"]))
print("\n### A3. Entry ladder (hedged drift, bp). close_t = priced at the shock bar's own close: not takeable\n\n" + HEAD)
for k, v in J["s3_robust"]["entry_ladder"].items():
    key, tag, sp = k.split("|")
    print(row(f"{NAME[key].split(' (')[0]} - {tag} - {sp.upper()}", v["H"]))
print("\n### A4. Hedge-ratio checks (hedged drift, bp)\n\n" + HEAD)
for k, v in J["s3_robust"]["hedge"].items():
    p = k.split("|")
    if len(p) == 3:
        print(row(f"{NAME[p[0]].split(' (')[0]} - {p[1].upper()} - 60-session beta", v)); continue
    for lam in ("0.0", "0.5", "1.5"):
        print(row(f"{NAME[p[0]].split(' (')[0]} - {p[1].upper()} - trigger hedge x {lam}", v[f"H_trigger_hedge_x{lam}"]))
print("\n### A5. Decomposition (means of day means, bp) and realised hedge slope\n")
print("| cell, block | H | stocks raw | beta x trigger | beta x SPY | realised slope on beta x trigger (se) | intercept bp (session-clustered t) |\n|---|---|---|---|---|---|---|")
for k, v in J["s3_robust"]["hedge"].items():
    p = k.split("|")
    if len(p) == 3: continue
    o = v["ols_raw_on_hedge_legs"]
    print(f"| {NAME[p[0]].split(' (')[0]}, {p[1].upper()} | {v['H']['avg_day']:+.2f} | {v['raw']['avg_day']:+.2f} | {v['bTtrig']['avg_day']:+.2f} | {v['bSspy']['avg_day']:+.2f} | {o['slope_on_bT_trigger']:.2f} ({o['slope_se']:.2f}) | {o['intercept_bp']:+.2f} ({o['intercept_t_cluster']:+.2f}) |")
print("\n### A6. Placebo excess (event drift minus the mean of its placebo minutes, bp)\n\n" + HEAD.replace("| row |", "| row (events without a placebo) |"))
for k, v in J["s3_robust"]["placebo"].items():
    key, mode, sp = k.split("|")
    print(row(f"{NAME[key].split(' (')[0]} - {mode} - {sp.upper()} ({v['events_without_placebo']})", v["excess"]))
print("\n### A7. Spot BTC/USD 3-sigma 1-minute shocks as the trigger clock (18 stocks, 15 min, hedge IBIT + SPY, bp)\n\n" + HEAD)
for k, v in J["s3_robust"]["spot_trigger"].items():
    if k == "overlap": continue
    print(row(k, v["H"]))
print("\n### A8. Cell 7 split by market move and by bar tier (hedged drift, bp)\n\n" + HEAD)
for k, v in J["s4_rows_facts"]["cell7_splits (ROBUSTNESS, 2 configurations)"].items():
    print(row(k, v["H"] if "H" in v else v))
print("\n### A9. All 24 registered cells on DEV, own code (hedged drift, bp; DEV bar: day t >= 2.52 and the other DEV conditions)\n\n" + HEAD.replace("| day t |", "| day t | DEV bar |").replace("|---|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|---|---|"))
for k, v in J["s3_robust"]["dev_24_cells"].items():
    print(row(f"cell {k}: {v['def']}", v) + (" pass |" if v["pass_dev"] else " |"))
