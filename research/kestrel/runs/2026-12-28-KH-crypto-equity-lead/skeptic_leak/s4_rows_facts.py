"""KH-03 skeptic (LEAK) step 4: timing facts read off the builder's follower rows, and two splits of cell 7 with own
code. Educational only - not financial advice. Bar study; hedged drift in bp before costs; not Live trades.
Rows marked ROBUSTNESS are exploratory, post-hoc, counted, never finalists.
"""
import json, math, os, pickle
import numpy as np, pandas as pd
from sk_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}
cols = ["event_id", "def_id", "session", "split", "symbol", "group", "t", "t0", "delay", "m_ref", "m_e", "entry_late", "has_entry",
        "has_bar_t", "has_ref", "valid_5", "valid_15", "valid_30", "T_e_is_open", "S_e_is_open", "exit_min_5", "exit_min_15",
        "exit_min_30", "nb_sess", "nb_obs"]
r = pd.read_parquet(f"{S}/rows.parquet", columns=cols)
r = r[r.split.isin(["dev", "holdout"])]
g = r[r.has_entry.astype(bool)]
OUT["clock"] = {
    "rows": int(len(r)), "earliest_shock_minute": int(r.t.min()), "latest_shock_minute": int(r.t.max()),
    "earliest_shock_window_start_t0": int(r.t0.min()), "earliest_reference_minute": int(r[r.m_ref >= 0].m_ref.min()),
    "entry_minus_shock_minute_counts_by_delay": {str(d): (x.m_e - x.t).value_counts().sort_index().to_dict() for d, x in g.groupby("delay")},
    "entries_at_or_before_the_decision (m_e <= t)": int((g.m_e <= g.t).sum()),
    "entries_in_the_minute_right_after_the_shock_bar_at_delay_2": int(((g.delay == 2) & (g.m_e == g.t + 1)).sum()),
    "earliest_entry_minute_by_delay": {str(d): int(x.m_e.min()) for d, x in g.groupby("delay")},
    "hedge_or_spy_entry_not_an_open": int(((~g.T_e_is_open.astype(bool)) | (~g.S_e_is_open.astype(bool))).sum()),
    "reference_minute_not_before_t0": int((r[r.m_ref >= 0].m_ref >= r[r.m_ref >= 0].t0).sum()),
    "beta_sessions_min": int(r.nb_sess.min()), "beta_sessions_max": int(r.nb_sess.max()),
}
d2 = r[r.delay == 2]
known = d2.has_bar_t.astype(bool) & d2.has_ref.astype(bool) & d2.has_entry.astype(bool)
OUT["rows_dropped_only_by_a_future_bar_test (delay 2)"] = {
    f"h{h}": {"dropped": int((known & ~d2[f"valid_{h}"].astype(bool)).sum()), "of": int(known.sum())} for h in (5, 15, 30)}
for h in (5, 15, 30):
    v = d2[d2[f"valid_{h}"].astype(bool)]
    OUT[f"exit_bar_offset_h{h} (exit minute - (entry + h - 1))"] = (v[f"exit_min_{h}"] - (v.m_e + h - 1)).value_counts().sort_index().to_dict()

# ---- cell 7 (IBIT 4-sigma, STK, 5 minutes): market-shock split and tier split, own code
W = World(); P = pickle.load(open(f"{S}/skeptic_leak_priors.pkl", "rb")); sig, bet, pit = P["sig"], P["bet"], P["pit"]
spy = W.C[:, IX["SPY"]]
rows = []
for (i, t, side, z, ret) in W.shocks("IBIT", sig["IBIT"], 4.0):
    d = W.days[i]
    if W.block[d] not in ("dev", "holdout"):
        continue
    vals = [f for s in STK if pit[s][i] and np.isfinite(bet["IBIT"][s][0][i])
            for f in [W.follower(i, t, side, s, "IBIT", bet["IBIT"][s][0][i], bet["IBIT"][s][1][i], 5)] if f]
    if len(vals) < 3:
        continue
    zs = [abs(math.log(spy[i, m] / spy[i, m - 1]) / sig["SPY"][i]) for m in (t, t - 1)]
    rows.append({"session": d, "split": W.block[d], "tier": W.tier[d], "t": t, "side": side, "spy2": max(zs) >= 2,
                 "spy_same_dir": side * math.log(spy[i, t] / spy[i, t - 1]) > 0,
                 **{c: float(np.mean([v[c] for v in vals])) for c in ("H", "raw", "trig", "spy", "bTtrig", "bSspy")}})
E = pd.DataFrame(rows)
c7 = {}
for sp in ("dev", "holdout"):
    x = E[E.split == sp]
    for tag, y in (("SPY |z| >= 2 in t or t-1", x[x.spy2]), ("no SPY move (crypto-only shock)", x[~x.spy2])):
        c7[f"{sp}|{tag}"] = {c: day_stats(y, c) for c in ("H", "raw", "trig")}
        print(f"cell 7 {sp:8s} {tag:32s} H   {fmt(c7[f'{sp}|{tag}']['H'])}")
        print(f"       {'':8s} {'':32s} raw {fmt(c7[f'{sp}|{tag}']['raw'])}")
x = E[(E.split == "holdout")]
for tr in ("2y", "live"):
    for tag, y in (("all", x[x.tier == tr]), ("crypto-only", x[(x.tier == tr) & ~x.spy2]), ("with SPY move", x[(x.tier == tr) & x.spy2])):
        c7[f"holdout|{tr}|{tag}"] = day_stats(y, "H")
        print(f"cell 7 holdout tier {tr:4s} {tag:14s} {fmt(c7[f'holdout|{tr}|{tag}'])}")
OUT["cell7_splits (ROBUSTNESS, 2 configurations)"] = c7
# share of holdout cell-7 events by month
OUT["cell7_events_by_month"] = E.groupby([E.split, E.session.str[:7]]).size().unstack(0).fillna(0).astype(int).to_dict()
json.dump(OUT, open(f"{HERE}/s4_rows_facts.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in OUT.items() if not k.startswith("cell7")}, indent=1, default=str))
