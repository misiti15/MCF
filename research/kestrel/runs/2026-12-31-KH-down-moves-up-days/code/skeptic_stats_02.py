# Educational only — not financial advice
"""KH-06 skeptic (STATISTICS) part 2: lane C per-session series (already scored; no new ranking) + a multiplicity
tally of the holdout rows. POST-HOC arithmetic on the analysts' per-session files. Bar study; engine of every R:
"KH-04 bar-return event study with costs" (LR8-strict). Not Live trades."""
import json, math, os, glob
import numpy as np, pandas as pd
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(RUN, "skeptic_stats")
def day_t(x): x = np.asarray(x, float); return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))
def nw_t(x, L=5):
    x = np.asarray(x, float); n = len(x); e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1): v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n))
def boot(v, n=10000, block=5, seed=1):
    v = np.asarray(v, float); N = len(v); rng = np.random.default_rng(seed); nb = math.ceil(N / block)
    s = rng.integers(0, N, size=(n, nb)); idx = (s[:, :, None] + np.arange(block)[None, None, :]) % N
    m = v[idx.reshape(n, -1)[:, :N]].mean(1); return [round(float(np.quantile(m, q)), 3) for q in (0.025, 0.975)]
def st(v):
    v = pd.Series(v).dropna().astype(float); s = v.sort_values(ascending=False)
    return dict(sessions=len(v), avg=round(v.mean(), 4), wo_best=round(s.iloc[1:].mean(), 4), wo_top2=round(s.iloc[2:].mean(), 4), wo_worst=round(s.iloc[:-1].mean(), 4),
                wo_worst2=round(s.iloc[:-2].mean(), 4), day_t=round(day_t(v), 2), carry_t=round(nw_t(v.values), 2), pos=round((v > 0).mean(), 3), boot95=boot(v.values))
dv = pd.read_csv(os.path.join(RUN, "analyst_c", "per_session_dev.csv"), comment="#").set_index("session")
ho = pd.read_csv(os.path.join(RUN, "holdout", "analyst_c", "per_session_holdout.csv"), comment="#").set_index("session")
ses = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"), dtype=str).set_index("session")
dt = pd.read_csv(os.path.join(RUN, "build", "daytype_holdout.csv"), dtype=str).set_index("session"); ses.loc[dt.index, "expost_type"] = dt.expost_type
al = pd.concat([dv, ho]); R = {}
for c in ("C1_R_strict", "C1_x_strict", "C2_x_strict", "C3_x_strict", "C4_x_strict", "C1_R_quote"):
    R[c] = {"dev": st(dv[c]), "holdout": st(ho[c]), "pooled316": st(al[c])}
al["ctl"] = al.C1_R_strict - al.C1_x_strict
ex = ses.expost_type.reindex(al.index); s9 = ses.S950.reindex(al.index); blk = np.where(al.index >= "2026-06-01", "holdout", "dev")
rows = []
for b in ("dev", "holdout"):
    for lab, g in (("expost", ex), ("S950", s9)):
        for t in ("up", "flat", "down"):
            m = (blk == b) & (g == t).values; x = al[m]
            rows.append(dict(block=b, split=lab, type=t, sessions=int(m.sum()), C1_R_strict=round(x.C1_R_strict.mean(), 3), random_short=round(x.ctl.mean(), 3), excess=round(x.C1_x_strict.mean(), 3),
                             excess_t=round(day_t(x.C1_x_strict.dropna()), 2), R_t=round(day_t(x.C1_R_strict.dropna()), 2)))
pd.DataFrame(rows).to_csv(os.path.join(OUT, "C1_by_daytype_expost_vs_state.csv"), index=False); print(pd.DataFrame(rows).to_string())
# how much of per-session C1 R is explained by the ex-post SPY return (selection on the outcome)?
er = pd.to_numeric(pd.concat([ses.expost_ret.dropna(), dt.expost_ret]).groupby(level=0).last()).reindex(al.index)
for c in ("C1_R_strict", "ctl", "C1_x_strict"):
    ok = er.notna() & al[c].notna(); b_ = np.polyfit(er[ok] * 100, al[c][ok], 1); R[f"slope_{c}_per_1pct_SPY_950_to_close"] = dict(slope=round(b_[0], 3), intercept_at_flat_SPY=round(b_[1], 3), corr=round(np.corrcoef(er[ok], al[c][ok])[0, 1], 3), n=int(ok.sum()))
# tier gap of the excess
tier = ses.tier.reindex(ho.index); x, y = ho.C1_x_strict[tier == "2y"].dropna(), ho.C1_x_strict[tier == "live"].dropna()
R["C1_excess_tier_gap"] = dict(gap=round(y.mean() - x.mean(), 3), welch_t=round((y.mean() - x.mean()) / math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)), 2))
# multiplicity tally over every scored holdout row with both t columns
tal = []
for f in sorted(glob.glob(os.path.join(RUN, "holdout", "analyst_*", "*.csv"))):
    try: d = pd.read_csv(f, comment="#")
    except Exception: continue
    if {"day_t", "carry_t"} <= set(d.columns):
        d = d.dropna(subset=["day_t", "carry_t"]); mt = np.minimum(d.day_t.abs(), d.carry_t.abs()) * (np.sign(d.day_t) == np.sign(d.carry_t))
        tal.append(dict(file=os.path.relpath(f, RUN), rows=len(d), ge_2p54=int((mt >= 2.54).sum()), ge_3p03=int((mt >= 3.03).sum()), ge_3p6=int((mt >= 3.6).sum()), ge_4=int((mt >= 4).sum())))
tal = pd.DataFrame(tal); tal.to_csv(os.path.join(OUT, "multiplicity_tally.csv"), index=False); print(tal.to_string())
R["multiplicity"] = dict(rows=int(tal.rows.sum()), ge_3p03=int(tal.ge_3p03.sum()), ge_4=int(tal.ge_4.sum()), bonferroni_z_184_two_sided=3.62, bonferroni_z_306_two_sided=3.76)
json.dump(R, open(os.path.join(OUT, "stats_02.json"), "w"), indent=1); print(json.dumps(R, indent=0))
