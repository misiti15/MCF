"""KH-16 skeptic (costs) 03 — recount of the ceiling from the holdout list table, the double-count checks and the
pieces the headline leaves out (borrow on the other lists, overnight gap inside the whole-day fall, when the row is
restricted). Educational only - not financial advice.

Source label: bar study, HOLDOUT, Live session bars (53 sessions 2026-10-06..2026-12-23; 52 with a dated borrow flag)
unless a row says 2-year history bars. Stored-catalogue rows: Live list, Live session bars. No trade, no R.
Post hoc, exploratory: every row is counted in SKEPTIC_COSTS.md; none is a finalist. Nothing is re-tuned.
"""
import json, sys
import numpy as np, pandas as pd

S, OUT = "/home/user/kh16-scratch", sys.argv[1]
L = pd.read_parquet(f"{S}/panel/holdout_outcomes_lists.parquet")
assert L.session.min() >= "2026-06-01" and L.session.max() <= "2026-12-23"
b = lambda s: s.fillna(False).astype(bool)  # noqa: E731
rows = []


def sstat(v, name, **kw):
    v = pd.Series(v).dropna()
    T = len(v)
    se = v.std(ddof=1) / np.sqrt(T) if T > 1 else np.nan
    o = v.sort_values(ascending=False)
    r = dict(row=name, sessions=T, mean=v.mean(), wo_best=o.iloc[1:].mean() if T > 1 else np.nan,
             wo_top2=o.iloc[2:].mean() if T > 2 else np.nan, best_day_share_of_sum=o.iloc[0] / v.sum() if v.sum() > 0 else np.nan,
             se=se, ci_lo=v.mean() - 1.96 * se, ci_hi=v.mean() + 1.96 * se, **kw)
    rows.append(r)
    return r


def share(d, w, mask):
    return d.groupby("session").apply(lambda x: 100 * (x[w] * mask.loc[x.index]).sum() / x[w].sum(), include_groups=False)


lv = L[L.tier == "live"].copy()
d = lv[lv.list == "D950"].copy()
d["blocked"] = b(d.blocked)
d["bor"] = b(d.borrow_ok)
d52 = d[d.session != "2026-10-06"]
# ---- (1) reproduce the claimed cells
sstat(share(d, "S", d.blocked), "A1 BLK(D950) reproduced", claimed=4.66)
sstat(d.groupby("session").apply(lambda x: 100 * x.S_after.sum() / x.S.sum(), include_groups=False), "A2 RSIZE(D950) reproduced", claimed=6.11)
sstat(share(d52, "S", ~d52.blocked & d52.bor), "TAKE (A14d) reproduced, 52 sessions", claimed=89.36)
# ---- (2) double-count checks (identities, pooled over all Live rows)
aft_unblocked = d.S_after.where(~d.blocked, 0.0)
chk = dict(
    rows=len(d), sessions=int(d.session.nunique()),
    one_row_per_name_session=bool(not d.duplicated(["session", "symbol"]).any()),
    S_equals_decpx_minus_ext_over_atr_maxabs=float(((d.dec_px - d.ext_px) / d.atr14 - d.S).abs().max()),
    blocked_rows_S_after_equals_S_maxabs=float((d.S_after - d.S)[d.blocked].abs().max()),
    unblocked_S_after_gt_S=int((aft_unblocked > d.S + 1e-9).sum()),
    pooled_BLK=float(100 * d.S[d.blocked].sum() / d.S.sum()),
    pooled_after_trip_part_of_unblocked=float(100 * aft_unblocked.sum() / d.S.sum()),
    pooled_RSIZE=float(100 * d.S_after.sum() / d.S.sum()),
    pooled_not_borrow_size_52=float(100 * d52.S[~d52.bor].sum() / d52.S.sum()),
    pooled_blocked_size_52=float(100 * d52.S[d52.blocked].sum() / d52.S.sum()),
    pooled_both_size_52=float(100 * d52.S[d52.blocked & ~d52.bor].sum() / d52.S.sum()),
    pooled_untakeable_union_52=float(100 * d52.S[d52.blocked | ~d52.bor].sum() / d52.S.sum()),
    names_on_more_than_one_session=int((d.groupby("symbol").session.nunique() > 1).sum()),
    share_of_D950_rows_also_in_CAT_same_session=float(d.merge(lv[lv.list == "CAT"][["session", "symbol"]], on=["session", "symbol"]).shape[0] / len(d)),
)
# ---- (3) the same ceiling by WHEN the row is looked at (the 'ideal entry' is a hindsight minute)
d["r950"] = b(d.r950)
d["by_t1"] = d.blocked | (b(d.trip_in_move))
d["any_today"] = d.state.isin(["CARRY", "OPEN-UNDER", "INTRADAY"])
sstat(share(d, "S", d.r950), "D950 size in names already restricted at 09:50")
sstat(share(d, "S", d.by_t1), "D950 size in names restricted at some minute of the move (entry..extreme)")
sstat(share(d, "S", d.any_today), "D950 size in names restricted at some minute of the session (no new market short after it)")
sstat(share(d52, "S", d52.any_today | ~d52.bor) if False else share(d52.assign(x=1), "S", (d52.state.isin(["CARRY", "OPEN-UNDER", "INTRADAY"])) | ~d52.bor),
      "D950 size restricted at some minute of the session OR not borrowable (52)")
# equal weight, % weight
sstat(share(d.assign(one=1.0), "one", d.blocked), "A4a rows blocked (equal weight) reproduced", claimed=4.68)
sstat(share(d, "S_pct", d.blocked), "D950 blocked, weighted by % size instead of ATR size")
# ---- (4) TAKE on the other lists (the headline 89.4 is the ATR-ranked liquid list only)
for ls in ("CAT", "D950pct", "W950pct"):
    x = lv[(lv.list == ls) & (lv.session != "2026-10-06")].copy()
    x["blocked"], x["bor"], x["bk"] = b(x.blocked), b(x.borrow_ok), b(x.borrow_known)
    sstat(share(x, "S", x.blocked), f"{ls}: size blocked at the ideal entry (52)")
    sstat(share(x, "S", ~x.bor), f"{ls}: size not shortable / easy-to-borrow, dated flag (unknown = not) (52)",
          borrow_unknown_rows=int((~x.bk).sum()), rows=len(x))
    sstat(share(x, "S", ~x.blocked & x.bor), f"{ls}: TAKE = size takeable, restriction AND dated borrow (52)")
    xk = x[x.bk]
    sstat(share(xk, "S", ~xk.blocked & xk.bor), f"{ls}: TAKE among rows with a known flag only (52)")
    sstat(share(x, "S", b(x.lev_inv)), f"{ls}: size in leveraged / inverse products (52)")
    sstat(share(x, "S", ~b(x.common)), f"{ls}: size in rows that are not common stock (funds, unknown class) (52)")
# ---- (5) whole-day fall: how much is the overnight gap (no intraday short can take it; PREREG counts it as 'after the trip')
for ls in ("DAYDN", "DAYDNpct"):
    x = lv[lv.list == ls].copy()
    x["gap"] = (x.pc - x.o_first).clip(lower=0) / x.atr14
    x["gap"] = np.minimum(x.gap, x.S)
    x["pre950"] = ((x.pc - np.minimum(x.c950, x.pc)) / x.atr14).clip(upper=x.S)       # prior close to the 09:49 close
    x["restr_open"] = x.state.isin(["CARRY", "OPEN-UNDER"])
    x["S_intr"] = x.S - x.gap
    x["S_after_intr"] = np.where(x.restr_open, x.S_after - x.gap, x.S_after).clip(min=0)
    g = x.groupby("session")
    sstat(g.apply(lambda q: 100 * q.S_after.sum() / q.S.sum(), include_groups=False), f"{ls}: RSIZE reproduced",
          claimed={"DAYDN": 17.62, "DAYDNpct": 41.82}[ls])
    sstat(g.apply(lambda q: 100 * q.gap.sum() / q.S.sum(), include_groups=False), f"{ls}: share of the whole-day fall that is the overnight gap")
    sstat(g.apply(lambda q: 100 * q.pre950.sum() / q.S.sum(), include_groups=False), f"{ls}: share of the fall done by the 09:49 close (gap + first 20 min)")
    sstat(g.apply(lambda q: 100 * (q.gap * q.restr_open).sum() / q.S_after.sum() if q.S_after.sum() > 0 else np.nan, include_groups=False),
          f"{ls}: share of the 'after the trip' size that is overnight gap of carried / opened-under names")
    sstat(g.apply(lambda q: 100 * q.S_after_intr.sum() / q.S_intr.sum(), include_groups=False),
          f"{ls}: after-trip share of the INTRADAY fall (gap out of both sides)")
# ---- (6) stored Live catalogue rows (the list the registry names): restriction + borrow
pl = pd.read_parquet(f"{S}/panel/holdout_outcomes_plive.parquet")
pl = pl[(pl.side.astype(str).str.lower().isin(["down", "dn", "-1", "short"])) | (pl.side == -1)] if pl.side.dtype != object or True else pl
cat_rows = []
for st, x in pl.groupby("set"):
    x = x[b(x.good_session) & b(x.in_pack) & x.pc.notna()]
    for nm_, y in (("all decision times", x), ("decided from 09:50", x[~b(x.before_0950)]), ("decided before 09:50", x[b(x.before_0950)])):
        if not len(y):
            continue
        bl, bo, bk = b(y.blocked), b(y.borrow_ok), b(y.borrow_known)
        w = y.move_atr.abs()
        cat_rows.append(dict(set=st, rows_kind=nm_, rows=len(y), sessions=y.session.nunique(), restricted_rows_pct=100 * bl.mean(),
                             restricted_size_pct=100 * w[bl].sum() / w.sum(), borrow_known_rows=int(bk.sum()),
                             not_borrow_rows_pct_of_known=100 * (~bo[bk]).mean() if bk.any() else np.nan,
                             takeable_rows_pct_of_known=100 * (~bl & bo)[bk].mean() if bk.any() else np.nan,
                             takeable_size_pct_of_known=100 * w[bk & ~bl & bo].sum() / w[bk].sum() if bk.any() else np.nan,
                             side_values=str(sorted(y.side.astype(str).unique()))))
pd.DataFrame(cat_rows).to_csv(f"{OUT}/03c_stored_catalogue_takeable.csv", index=False, float_format="%.3f")
print(pd.DataFrame(cat_rows).to_string())
T = pd.DataFrame(rows)
T.to_csv(f"{OUT}/03a_ceiling_recount.csv", index=False, float_format="%.4f")
json.dump(chk, open(f"{OUT}/03b_double_count_checks.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 110)
print(T[["row", "sessions", "mean", "wo_best", "wo_top2", "ci_lo", "ci_hi", "claimed"]].to_string())
print(json.dumps(chk, indent=1))
