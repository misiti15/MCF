"""KH-16 skeptic (costs) 06 — how much of the list size exists only as a one-bar wick (a low no order could take),
and what the ceiling cells are without those rows. Educational only - not financial advice.

Source label: bar study, HOLDOUT, Live session bars (53 sessions 2026-10-06..2026-12-23), D950 list rows and the
builder's full-session 1-minute paths (panel holdout_outcomes_paths). A row is a WICK row when at least half of its
size (decision price - extreme low) lies below both the open and the close of the extreme bar, i.e. inside one
1-minute bar's lower shadow. Post hoc, exploratory, counted; never a finalist. Nothing re-tuned.
"""
import json, sys
import numpy as np, pandas as pd

S, OUT = "/home/user/kh16-scratch", sys.argv[1]
L = pd.read_parquet(f"{S}/panel/holdout_outcomes_lists.parquet")
P = pd.read_parquet(f"{S}/panel/holdout_outcomes_paths.parquet").set_index(["session", "symbol"])
b = lambda s: s.fillna(False).astype(bool)  # noqa: E731
out, res = [], {}
for ls in ("D950", "D950pct", "W950pct", "CAT"):
    d = L[(L.tier == "live") & (L.list == ls)].copy()
    wick, have = np.zeros(len(d)), np.zeros(len(d), bool)
    for i, r in enumerate(d.itertuples()):
        if (r.session, r.symbol) not in P.index or not (0 <= r.t1 < 390):
            continue
        p = P.loc[(r.session, r.symbol)]
        o, c, lo = float(p.O[int(r.t1)]), float(p.C[int(r.t1)]), float(p.L[int(r.t1)])
        if not np.isfinite(lo) or abs(lo - r.ext_px) > 1e-6 * max(1.0, r.ext_px):
            continue
        have[i] = True
        wick[i] = max(0.0, min(o, c) - lo) / max(1e-12, r.dec_px - r.ext_px)
    d["have"], d["wick_frac"] = have, wick
    d["wick_row"] = d.have & (d.wick_frac >= 0.5)
    d["blocked"] = b(d.blocked)
    d["bor"] = b(d.borrow_ok)
    g = d.groupby("session")
    blk = g.apply(lambda x: 100 * x.S[x.blocked].sum() / x.S.sum(), include_groups=False)
    k = d[~d.wick_row]
    blk2 = k.groupby("session").apply(lambda x: 100 * x.S[x.blocked].sum() / x.S.sum(), include_groups=False)
    wsz = g.apply(lambda x: 100 * x.S[x.wick_row].sum() / x.S.sum(), include_groups=False)
    # size with the wick cut off: the extreme replaced by min(open, close) of the extreme bar for every row
    d["S_body"] = d.S * (1 - np.where(d.have, np.minimum(d.wick_frac, 1.0), 0.0))
    blk3 = d.groupby("session").apply(lambda x: 100 * x.S_body[x.blocked].sum() / x.S_body.sum(), include_groups=False)
    d52, k52 = d[d.session != "2026-10-06"], k[k.session != "2026-10-06"]
    take = d52.groupby("session").apply(lambda x: 100 * x.S[~x.blocked & x.bor].sum() / x.S.sum(), include_groups=False)
    take2 = k52.groupby("session").apply(lambda x: 100 * x.S[~x.blocked & x.bor].sum() / x.S.sum(), include_groups=False)
    out.append(dict(list=ls, rows=len(d), rows_with_path=int(d.have.sum()), wick_rows=int(d.wick_row.sum()),
                    wick_rows_pct=100 * d.wick_row.mean(), wick_size_pct_session_mean=wsz.mean(),
                    size_inside_wicks_pct_pooled=100 * (d.S - d.S_body).sum() / d.S.sum(),
                    blocked_claimed_recount=blk.mean(), blocked_without_wick_rows=blk2.mean(), blocked_on_body_size=blk3.mean(),
                    take_recount_52=take.mean(), take_without_wick_rows_52=take2.mean(),
                    wick_rows_blocked=int((d.wick_row & d.blocked).sum()),
                    wick_rows_that_trip_the_proxy_in_the_wick=int((d.wick_row & (d.t10 == d.t1)).sum())))
    if ls == "D950":
        d[d.wick_row].sort_values("S", ascending=False)[["session", "symbol", "kind", "t0", "t1", "dec_px", "ext_px", "S", "S_pct", "wick_frac",
            "state", "t10", "blocked"]].head(40).to_csv(f"{OUT}/06b_d950_wick_rows_top40.csv", index=False, float_format="%.4f")
T = pd.DataFrame(out)
T.to_csv(f"{OUT}/06a_wick_rows_by_list.csv", index=False, float_format="%.3f")
pd.set_option("display.width", 250)
print(T.T.to_string())
