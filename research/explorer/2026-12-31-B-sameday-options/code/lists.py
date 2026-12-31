"""B22 lists, built from pre-event data and option-contract DATES only (no intraday bar, no return of the study window is read here).
  python lists.py S    control pool for Block S -> results/controls_S.csv, results/expiry_check.csv
  python lists.py W    Block W pairs -> results/pairs_W.csv
  python lists.py X    expiry dates for every study symbol -> scratch lists/expiries.parquet
Educational only - not financial advice."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, lib, fetch
D = lib.D; TREAT = lib.WAVE1 + lib.WAVE2
REUSE = {"B"}
XW = [("2024-01-12", "2024-10-31"), ("2025-03-01", "2026-12-31")]       # Alpaca keeps expired contracts from 2024-01-12


def cal():
    f = D + "/lists/cal.csv"
    if not os.path.exists(f):
        r = [x["t"][:10] for a, b in lib.split_range("2015-12-01", lib.LAST) for x in lib.pages("bars", ["SPY"], a, b, timeframe="1Day", adjustment="raw")["SPY"]]
        lib.guard_dates(r); pd.Series(sorted(r), name="date").to_csv(f, index=False)
    return list(pd.read_csv(f).date)


def ranked(tag, minpx):
    """Common stocks of a ranking window: median dollar volume, median true range / prior close (raw bars), last close. One class per company."""
    d = pd.read_parquet(f"{D}/lists/rank_{tag}.parquet").sort_values(["sym", "day"]); a = fetch.assets().set_index("symbol"); nd = d.day.nunique()
    pc = d.groupby("sym").c.shift(); d["tr"] = (np.fmax(d.h, pc) - np.fmin(d.l, pc)) / pc; d["dv"] = d.c * d.v
    g = d.groupby("sym").agg(n=("c", "size"), dv=("dv", "median"), atr_pct=("tr", "median"), last=("c", "last"), last_day=("day", "last"), dead=("dead", "first")).reset_index()
    g["name"] = g.sym.map(a.name).fillna(""); fund = (g.name.str.contains(lib.FUND, case=False, regex=True) & ~g.sym.isin(lib.KEEP)) | g.sym.isin(lib.DROP)
    g["why"] = np.select([g.n < 0.8 * nd, g.last_day < d.day.max(), fund, g.last < minpx], ["thin history", "not trading at window end", "fund / note / unit / preferred (name)", f"close < ${minpx}"], "")
    g = g[g.why == ""].copy(); g["co"] = g.sym.replace(lib.CLS); g = g.sort_values("dv", ascending=False).drop_duplicates("co"); g["sym"] = g.co      # one class per company, named by its main class
    g["rank"] = np.arange(1, len(g) + 1); return g.drop(columns=["co", "why"]), nd


def exp_all(syms, wins, threads=8):
    J = [(s, a, b) for s in syms for a, b in wins]
    def one(j):
        try: return [(j[0], k, v) for k, v in lib.expiries(*j).items()]
        except ValueError as e: return [(j[0], "ERR " + str(e)[:60], 0)]
    with ThreadPoolExecutor(threads) as ex: r = [y for x in ex.map(one, J) for y in x]
    e = pd.DataFrame(r, columns=["sym", "date", "n_calls"]); bad = e[e.date.str.startswith("ERR")]
    if len(bad): print("contract list errors:", bad.sym.unique()[:20])
    e = e[~e.date.str.startswith("ERR")]; lib.guard_dates(e.date if len(e) else ["2000-01-01"]); e["wd"] = pd.to_datetime(e.date).dt.dayofweek; return e


def nearest(t, pool, k, replace):
    """k nearest pool rows per row of t on (log dollar volume, atr_pct), both scaled to unit variance over t + pool."""
    al = pd.concat([t, pool]); sx, sy = np.log(al.dv).std(), al.atr_pct.std(); used = set(); out = []
    for _, r in t.iterrows():
        q = pool[~pool.sym.isin(used)] if not replace else pool
        dist = np.sqrt(((np.log(q.dv) - np.log(r.dv)) / sx) ** 2 + ((q.atr_pct - r.atr_pct) / sy) ** 2).sort_values()
        for i in dist.index[:k]: out.append((r.sym, q.sym[i], round(float(dist[i]), 3))); used.add(q.sym[i])
    return pd.DataFrame(out, columns=["a", "b", "dist"])


def S():
    c = cal(); g, nd = ranked("S", 20); ix = {d: i for i, d in enumerate(c)}
    t = g[g.sym.isin(TREAT)].copy(); assert len(t) == 11, sorted(set(TREAT) - set(t.sym))
    p = g[~g.sym.isin(TREAT)].head(50).copy()
    e = exp_all(list(p.sym) + TREAT, [("2026-01-20", "2026-12-30")]); e.to_parquet(D + "/lists/exp_S_2026.parquet"); mw = e[e.wd.isin([0, 2])]
    st = mw.groupby("sym").date.agg(["size", "min", "max"]); nfri = e[e.wd == 4].groupby("sym").size()
    p["n_mon_wed"] = p.sym.map(st["size"]).fillna(0).astype(int); p["first_mon_wed"] = p.sym.map(st["min"]).fillna(""); p["n_fri"] = p.sym.map(nfri).fillna(0).astype(int)
    p["status"] = np.where(p.n_mon_wed > 0, "dropped: Monday / Wednesday expiry in 2026", np.where(p.n_fri == 0, "dropped: no option contracts listed", ""))
    ok = p[p.status == ""].index[:30]; p.loc[ok, "status"] = "kept"; p.loc[p.status == "", "status"] = "spare (beyond the 30 most liquid)"; p["kept"] = (p.status == "kept").astype(int)
    t["n_mon_wed"] = t.sym.map(st["size"]).fillna(0).astype(int); t["first_mon_wed"] = t.sym.map(st["min"]).fillna(""); t["n_fri"] = t.sym.map(nfri).fillna(0).astype(int)
    t["status"] = "treated wave " + np.where(t.sym.isin(lib.WAVE1), "1", "2"); t["kept"] = 0
    k = p[p.kept == 1]; m = nearest(t, k, 3, True); t["matched"] = t.sym.map(m.groupby("a").b.agg(" ".join)); p["matched"] = ""
    o = pd.concat([t, p]).rename(columns=dict(sym="symbol", dv="median_dollar_vol", atr_pct="median_tr_pct", last="close_2026_01_15"))
    o[["symbol", "name", "rank", "median_dollar_vol", "median_tr_pct", "close_2026_01_15", "n_fri", "n_mon_wed", "first_mon_wed", "status", "kept", "matched"]].to_csv(lib.RES + "/controls_S.csv", index=False, float_format="%.6g")
    # expiry check for the 11 treated names
    R = []
    for s in TREAT:
        x = e[e.sym == s]; mon = sorted(x.date[x.wd == 0]); wed = sorted(x.date[x.wd == 2]); pre = lib.EV1 if s in lib.WAVE1 else lib.EV2; first = min(mon[:1] + wed[:1]) if mon or wed else ""
        sess = [d for d in c if d >= first and pd.Timestamp(d).dayofweek in (0, 2)] if first else []; miss = [d for d in sess if d not in set(mon + wed)]; last = max(mon + wed) if first else ""
        off = abs(ix[first] - ix[pre]) if first in ix and pre in ix else 999
        R.append(dict(symbol=s, wave=1 if s in lib.WAVE1 else 2, prereg_event=pre, first_mon_expiry=mon[0] if mon else "", first_wed_expiry=wed[0] if wed else "", event_date=first, sessions_off=off, stays_in_wave=int(off <= 10),
                      n_mon_wed_expiries=len(mon) + len(wed), last_mon_wed_expiry=last, mon_wed_sessions_without_expiry=len(miss), dates_without_expiry=" ".join(miss), note=""))
    for _, r in p[p.n_mon_wed > 0].iterrows(): R.append(dict(symbol=r.sym, wave=0, prereg_event="", event_date=r.first_mon_wed, n_mon_wed_expiries=r.n_mon_wed, note="pool name with Monday / Wednesday expiries (later addition): dropped from controls"))
    pd.DataFrame(R).to_csv(lib.RES + "/expiry_check.csv", index=False)
    print(o[["symbol", "rank", "median_dollar_vol", "median_tr_pct", "n_fri", "n_mon_wed", "first_mon_wed", "status"]].to_string()); print(pd.DataFrame(R).drop(columns=["dates_without_expiry"]).to_string()); print(m.to_string())


def W():
    c = cal(); g, nd = ranked("W", 10); cand = g[(g["rank"] >= 101) & (g["rank"] <= 700)].copy(); print(len(g), "ranked", len(cand), "candidates", "no asset name:", (cand.name == "").sum())
    f = D + "/lists/exp_W_screen.parquet"
    if not os.path.exists(f): exp_all(list(cand.sym), [("2024-02-01", "2024-03-28")], 12).to_parquet(f)
    e = pd.read_parquet(f); six = ["2024-02-02", "2024-02-09", "2024-02-23", "2024-03-01", "2024-03-08", "2024-03-22"]; third = ["2024-02-16", "2024-03-15"]
    has = e.groupby("sym").date.agg(set); cand["n6"] = [len(has.get(s, set()) & set(six)) for s in cand.sym]; cand["n3"] = [len(has.get(s, set()) & set(third)) for s in cand.sym]
    cand["status"] = np.select([cand.n6 == 6, (cand.n6 == 0) & (cand.n3 == 2)], ["weeklies", "monthly-only"], "dropped")
    print(cand.status.value_counts().to_string()); mo = cand[cand.status == "monthly-only"].head(60); wk = cand[cand.status == "weeklies"]
    m = nearest(mo, wk, 1, False); names = list(m.a) + list(m.b)
    f = D + "/lists/exp_W_all.parquet"
    if not os.path.exists(f): exp_all(names, XW, 12).to_parquet(f)
    x = pd.read_parquet(f); tf = lib.third_fridays(); fr = pd.DataFrame(dict(date=[d for d in c if d >= "2024-04-01" and pd.Timestamp(d).dayofweek == 4 and d not in tf]))
    fr["q"] = pd.PeriodIndex(pd.to_datetime(fr.date), freq="Q").astype(str); Q = sorted(fr.q.unique()); have = x.groupby("sym").date.agg(set)
    share = {s: fr.assign(h=fr.date.isin(have.get(s, set()))).groupby("q").h.mean() for s in names}        # share of non-third Fridays with an expiry, per quarter
    def first_change(s, weekly):
        for q in Q:
            v = share[s][q]
            if (v < 0.8) if weekly else (v > 0): return q
        return ""
    cs = cand.set_index("sym"); R = []
    for i, r in m.iterrows():
        qa, qb = first_change(r.a, False), first_change(r.b, True); q = min([z for z in (qa, qb) if z] or [""])
        R.append(dict(match_id=f"W{i + 1:02d}", monthly=r.a, weekly=r.b, dist=r.dist, monthly_rank=cs["rank"][r.a], weekly_rank=cs["rank"][r.b], monthly_dollar_vol=cs.dv[r.a], weekly_dollar_vol=cs.dv[r.b],
                      monthly_tr_pct=cs.atr_pct[r.a], weekly_tr_pct=cs.atr_pct[r.b], monthly_changed_q=qa, weekly_changed_q=qb, dropped_from_q=q))
    R = pd.DataFrame(R); R["note"] = ""
    for i, r in R.iterrows():                                # ticker reuse: today's bars under this ticker belong to a different company than the 2024 option contracts
        if r.monthly in REUSE or r.weekly in REUSE: R.loc[i, "dropped_from_q"] = "2024Q1"; R.loc[i, "note"] = "ticker reuse (B = Barnes Group options in 2024, Barrick bars): pair never used"
    R.to_csv(lib.RES + "/pairs_W.csv", index=False, float_format="%.6g"); cand.to_csv(D + "/lists/cand_W.csv", index=False)
    print(R.to_string()); print("pairs", len(R), "never dropped", (R.dropped_from_q == "").sum())


def X():
    """Expiry dates for every study symbol; reuses the lists already pulled for the S and W names."""
    S = fetch.study(); w = pd.read_parquet(D + "/lists/exp_W_all.parquet"); s26 = pd.read_parquet(D + "/lists/exp_S_2026.parquet"); sn = sorted(set(s26.sym) & set(S))
    etf = [x for x in S if x in lib.INDEX + lib.SECTOR + lib.CBLOCK]; rest = sorted(set(S) - set(etf) - set(w.sym) - set(sn)); assert not rest, rest
    e = pd.concat([w[w.sym.isin(S)], s26[s26.sym.isin(sn)], exp_all([x for x in sn if x not in set(w.sym)], [("2025-03-01", "2026-01-19"), ("2026-12-31", "2026-12-31")], 6), exp_all(etf, XW, 6)])
    e = e.groupby(["sym", "date", "wd"], as_index=False).n_calls.max(); lib.guard_dates(e.date); e.to_parquet(D + "/lists/expiries.parquet")
    print(len(e), e.sym.nunique(), "of", len(S), "symbols with contracts", sorted(set(S) - set(e.sym)), "requests", lib.N[0])


if __name__ == "__main__": {"S": S, "W": W, "X": X}[sys.argv[1]]()
