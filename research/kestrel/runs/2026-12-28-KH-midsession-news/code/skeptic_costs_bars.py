"""KH-02 skeptic (costs / universe / data): independent recomputation from the reduced 1-minute grids, plus
decision-time bar facts (gaps = halt candidates, decision-bar range) for P0-size events and their P controls.
Bar study on 2-year history bars (DEV) / Live session bars (HOLDOUT); not Live trades; no trade simulator.
HOLDOUT rows: only the frozen P0 recheck (X, adj_atr_60) and decision-time facts are produced.
Educational only - not financial advice.
usage: python3 skeptic_costs_bars.py dev|holdout"""
import sys
from skeptic_costs_lib import *

split = sys.argv[1]
ev, ct = load(split)
ev = ev[(ev.delay == 0)]
ct = ct[(ct.delay == 0) & (ct.variant == "P")]
rows = pd.concat([ev.assign(kind="event", event_id2=ev.event_id),
                  ct.assign(kind="ctrl", event_id2=ct.event_id)], ignore_index=True)
MINS = sorted(rows.m_ent.unique())
out, rngs = [], {}
for ses, g in rows.groupby("session"):
    z = np.load(f"{S}/bars/{ses}.npz", allow_pickle=False)
    syms = z["syms"].astype(str); ix = {s: i for i, s in enumerate(syms)}
    O, H, L, C, V = (z[k] for k in "OHLCV")
    pres = ~np.isnan(C)
    d = pd.read_parquet(f"{S}/daily/{ses}.parquet").set_index("symbol")
    spy = ix["SPY"]
    with np.errstate(invalid="ignore", divide="ignore"):
        rng = (H - L) / C * 1e4
    rngs[ses] = pd.DataFrame(rng[:, MINS], index=syms, columns=MINS)

    def last_close(i, k):
        k = min(k, 389)
        j = np.flatnonzero(pres[i, :k + 1]) if k >= 0 else []
        return C[i, j[-1]] if len(j) else np.nan

    def spy_close(k):
        v = last_close(spy, k)
        return v if np.isfinite(v) else O[spy, np.flatnonzero(pres[spy])[0]]

    def longest_gap(i, a, b):
        a, b = max(a, 0), min(b, 389)
        best = cur = 0
        for m in range(a, b + 1):
            cur = 0 if pres[i, m] else cur + 1
            best = max(best, cur)
        return best

    for r in g.itertuples():
        i = ix[r.symbol]; ms, md = int(r.m_s), int(r.m_d)
        js = np.flatnonzero(pres[i, md:md + 5])
        me = md + int(js[0]); pdec = O[i, me]
        p0c = last_close(i, ms - 36)
        if np.isnan(p0c):
            p0c = O[i, np.flatnonzero(pres[i])[0]]; spy0 = O[spy, np.flatnonzero(pres[spy])[0]]
        else:
            spy0 = spy_close(ms - 36) if ms - 36 >= 0 else O[spy, np.flatnonzero(pres[spy])[0]]
        sdec = O[spy, me] if pres[spy, me] else spy_close(me - 1)
        beta, atr = d.beta[r.symbol], d.atr14[r.symbol]
        X = (np.log(pdec / p0c) - beta * np.log(sdec / spy0)) * pdec / atr
        side = np.sign(X)
        k = md + 59
        adj = side * (np.log(last_close(i, k) / pdec) - beta * np.log(spy_close(k) / sdec)) * pdec / atr
        npres_day = pres[i].mean()
        out.append(dict(kind=r.kind, session=ses, symbol=r.symbol, event_id=r.event_id2, m_s=ms, m_d=md, m_ent=me,
                        X_own=X, adj60_own=adj, m_ent_tab=int(r.m_ent), X_tab=r.X, adj60_tab=r.adj_atr_60,
                        gap_pre=longest_gap(i, ms - 36, md - 1), gap_stamp=longest_gap(i, ms - 5, md + 4),
                        gap_post=longest_gap(i, me, md + 59), pres_day=npres_day,
                        dec_rng_bp=rng[i, me], dec_vol=V[i, me],
                        med_vol_pre=np.nanmedian(np.where(pres[i, max(ms - 96, 0):max(ms - 36, 1)], V[i, max(ms - 96, 0):max(ms - 36, 1)], np.nan)),
                        first_open=O[i, np.flatnonzero(pres[i])[0]], prev_close=d.prev_close[r.symbol],
                        day_hi=np.nanmax(H[i]), day_lo=np.nanmin(L[i])))
o = pd.DataFrame(out)
# normal decision-bar range: the symbol's median range at the same minute on OTHER sessions of this split (tier)
R = pd.concat(rngs, names=["session", "symbol"]).stack().rename("rng").reset_index().rename(columns={"level_2": "m_ent"})
med = R.groupby(["symbol", "m_ent"])["rng"].agg(["median", "count", "sum"]).reset_index()
o = o.merge(med, on=["symbol", "m_ent"], how="left")
o["norm_rng_bp"] = o["median"]
o.drop(columns=["median", "count", "sum"]).to_parquet(f"{S}/skeptic_costs_bars_{split}.parquet", index=False)
print(split, len(o), "rows; max |X_own - X_tab|", (o.X_own - o.X_tab).abs().max(),
      "max |adj60 diff|", (o.adj60_own - o.adj60_tab).abs().max(), "m_ent mismatch", int((o.m_ent != o.m_ent_tab).sum()))
