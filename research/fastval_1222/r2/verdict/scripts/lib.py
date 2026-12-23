"""VERDICT library: variants, per-setup records, rules, bias, random effects. Educational only - not financial advice."""
import re, math, json
import numpy as np, pandas as pd
import common as C
SM = C.SM

def fam(s):
    t = s.split("-")[0]
    if t.startswith("GEN"): return "GEN"
    if t.startswith("CWT") or re.match(r"^L\d", t): return t
    u = re.sub(r"\d+$", "", t)
    return u or t

# ------------------------------------------------------------------ quotes / variants
_QD = None
def qdict():
    global _QD
    if _QD is None:
        qs = [pd.read_parquet(C.F + "/r1/vendors/quotes.parquet")]
        import os
        if os.path.exists(C.V + "/quotes_v.parquet"): qs.append(pd.read_parquet(C.V + "/quotes_v.parquet"))
        Q = pd.concat(qs); Q["t"] = pd.to_datetime(Q.t, utc=True).dt.floor("ms")
        _QD = {(s, t.value): (b, a) for s, t, b, a in zip(Q.symbol, Q.t, Q.bid, Q.ask)}
    return _QD

def touch(sym, ts, side_buy):
    """side_buy: array bool (True -> ask)."""
    QD = qdict(); out = np.full(len(sym), np.nan)
    for i, (s, t, b) in enumerate(zip(sym, ts, side_buy)):
        v = QD.get((s, pd.Timestamp(t).floor("ms").value))
        if v is not None and v[0] == v[0]:
            out[i] = v[1] if b else v[0]
    return out

def reprice(P, entry_off_s, d_x=57, k_x=0.5, k_e=0.0, guard=0.03):
    """VQ mechanism. entry_off_s: scalar or array of seconds after the replay entry."""
    P = P.copy(); risk = (P.entry - P.stop).abs().values; s = P.side.values
    off = np.broadcast_to(np.asarray(entry_off_s, float), (len(P),))
    ts = P.entry_utc.values.astype("datetime64[ns]") + (off * 1e9).astype("timedelta64[ns]")
    e = touch(P.symbol.values, pd.to_datetime(ts, utc=True), s > 0) * (1 + s * k_e / 1e4)
    miss_e = ~np.isfinite(e) | (np.abs(e / P.entry.values - 1) > guard); e = np.where(miss_e, P.entry.values, e)
    r = P.r.values - s * (e - P.entry.values) / risk
    m = P.exit_reason.astype(str).str.contains("flatten").values
    ft = [(pd.Timestamp(f"{d} 15:55", tz=C.NY) + pd.Timedelta(seconds=d_x)).tz_convert("UTC") for d in P.date.values[m]]
    x = touch(P.symbol.values[m], ft, s[m] < 0) * (1 - s[m] * k_x / 1e4)
    miss_x = ~np.isfinite(x) | (np.abs(x / P.exit.values[m] - 1) > guard); x = np.where(miss_x, P.exit.values[m], x)
    r[m] = r[m] + s[m] * (x - P.exit.values[m]) / risk[m]
    P["r"] = r
    P.attrs["missing_quotes"] = int(miss_e.sum() + miss_x.sum())
    return P

def variants(P, with_q=True):
    out = {"V0": P.copy()}
    a = P.copy(); a["r"] = a.r - 0.036; out["VA"] = a
    if with_q: out["VQ"] = reprice(P, 30.0)
    return out

# ------------------------------------------------------------------ per-setup records
def day_table(D):
    g = D.groupby(["setup", "date"]).r.agg(["count", "sum"]).reset_index()
    return g

def setup_stats(D):
    """D: lots (setup, date, r). One row per setup with the rule inputs."""
    rows = []
    for s, g in D.groupby("setup"):
        dd = g.groupby("date").r.agg(["count", "sum"]).sort_index()
        n = int(dd["count"].sum()); tot = float(dd["sum"].sum()); avg = tot / n
        days = len(dd)
        best = dd["sum"].idxmax()
        wo = (tot - dd.loc[best, "sum"]) / (n - dd.loc[best, "count"]) if n > dd.loc[best, "count"] else float("nan")
        share = dd.loc[best, "sum"] / tot if tot > 0 else float("nan")
        means = (dd["sum"] / dd["count"]).values
        t = 0.0
        if days > 2 and means.std(ddof=1) > 0:
            t = means.mean() / (means.std(ddof=1) / math.sqrt(days))
        rows.append(dict(setup=s, n=n, days=days, avg=avg, wo=wo, best_share=share, green=float((dd["sum"] > 0).mean()),
                         t_day=t, last10=float(dd["sum"].tail(10).sum()),
                         shrunk=n / (n + 150) * avg + 150 / (n + 150) * (-0.10),
                         day_var=float(np.var(means, ddof=1)) if days > 1 else float("nan")))
    return pd.DataFrame(rows).set_index("setup")

def verdicts(st):
    v = pd.DataFrame(index=st.index)
    v["BAR2_shrunk"] = st.shrunk > 0
    v["BAR2_full"] = (st.shrunk > 0) & (st.n >= 30) & (st.days >= 8) & (st.wo > 0) & (st.green >= 0.5) & (st.days >= 15) & (st.best_share.fillna(1) < 0.5)
    v["FOOTRACE_keep"] = ~((st.days >= 15) & (st.n >= 30) & (st.avg <= 0) & (st.wo <= 0) & (st.t_day <= -1.5))
    v["RETIRE_keep"] = ~((st.days >= 20) & (st.n >= 150) & (st.wo <= -0.10) & (st.last10 <= 0))
    v["SIGN_WO"] = st.wo > 0
    return v

def _kappa(tp, fp, fn, tn):
    n = tp + fp + fn + tn
    if not n: return None
    po = (tp + tn) / n; pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / n ** 2
    return None if pe == 1 else (po - pe) / (1 - pe)

def confusion(vp, vl):
    out = {}
    for c in vp.columns:
        p = vp[c].astype(bool); l = vl[c].astype(bool)
        tp = int((p & l).sum()); fp = int((p & ~l).sum()); fn = int((~p & l).sum()); tn = int((~p & ~l).sum())
        n = tp + fp + fn + tn
        out[c] = dict(n=n, both_good=tp, false_PASS=fp, false_FAIL=fn, both_bad=tn, agree=(tp + tn) / n if n else None,
                      false_pass_share_of_live_bad=fp / (fp + tn) if fp + tn else None,
                      false_fail_share_of_live_good=fn / (tp + fn) if tp + fn else None,
                      majority_baseline_agree=max(tp + fn, fp + tn) / n if n else None,
                      kappa=_kappa(tp, fp, fn, tn))
    return out

# ------------------------------------------------------------------ bias
def restrict(D, names, scope):
    D = D[D.setup.isin(names)]
    D = D[SM._cover_mask(D, C.COVER)]
    if scope == "clean":
        bad = SM.bound_setup_days()
        D = D[[(s, d) not in bad for s, d in zip(D.setup, D.date)]]
    return D

def level_bias(P, L, names, scope="all", min_n=10, B=2000, seed=7):
    p = restrict(P, names, scope); l = restrict(L, names, scope)
    ps = p.groupby("setup").r.agg(["count", "mean"]); ls = l.groupby("setup").r.agg(["count", "mean"])
    j = ls.join(ps, lsuffix="_l", rsuffix="_p", how="inner")
    j = j[(j.count_l >= min_n) & (j.count_p >= min_n)]
    d = (j.mean_p - j.mean_l)
    rng = np.random.default_rng(seed)
    bs = [d.values[rng.integers(0, len(d), len(d))].mean() for _ in range(B)] if len(d) > 1 else [np.nan]
    # trade-weighted over the same setups, session bootstrap
    p2 = p[p.setup.isin(j.index)]; l2 = l[l.setup.isin(j.index)]
    dp = p2.groupby("date").r.agg(["count", "sum"]); dl = l2.groupby("date").r.agg(["count", "sum"])
    dd = dp.join(dl, lsuffix="_p", rsuffix="_l", how="outer").fillna(0)
    tw = dd.sum_p.sum() / dd.count_p.sum() - dd.sum_l.sum() / dd.count_l.sum()
    tb = []
    for _ in range(B):
        k = dd.iloc[rng.integers(0, len(dd), len(dd))]
        tb.append(k.sum_p.sum() / k.count_p.sum() - k.sum_l.sum() / k.count_l.sum())
    return dict(setups=int(len(j)), setup_level=float(d.mean()), setup_level_ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                share_optimistic=float((d > 0).mean()), trade_weighted=float(tw),
                trade_weighted_ci=[float(np.percentile(tb, 2.5)), float(np.percentile(tb, 97.5))],
                mae=float(d.abs().mean()), median=float(d.median())), j.assign(d=d)

# ------------------------------------------------------------------ random effects
def paired_d(P, L, names, scope="all", min_n=10):
    p = restrict(P, names, scope); l = restrict(L, names, scope)
    rows = []
    for s in names:
        a = p[p.setup == s]; b = l[l.setup == s]
        if len(a) < min_n or len(b) < min_n: continue
        dp = a.groupby("date").r.agg(["count", "sum"]); dl = b.groupby("date").r.agg(["count", "sum"])
        dd = dp.join(dl, lsuffix="_p", rsuffix="_l", how="outer").fillna(0)
        Np, Nl = dd.count_p.sum(), dd.count_l.sum(); mp, ml = dd.sum_p.sum() / Np, dd.sum_l.sum() / Nl
        e = (dd.sum_p - mp * dd.count_p) / Np - (dd.sum_l - ml * dd.count_l) / Nl
        G = len(dd); se = math.sqrt((e ** 2).sum() * G / max(G - 1, 1))
        ml_day = (dl["sum"] / dl["count"]); mp_day = (dp["sum"] / dp["count"])
        rows.append(dict(setup=s, fam=fam(s), d=mp - ml, se=se, live=ml, pred=mp, n_l=int(Nl), n_p=int(Np),
                         days_l=len(dl), days_p=len(dp), var_l=float(ml_day.var(ddof=1)) if len(dl) > 1 else np.nan,
                         var_p=float(mp_day.var(ddof=1)) if len(dp) > 1 else np.nan))
    return pd.DataFrame(rows)

def dl_tau2(d, se):
    se = np.maximum(np.nan_to_num(se, nan=1.0), 0.01)
    w = 1 / se ** 2; mu = (w * d).sum() / w.sum(); Q = (w * (d - mu) ** 2).sum(); k = len(d)
    c = w.sum() - (w ** 2).sum() / w.sum()
    return max(0.0, (Q - (k - 1)) / c), float(mu), float(Q)

def worth(tab):
    tau2, mu, Q = dl_tau2(tab.d.values, tab.se.values)
    sl = float(np.nanmedian(tab.var_l)); sr = float(np.nanmedian(tab.var_p))
    M = lambda N: sl / (tau2 + sr / N)
    n20 = sr / (sl / 20 - tau2) if sl / 20 > tau2 else float("inf")
    return dict(k=int(len(tab)), shared_bias=mu, tau=math.sqrt(tau2), tau2=tau2, Q=Q, sigma_l2=sl, sigma_r2=sr,
                M_of_1=M(1), M_of_23=M(23), M_of_60=M(60), M_of_120=M(120), M_inf=(sl / tau2 if tau2 > 0 else float("inf")),
                replay_sessions_for_20_live=n20)
