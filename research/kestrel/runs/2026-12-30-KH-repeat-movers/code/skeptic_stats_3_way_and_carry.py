# Educational only — not financial advice
"""KH-04 skeptic STATS, part 3: (a) could WHICH WAY be a false FAIL? the 11 registered B cells the freeze did not take
to the holdout, scored there POST-HOC; (b) how much of the repeat lift do the 09:50 facts carry, like for like on DEV
(cross-fit) and on the HOLDOUT by bar tier; (c) minimum detectable effect of B1.

Source of every number: a bar study on 2-year history bars (DEV; first 88 HOLDOUT sessions) and Live session bars
(last 53 HOLDOUT sessions). Not Live trades, not a 2-year backtest. No trade is simulated here.
Every row is POST-HOC: labelled, counted, cannot be a finalist, changes no verdict cell.

Run: /home/user/kh04-scratch/venv/bin/python code/skeptic_stats_3_way_and_carry.py
"""
import math, os, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "/home/user/kh04-scratch"; OUT = os.path.join(RUN, "skeptic_stats")
DISC = "# Educational only — not financial advice\n"
BASE = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]; BPR = [f + "_pr" for f in BASE]
ROWS = []


def wcsv(df, name):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(DISC); df.to_csv(f, index=False)


def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return 0.0 if len(x) < 3 or not x.std(ddof=1) > 0 else float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


def nw_t(x, L=5):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x); e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def twoway_t(d, col):
    x = d[col].values; n = len(x); e = x - x.mean()
    vs = (pd.Series(e).groupby(d.session.values).sum() ** 2).sum(); vy = (pd.Series(e).groupby(d.symbol.values).sum() ** 2).sum()
    v = (vs + vy - (e ** 2).sum()) / n ** 2
    return float(x.mean() / math.sqrt(v)) if v > 0 else np.nan


def row(block, look, label, ps, n=None, **kw):
    v = pd.Series(ps).dropna().astype(float); s = np.sort(v.values)[::-1]; tot = s.sum()
    r = dict(block=block, look=look, label=label, n=n, sessions=len(v), avg=s.mean(), wo_best=s[1:].mean(), wo_top2=s[2:].mean(),
             wo_worst=s[:-1].mean(), wo_bottom2=s[:-2].mean(), best_share=(s[0] / tot if tot > 0 else np.nan), day_t=tstat(v.values), nw5_t=nw_t(v.values))
    r.update(kw); ROWS.append(r); return r


cols = ["session", "symbol", "split", "dev_part", "tier", "y", "REP5", "CNT5", "lag_last", "last_side", "pattern", "valid90", "validcl",
        "ctrl_n90", "ctrl_ncl", "e90", "ecl", "fo20_signed", "mem_1"] + BASE + BPR
U = pd.read_parquet(f"{DATA}/universe.parquet", columns=cols)
U["session"] = U.session.astype(str); U["split"] = U.split.astype(str); U["pattern"] = U.pattern.astype(str)
U = U[U.split.isin(["dev", "holdout"])].sort_values(["session", "symbol"]).reset_index(drop=True)
U["REP5"] = U.REP5.astype(bool); U["y"] = U.y.astype(float)

# ---------------------------------------------------------------- (a) B1..B12, DEV and HOLDOUT (holdout = post-hoc for B2..B12)
e90 = U.REP5 & U.valid90.astype(bool) & (U.ctrl_n90 > 0) & U.e90.notna()
ecl = U.REP5 & U.validcl.astype(bool) & (U.ctrl_ncl > 0) & U.ecl.notna()
agree = np.sign(U.fo20_signed) == U.last_side
CELLS = [("B1", "all repeats, 90 min", e90, "e90"), ("B2", "all repeats, CLOSE", ecl, "ecl"),
         ("B3", "lag 1, 90 min", e90 & (U.lag_last == 1), "e90"), ("B4", "lag 1, CLOSE", ecl & (U.lag_last == 1), "ecl"),
         ("B5", "lag 2-5, 90 min", e90 & (U.lag_last >= 2), "e90"), ("B6", "prior up, 90 min", e90 & (U.last_side == 1), "e90"),
         ("B7", "prior down, 90 min", e90 & (U.last_side == -1), "e90"), ("B8", "lag-1 up", e90 & (U.lag_last == 1) & (U.last_side == 1), "e90"),
         ("B9", "lag-1 down", e90 & (U.lag_last == 1) & (U.last_side == -1), "e90"),
         ("B10", "CNT5 >= 2, same side each time", e90 & (U.CNT5 >= 2) & (U.pattern == "SAME"), "e90"),
         ("B11", "CNT5 >= 2, both sides (MIXED)", e90 & (U.CNT5 >= 2) & (U.pattern == "MIXED"), "e90"),
         ("B12", "early move agrees with the prior side", e90 & agree, "e90")]
for block in ("dev", "holdout"):
    for cell, lab, m, col in CELLS:
        d = U[m & (U.split == block)]
        ps = d.groupby("session")[col].mean()
        row(block, cell, f"{'POST-HOC ' if block == 'holdout' and cell != 'B1' else ''}{cell} {lab}: excess, ATR (positive = continuation)", ps, len(d),
            pooled=float(d[col].mean()), twoway_t=twoway_t(d, col))
        if cell == "B1":
            sd = ps.std(ddof=1); mde = 2.49 * sd / math.sqrt(len(ps))
            print(f"{block} B1: sd of the per-session mean {sd:.4f} ATR, MDE(80% power, one-sided 5%) = {mde:.4f} ATR = {4 * mde:.3f} R")
            row(block, "B1-MDE", "B1 minimum detectable effect from its own daily sd (ATR; x4 = R)", pd.Series([mde] * 3), None, mde_atr=mde, mde_R=4 * mde)
B = pd.DataFrame(ROWS)
sg = B[B.look.str.match(r"^B\d+$")].pivot(index="look", columns="block", values=["avg", "day_t", "twoway_t", "n"])
sg["same_sign"] = np.sign(sg[("avg", "dev")]) == np.sign(sg[("avg", "holdout")])
print(sg.round(4).to_string())

# ---------------------------------------------------------------- (b) how much of the lift is carried, like for like
def calibrated(df, score):
    p = np.empty(len(df)); yv = df.y.values
    for s, ix in df.groupby("session").indices.items():
        sc = score[ix]; tgt = yv[ix].sum(); lo, hi = -15.0, 15.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if (1 / (1 + np.exp(-(sc + mid)))).sum() > tgt: hi = mid
            else: lo = mid
        p[ix] = 1 / (1 + np.exp(-(sc + (lo + hi) / 2)))
    return p


U["lrv"] = np.log(U.rvol20.clip(lower=1e-6))
GF = BPR + ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "lrv", "fo20"]


def fit(tr, kind):
    if kind == "L_B":
        m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-9).fit(tr[BPR].values, tr.y.values.astype(int)); return lambda d: m.decision_function(d[BPR].values)
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
                                       early_stopping=False, random_state=0).fit(tr[GF].values, tr.y.values.astype(int))
    return lambda d: m.decision_function(d[GF].values)


DEV = U[U.split == "dev"]; HO = U[U.split == "holdout"].copy()
ds = sorted(DEV.session.unique()); folds = np.array_split(np.arange(len(ds)), 5)
P = {}
for kind in ("L_B", "G_B"):
    parts = []
    for f in folds:
        test_s = set(ds[i] for i in f); purge = set(ds[i] for i in range(max(0, f[0] - 5), min(len(ds), f[-1] + 6))) - test_s
        te = DEV[DEV.session.isin(test_s)]
        parts.append(pd.Series(calibrated(te, fit(DEV[~DEV.session.isin(test_s | purge)], kind)(te)), index=te.index))
    P[("dev", kind)] = pd.concat(parts).reindex(DEV.index)
    P[("holdout", kind)] = pd.Series(calibrated(HO, fit(DEV, kind)(HO)), index=HO.index)
    print("fitted", kind, flush=True)
CARRY = []
for block, df in (("dev", DEV), ("holdout", HO)):
    subsets = [("all sessions", df)] + ([(("2-year history bars" if t == "2y" else "Live session bars"), df[df.tier.astype(str) == t]) for t in ("2y", "live")] if block == "holdout" else
                                        [("first 140 sessions", df[df.session < ds[140]]), ("last 140 sessions", df[df.session >= ds[140]])])
    for sub, d0 in subsets:
        base = 100 * d0.groupby("session").y.mean()
        for glab, m in (("REP5", d0.REP5), ("lag 1", d0.mem_1.astype(bool)), ("CNT5 >= 2", d0.CNT5 >= 2)):
            d = d0[m]; obs = 100 * d.groupby("session").y.mean(); raw = obs - base.reindex(obs.index)
            for kind in ("L_B", "G_B"):
                exp = 100 * pd.Series(P[(block, kind)].reindex(d.index).values).groupby(d.session.values).mean()
                res = obs - exp
                r = row(block, f"OE-{kind}-{glab}-{sub}", f"POST-HOC {glab} names, {sub}: observed minus expected mover rate under {kind} "
                        f"({'DEV cross-fit, 5 purged folds' if block == 'dev' else 'fit on all DEV'}), points", res, len(d),
                        observed=float(obs.mean()), expected=float(exp.mean()), base=float(base.mean()), raw_lift=float(raw.mean()),
                        ratio_raw=float(obs.mean() / base.mean()), ratio_residual=float(obs.mean() / exp.mean()),
                        share_carried=float(1 - res.mean() / raw.mean()))
                CARRY.append({k: r[k] for k in ("block", "look", "n", "sessions", "observed", "base", "expected", "raw_lift", "avg", "wo_best", "wo_top2", "best_share", "day_t", "nw5_t",
                                                "ratio_raw", "ratio_residual", "share_carried")})
# where in the baseline's ranking does the left-over lift sit? (explains a real residual with no recall@50 gain)
BAND = []
for block, df in (("dev", DEV), ("holdout", HO)):
    d = df.assign(p=P[(block, "L_B")].reindex(df.index).values)
    d["rk"] = d.groupby("session").p.rank(ascending=False, method="first")
    d["band"] = pd.cut(d.rk, [0, 50, 100, 200, 400, 1e9], labels=["1-50", "51-100", "101-200", "201-400", "401+"])
    for b, g in d.groupby("band"):
        r = g[g.REP5]; gs = r.groupby("session")
        res = 100 * (gs.y.mean() - gs.p.mean())
        rw = row(block, f"BAND-{b}", f"POST-HOC repeat names ranked {b} by baseline L_B: observed minus expected mover rate, points", res, len(r))
        BAND.append(dict(block=block, baseline_rank_band=b, repeat_rows=len(r), repeats_per_session=len(r) / d.session.nunique(),
                         share_of_band_that_is_repeat=len(r) / len(g), observed_pct=100 * r.y.mean(), expected_pct=100 * r.p.mean(),
                         non_repeat_observed_pct=100 * g[~g.REP5].y.mean(), non_repeat_expected_pct=100 * g[~g.REP5].p.mean(),
                         residual_points=rw["avg"], day_t=rw["day_t"], nw5_t=rw["nw5_t"],
                         extra_movers_per_session=float((r.y - r.p).sum() / d.session.nunique())))
wcsv(pd.DataFrame(BAND), "residual_by_baseline_rank.csv"); print(pd.DataFrame(BAND).round(3).to_string())
C = pd.DataFrame(CARRY).rename(columns={"avg": "residual_lift"}); wcsv(C, "carried_share.csv")
R = pd.DataFrame(ROWS); wcsv(R, "way_and_carry_rows.csv")
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 80); pd.set_option("display.max_rows", 500)
print(R[R.look.str.startswith("B")][["block", "look", "n", "sessions", "avg", "wo_best", "wo_top2", "wo_worst", "wo_bottom2", "day_t", "nw5_t", "twoway_t", "pooled"]].round(4).to_string())
print(C.round(3).to_string())
print("rows:", len(R), "holdout post-hoc rows:", int(((R.block == "holdout") & (R.look != "B1")).sum()))
