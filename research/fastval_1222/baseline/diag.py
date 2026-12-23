"""Where a method's trades differ from live: missing / extra trades by cause, and the matched-pair R gap by part.
Usage: diagnose(pred_df, pred_signals_df_or_None, cover, which="calibration"). Educational only - not financial advice."""
import numpy as np, pandas as pd
import score_method as SM

def bucket(status, reason):
    r = str(reason or "").lower(); s = str(status or "")
    if "submitted" in s or s in ("shadow_entered",): return "entered"
    if "shortable" in r or "etb" in r or "split-tape" in r: return "shortability (ETB / split-tape)"
    if "daily loss limit" in r or "halted" in r or "shock" in r: return "ARENA latch / halt"
    if any(k in r for k in ("max positions", "lot cap", "burst", "twin", "opposite side", "already in symbol",
                            "max concurrent", "position mismatch", "same setup")) or s == "rejected": return "ARENA slots / caps / burst"
    if "spread" in r or "quote" in r or "crosscheck" in r or "through" in r or "passed at quote" in r: return "spread / quote at decision"
    if "cost filter" in r: return "cost filter (0.15R)"
    if "liquidity" in r or "price below" in r or "size <" in r: return "size / price limits"
    return "other: " + r[:40]

def _near(sig, key, t, tol=SM.TOL_S):
    g = sig.get(key)
    if g is None: return None, False
    d = (g.ts_utc - t).abs().dt.total_seconds()
    if (d <= tol).any():
        return g.loc[d.idxmin()], True
    return None, True   # signalled that day, other time

def diagnose(pred, pred_sig, cover, which="calibration", scope="all"):
    L = SM.load_live(); names = SM.setups_for(which)
    L = L[L.setup.isin(names)].copy(); P = pred[pred.setup.isin(names)].copy()
    P["entry_utc"] = SM._utc(P.entry_time); P["date"] = P.entry_utc.dt.tz_convert(SM.NY).dt.strftime("%Y-%m-%d")
    cover = cover.copy(); cover["date"] = cover.date.astype(str).str[:10]
    L = L[SM._cover_mask(L, cover)].reset_index(drop=True); P = P[SM._cover_mask(P, cover)].reset_index(drop=True)
    pairs = SM._match(L, P); li = {a for a, _ in pairs}; pi = {b for _, b in pairs}
    ls = pd.read_parquet(SM.HERE / "live_signals.parquet"); ls = ls[ls.setup.isin(names)].copy()
    ls["ts_utc"] = SM._utc(ls.ts); ls["date"] = ls.day.astype(str).str[:10]
    LS = {k: g for k, g in ls.groupby(["setup", "symbol", "date"])}
    PS = {}
    if pred_sig is not None and len(pred_sig):
        ps = pred_sig.rename(columns={"strategy": "setup"}); ps = ps[ps.setup.isin(names)].copy()
        ps["ts_utc"] = SM._utc(ps.ts); ps["date"] = ps.day.astype(str).str[:10]
        PS = {k: g for k, g in ps.groupby(["setup", "symbol", "date"])}
    rows = []
    for i, r in L.iterrows():
        if i in li: continue
        s, any_day = _near(PS, (r.setup, r.symbol, r.date), r.entry_utc)
        if s is not None: why = "method skipped: " + bucket(s.status, s.reason) if bucket(s.status, s.reason) != "entered" else "method entered, no lot / other bar"
        elif any_day: why = "timing: method signalled on another bar"
        else: why = "method never signalled (data / features / universe / poll)" if PS else "no method signals logged"
        rows.append(dict(kind="missing", why=why, r=r.r, setup=r.setup, date=r.date))
    for j, r in P.iterrows():
        if j in pi: continue
        s, any_day = _near(LS, (r.setup, r.symbol, r.date), r.entry_utc)
        if s is not None:
            b = bucket(s.status, s.reason)
            why = "live skipped: " + b if b != "entered" else "live submitted, no fill / other lot"
        elif any_day: why = "timing: live signalled on another bar"
        else: why = "live never signalled (data / poll timing / universe)"
        rows.append(dict(kind="extra", why=why, r=r.r, setup=r.setup, date=r.date))
    D = pd.DataFrame(rows)
    tab = D.groupby(["kind", "why"]).r.agg(n="count", sum_r="sum", avg_r="mean").reset_index() if len(D) else pd.DataFrame()
    if len(tab): tab["share_of_live"] = tab.n / len(L)
    # matched-pair R gap by part
    a = np.array([x for x, _ in pairs]); b = np.array([y for _, y in pairs])
    lv, pv = L.loc[a].reset_index(drop=True), P.loc[b].reset_index(drop=True)
    risk = (lv.entry - lv.stop).abs()
    gap = pv.r.values - lv.r.values
    part = {"pairs": len(pairs), "mean_gap": float(gap.mean()) if len(gap) else None}
    if "entry" in pv:
        e = -(pv.entry.values - lv.entry.values) * lv.side.values / risk.values
        same = (pv.exit_reason.astype(str).str.replace("scaled+", "", regex=False).values == lv.exit_reason.astype(str).str.replace("scaled+", "", regex=False).values)
        part.update(entry_fill_R=float(np.nanmean(e)),
                    exit_reason_differs_share=float(1 - same.mean()),
                    gap_from_exit_reason_mismatch_R=float(gap[~same].sum() / len(gap)),
                    gap_same_exit_reason_R=float(gap[same].sum() / len(gap)),
                    exit_mix={f'{k[0]}->{k[1]}': int(v) for k, v in pd.crosstab(lv.exit_reason.astype(str).values, pv.exit_reason.astype(str).values).stack().loc[lambda x: x > 0].sort_values(ascending=False).head(8).items()})
    return tab, part, D
