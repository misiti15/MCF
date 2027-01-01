"""KH-16 skeptic (statistics) 01 - re-derive the headline rows with independent code.
Educational only - not financial advice.  Bar study; reads the already-scored holdout panel; re-tunes nothing.
Writes skeptic_stats/01_rederive.csv and 01_per_session_*.csv."""
import os, math, json
import numpy as np, pandas as pd
P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_stats")
rng = np.random.default_rng(16)

def nw(x, lags=5):
    x = np.asarray(x, float); n = len(x); d = x - x.mean(); v = (d*d).sum()/n
    for j in range(1, lags+1):
        v += 2*(1-j/(lags+1))*(d[j:]*d[:-j]).sum()/n
    return math.sqrt(v/n)

def summ(name, s, null=0.0, src=""):
    """s: per-session Series in date order."""
    s = s.dropna().sort_index(); x = s.to_numpy(float); n = len(x)
    m = x.mean(); sd = x.std(ddof=1); se = sd/math.sqrt(n)
    o = np.argsort(-x)
    boot = rng.choice(x, (20000, n)).mean(axis=1)
    # bootstrap-t (studentised) interval, handles skew
    bs = rng.choice(x, (20000, n)); bm = bs.mean(axis=1); bsd = bs.std(axis=1, ddof=1)
    tt = (bm - m)/np.where(bsd > 0, bsd/math.sqrt(n), np.nan)
    q = np.nanquantile(tt, [0.025, 0.975])
    pos = int((x > null).sum()); neg = int((x < null).sum())
    k_ = pos + neg
    sign_p = min(1.0, 2*sum(math.comb(k_, i) for i in range(0, min(pos, neg)+1))/2**k_) if k_ else float("nan")
    dd_ = x - null; dd_ = dd_[dd_ != 0]; r_ = pd.Series(np.abs(dd_)).rank().to_numpy(); nn_ = len(dd_)
    w_ = r_[dd_ > 0].sum(); zw = (w_ - nn_*(nn_+1)/4)/math.sqrt(nn_*(nn_+1)*(2*nn_+1)/24) if nn_ > 5 else float("nan")
    wil_p = math.erfc(abs(zw)/math.sqrt(2)) if nn_ > 5 else float("nan")   # normal approx, two-sided (ties not corrected)
    # lag-1 autocorrelation of the session series
    ac1 = float(np.corrcoef(x[1:], x[:-1])[0, 1]) if n > 3 else float("nan")
    return {"row": name, "source": src, "sessions": n, "mean": m, "null": null, "sd": sd,
            "day_t": (m-null)/se, "nw5_t": (m-null)/nw(x), "ci_t_lo": m-1.96*se, "ci_t_hi": m+1.96*se,
            "ci_pct_lo": np.quantile(boot, .025), "ci_pct_hi": np.quantile(boot, .975),
            "ci_boott_lo": m - q[1]*se, "ci_boott_hi": m - q[0]*se,
            "wo_best": np.delete(x, o[:1]).mean(), "wo_top2": np.delete(x, o[:2]).mean(),
            "wo_top5": np.delete(x, o[:5]).mean(), "median": np.median(x),
            "share_sessions_over_null": pos/n, "sign_p": sign_p, "wilcoxon_p": wil_p, "ac1": ac1,
            "mde80_5pct_1s": 2.49*se, "mde80_at_gate_t2p5": (2.50+0.84)*se, "best_day": str(s.index[o[0]])}

ses = pd.read_csv(P+"sessions.csv")
ho = ses[(ses.block == "holdout") & ses.scored]
tier = dict(zip(ho.session, ho.tier))
rows = []
# ---------------- lane A ----------------
li = pd.read_parquet(P+"holdout_outcomes_lists.parquet")
li = li[li.session.isin(ho.session)]
d = li[(li.list == "D950") & li.ref_ok].copy()
d["Sa"] = d.S_after.fillna(d.S_after_any).fillna(0.0)
d["bS"] = d.S*d.blocked.astype(bool)
for t, lab in (("live", "HOLDOUT Live session bars"), ("2y", "HOLDOUT 2-year history bars")):
    g = d[d.tier == t].groupby("session")
    blk = 100*g.bS.sum()/g.S.sum(); rs = 100*g.Sa.sum()/g.S.sum()
    rows.append(summ(f"A1 BLK(D950) [{t}]", blk, 5, lab)); rows.append(summ(f"A2 RSIZE(D950) [{t}]", rs, 5, lab))
    pd.DataFrame({"BLK": blk, "RSIZE": rs, "rows": g.size(), "blocked_rows": g.blocked.sum()}).to_csv(
        os.path.join(OUT, f"01_per_session_A_{t}.csv"))
    # state split of blocked size
    dd = d[d.tier == t]
    print(t, "pooled BLK", 100*dd.bS.sum()/dd.S.sum(), "rows blocked by state", dd[dd.blocked.astype(bool)].state.value_counts().to_dict(), "n", len(dd))
nm = pd.read_parquet(P+"holdout_outcomes_names.parquet", columns=["session","symbol","tier","in_uliq","ref_ok","carry","dn950_rank","rdn950_rk","dn950_left_atr","r_e","borrow_ok","borrow_known","b_shortable","b_etb","common","state","atr14","pc","c950","c1554","pd_low_ratio","borrow_snap_date","borrow_built_after_0950","open_under","t10","m_e","kind","cls3","r950","atr_pct","adv20"])
nm = nm[nm.session.isin(ho.session)]
u = nm[nm.in_uliq & nm.ref_ok].copy()
u["on"] = u.dn950_rank.between(1, 25)
def a3(g):
    c = g[g.carry.astype(bool)]; o = g[~g.carry.astype(bool)]
    return pd.Series({"v": 100*(c.on.mean()-o.on.mean()) if len(c) >= 3 else np.nan, "nc": len(c)})
for t in ("live", "2y"):
    v = u[u.tier == t].groupby("session").apply(a3)
    rows.append(summ(f"A3 carry-over [{t}]", v.v, 0, t))
# ---------------- lane C: C1 ----------------
den = u[(u.rdn950_rk >= 0) & (u.rdn950_rk < 50) & u.on & (u.dn950_left_atr >= 0.25)].copy()
den["restr"] = den.r_e.astype(bool)
den["bok"] = den.borrow_ok.fillna(False).astype(bool) & den.borrow_known.fillna(False).astype(bool)
den["nt"] = den.restr | ~den.bok
L = den[(den.tier == "live") & den.borrow_snap_date.notna() & (den.borrow_snap_date.astype(str) != "")]
g = L.groupby("session")
c1 = 100*g.nt.mean(); c1r = 100*g.restr.mean()
rows.append(summ("C1 dated flag [live]", c1, 5, "HOLDOUT Live session bars, 52"))
rows.append(summ("C1 restriction only [live]", c1r, 5, "HOLDOUT Live session bars, 52"))
rows.append(summ("C1 borrow-only add-on [live] (C1 - restriction only)", c1-c1r, 0, "HOLDOUT Live session bars, 52"))
R = den[den.tier == "2y"]
rows.append(summ("C1 restriction only [2y]", 100*R.groupby("session").restr.mean(), 5, "HOLDOUT 2-year history bars"))
L.assign(unk=~L.borrow_known.fillna(False).astype(bool)).groupby("session").agg(n=("nt","size"), nt=("nt","sum"), restr=("restr","sum"), unk=("unk","sum")).to_csv(os.path.join(OUT, "01_per_session_C1_live.csv"))
print("C1 live names", len(L), "not takeable", int(L.nt.sum()), "restricted", int(L.restr.sum()),
      "borrow-only", int((L.nt & ~L.restr).sum()), "of which unknown flag", int((L.nt & ~L.restr & ~L.borrow_known.fillna(False).astype(bool)).sum()),
      "states", L[L.restr].state.value_counts().to_dict())
# ---------------- lane B: B1, B2 ----------------
ev = pd.read_parquet(P+"holdout_outcomes_events.parquet"); pr = pd.read_parquet(P+"holdout_outcomes_pairs.parquet")
e = ev[ev.side == "dn"].copy(); e["a30"] = (e.o_next-e.c30)/e.atr14
k = e.set_index(["session", "symbol", "line"]).a30
pm = pr[(pr.kind == "main") & (pr.ctl_rank > 0)].copy()
pm["xa"] = k.reindex(pd.MultiIndex.from_frame(pm[["session", "x_symbol", "x_line"]])).to_numpy()
pm["ca"] = k.reindex(pd.MultiIndex.from_frame(pm[["session", "ctl_symbol", "ctl_line"]])).to_numpy()
q = pm[pm.xa.notna() & pm.ca.notna()]
v = q.groupby(["session", "x_symbol"]).agg(xa=("xa", "first"), ca=("ca", "mean")).reset_index(); v["d"] = v.xa-v.ca
b1 = v.groupby("session").d.mean()
rows.append(summ("B1 [all 141]", b1, 0, "HOLDOUT both tiers"))
for t in ("2y", "live"):
    rows.append(summ(f"B1 [{t}]", b1[[s for s in b1.index if tier[s] == t]], 0, t))
print("B1 trips", len(v), "pooled", v.d.mean())
b = u[u.c950.notna() & u.c1554.notna() & (u.atr14 > 0)].copy(); b["y"] = (b.c1554-b.c950)/b.atr14
A = b[b.carry.astype(bool)].groupby("session").y.agg(["mean", "size"]); Bn = b[(b.pd_low_ratio > .90) & (b.pd_low_ratio <= .93)].groupby("session").y.agg(["mean", "size"])
j = A.join(Bn, lsuffix="a", rsuffix="b", how="inner"); j = j[(j.sizea >= 2) & (j.sizeb >= 2)]
rows.append(summ("B2 day 2 [all 141]", j.meana-j.meanb, 0, "HOLDOUT both tiers"))
pd.DataFrame({"b1": b1}).to_csv(os.path.join(OUT, "01_per_session_B1.csv"))
df = pd.DataFrame(rows); df.to_csv(os.path.join(OUT, "01_rederive.csv"), index=False, float_format="%.5f")
pd.set_option("display.width", 300, "display.max_columns", 40)
print(df.round(4).T.to_string())
