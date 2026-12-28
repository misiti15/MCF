"""Print a compact view of <split>_results.json. Educational only - not financial advice."""
import json, sys
R = json.load(open(sys.argv[1]))
def f(s, k=2):
    if not s or not s.get("n"): return "n 0"
    bs = "n/a" if s["best_share"] is None else f"{100*s['best_share']:.0f}%"
    w = lambda x: "n/a" if x is None else f"{x:+.{k}f}"
    return (f"n {s['n']} / {s['sessions']} | avg(day) {s['avg_day']:+.{k}f} | per-ev {s['avg_event']:+.{k}f} | w/o best {w(s['wo_best'])} | "
            f"w/o top2 {w(s['wo_top2'])} | share {bs} | t {s['day_t']:+.2f}")
for key, c in R["cells"].items():
    print(f"\n===== {key}: {c['def']} {c['set']} h{c['h']} rows {c['follower_rows']}")
    print(" H        ", f(c["H"]))
    for x in ("raw_bp", "trig_bp", "spy_bp", "up", "down"): print(f" {x:9s}", f(c[x]))
    for t, s in c["by_bar_tier"].items(): print(f" tier {t:4s}", f(s))
    for k, s in c["D12_placebo"].items(): print(f" D12 {k:24s}", f(s))
    print(" D6 ctl   ", f(c["D6_ctl"])); print(" D6 diff  ", f(c.get("D6_cell_minus_ctl")))
    print(" D10 SPY  ", f(c["D10_SPY"])); print(" D18 QQQ  ", f(c["D18_QQQ"]))
    print(" D11 noSPY", f(c["D11_no_spy2"])); print(" D11 SPY2 ", f(c["D11_with_spy2"]))
    for dl, s in c["delay"].items(): print(f" delay {dl} H", f(s["H"]), "\n         raw", f(s["raw"]))
    print(" D16 raw-strict", f(c["D16"]["raw_minus_strict"]), "| cost", round(c["D16"]["cost_strict_bp_avg"], 2), round(c["D16"]["cost_lr8_bp_avg"], 2))
    print(" D16 raw-lr8   ", f(c["D16"]["raw_minus_lr8"]))
    for t in ("low", "high"): print(f" D17 {t:5s}", f(c["D17"][t]), "| cost", c["D17"][t].get("cost_strict_bp"))
    print(" cost", c["trade"]["cost"])
    for dl in ("delay2", "delay5", "delay1"):
        for form, v in c["trade"][dl].items():
            print(f" {dl} {form:13s}", " || ".join(f"{k}: {f(v[k], 3)}" for k in ("gross_R", "R_lr8", "R_strict")) if dl == "delay2" else "R_strict: " + f(v["R_strict"], 3))
P = R["P0_descriptive"]
print("\n===== P0 descriptive")
for k in ("D3_EX", "D4_TRE_min2"):
    for h, s in P[k].items(): print(f" {k} h{h}", f(s))
print(" MIN_15", f(P["MIN_15"])); print(" D7 confirmed", f(P["D7_confirmed"]), "unconfirmed", P["D7_unconfirmed_n"])
for k in ("G_pos", "G_nonpos", "diff"): print(" D13", k, f(P["D13"][k]))
print(" D13 slope", P["D13"]["fill_slope"])
for g, o in P["D15_speed"].items(): print(" speed", g, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()})
for sym, s in P["D5_per_name"].items(): print(f" D5 {sym:5s}", f(s), "| cost", round(s["cost_strict_bp"], 1))
print(" months", P["events_by_month"])
C = P["capture_INFRA"]
print(" C1", {k: v for k, v in C["C1"].items() if not isinstance(v, dict)}); print("   per event", f(C["C1"]["flags_per_event"], 4)); print("   excess", f(C["C1"]["event_minus_placebo"], 4))
print(" C2", {k: v for k, v in C["C2"].items() if not isinstance(v, dict)}); print("   precision", f(C["C2"]["precision_events"], 4)); print("   lift", f(C["C2"]["lift"], 4))
if "verdict" in R: print("\nVERDICT", json.dumps(R["verdict"], indent=1)); print("scored sessions", R.get("scored_sessions"))
