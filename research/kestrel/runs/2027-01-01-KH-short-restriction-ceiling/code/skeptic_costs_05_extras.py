"""KH-16 skeptic (costs) 05 — three small follow-ups: (a) did the paper broker fill Live market shorts AT OR UNDER the
bid in names the proxy calls restricted (what Rule 201 forbids); (b) M4 as registered in spirit (a list that ignores
the restriction against the same list without the restricted rows), paired by session; (c) what the borrow-only
names of C1 are. Educational only - not financial advice.

Sources: (a) Live (journal.db, `mcf-data` branch = workflow key `primary`, paper run), restriction = bar proxy, Live
session bars, 2026-10-06..2026-12-23; (b), (c) bar study, HOLDOUT, Live session bars (52 sessions) and 2-year history
bars (88 sessions) shown apart; R after LR8, engine "bar study". Post hoc, exploratory, counted; never a finalist.
"""
import json, sys
import numpy as np, pandas as pd

S, OUT = "/home/user/kh16-scratch", sys.argv[1]
b = lambda s: s.fillna(False).astype(bool)  # noqa: E731
res = {}
# ---- (a)
f = pd.read_csv(f"{OUT}/01b_live_restricted_fills.csv")
import sqlite3
con = sqlite3.connect(f"file:{S}/skc/journal.db?mode=ro", uri=True)
tr = pd.read_sql_query("select symbol,date,entry_time,entry,meta,broker_order_id from trades where run_id=1 and side=-1 and date<='2026-12-23'", con)


def _m(s):
    try:
        return json.JSONDecoder().raw_decode(s)[0] if isinstance(s, str) and s.startswith("{") else {}
    except ValueError:
        return {}


mm = tr.meta.map(_m)
tr["bid"], tr["ask"] = mm.map(lambda m: m.get("bid")), mm.map(lambda m: m.get("ask"))
x = f.merge(tr[["symbol", "date", "entry_time", "bid", "ask"]], on=["symbol", "date", "entry_time"], how="left")
k = x.bid.notna() & (x.bid > 0)
res["a_restricted_live_fills"] = dict(
    n=len(x), with_signal_quote=int(k.sum()),
    filled_at_or_under_signal_bid=int((x.entry[k] <= x.bid[k] + 1e-9).sum()),
    filled_above_signal_bid=int((x.entry[k] > x.bid[k] + 1e-9).sum()),
    filled_at_or_above_signal_ask=int((x.entry[k] >= x.ask[k] - 1e-9).sum()),
    median_entry_minus_bid_bp=float(((x.entry[k] - x.bid[k]) / x.bid[k] * 1e4).median()),
    note="the bid is the signal-time quote (seconds before the fill), not the NBB at the fill: a fill above it can still be at the then-current bid")
al = tr.dropna(subset=["bid"])
res["a_all_live_short_fills"] = dict(n=len(al), filled_at_or_under_signal_bid=int((al.entry <= al.bid + 1e-9).sum()),
                                     median_entry_minus_bid_bp=float(((al.entry - al.bid) / al.bid * 1e4).median()))
# ---- (b)
nm = pd.read_parquet(f"{S}/panel/holdout_outcomes_names.parquet", columns=[
    "session", "symbol", "tier", "in_uliq", "rdn950_rk", "ts_valid", "common", "ref_ok", "r_e", "borrow_ok", "ts_R_lr8", "ts_R_quote",
    "dn950_rank", "dn950_left_atr", "kind", "cls3", "lev_inv", "class_known", "state"])
nm = nm[nm.in_uliq & (nm.rdn950_rk >= 0) & (nm.rdn950_rk < 50)]
rows = []
for tier in ("live", "2y"):
    t = nm[(nm.tier == tier) & b(nm.ts_valid) & b(nm.common) & b(nm.ref_ok)]
    if tier == "live":
        t = t[t.session != "2026-10-06"]
    for col in ("ts_R_lr8", "ts_R_quote"):
        a = t.groupby("session")[col].mean()                       # restriction ignored
        f_ = t[~b(t.r_e)].groupby("session")[col].mean()           # restricted rows dropped
        d = (f_ - a).dropna()
        se = d.std(ddof=1) / np.sqrt(len(d))
        o = d.sort_values()
        rows.append(dict(tier=tier, cost=col, sessions=len(d), n_all=len(t), n_restricted=int(b(t.r_e).sum()),
                         pooled_all=t[col].mean(), pooled_free=t[~b(t.r_e)][col].mean(), pooled_restricted=t[b(t.r_e)][col].mean(),
                         m4_mean_of_sessions=d.mean(), m4_wo_most_negative_day=o.iloc[1:].mean(), m4_wo_2_most_negative=o.iloc[2:].mean(),
                         day_t=d.mean() / se, ci_lo=d.mean() - 1.96 * se, ci_hi=d.mean() + 1.96 * se))
M = pd.DataFrame(rows)
M.to_csv(f"{OUT}/05b_m4_restriction_ignored_vs_dropped.csv", index=False, float_format="%.4f")
print(M.to_string())
# ---- (c)
lv = nm[(nm.tier == "live") & (nm.session != "2026-10-06") & nm.dn950_rank.between(1, 25) & b(nm.ref_ok) & (nm.dn950_left_atr >= 0.25)]
bo = lv[~b(lv.r_e) & ~b(lv.borrow_ok)]
res["c_borrow_only_names"] = dict(n=len(bo), by_kind=bo.kind.fillna("unknown").value_counts().to_dict(), by_cls3=bo.cls3.fillna("unknown").value_counts().to_dict(),
                                  lev_inv=int(b(bo.lev_inv).sum()), symbols=sorted(bo.symbol.unique().tolist()))
rs = lv[b(lv.r_e)]
res["c_restricted_names"] = dict(n=len(rs), by_cls3=rs.cls3.fillna("unknown").value_counts().to_dict(), lev_inv=int(b(rs.lev_inv).sum()),
                                 also_not_borrowable=int((~b(rs.borrow_ok)).sum()))
res["c_denominator_by_cls3"] = lv.cls3.fillna("unknown").value_counts().to_dict()
json.dump(res, open(f"{OUT}/05_counts.json", "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
