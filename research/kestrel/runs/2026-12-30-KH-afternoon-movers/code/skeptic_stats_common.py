"""Educational only — not financial advice.
KH-05 statistics skeptic: shared loader and statistics (own code; nothing imported from the analysts / freeze).
Bar study on 2-year history bars + Live session bars. Reads only /home/user/kh05-scratch (min ts >= 2025-03-01)."""
import math, os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.dirname(HERE)
OUT = os.path.join(RUN, "skeptic_stats"); DATA = "/home/user/kh05-scratch"
DISC = "# Educational only — not financial advice\n"
F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
COLS = (["session", "symbol", "gidx", "split", "dev_part", "tier", "n_E12", "atr14", "adv20", "prev_close", "side12",
         "rng_am_q5", "atr_t3", "m_e", "p_e", "pxcl", "validcl", "lrcl", "spy_lrcl", "beta", "adjcl", "rawcl",
         "aft_mv_u_atr", "aft_mv_d_atr", "aft_mv_u_pct", "aft_mv_d_pct", "am_mv_u_atr", "am_mv_d_atr",
         "aft_mdec_u", "aft_mdec_d", "y", "y_up", "y_dn", "y_pct", "fresh", "carried", "am_y", "lev", "fomc",
         "earn_win", "hist_gap", "c1159", "c950", "o930", "hi_am", "lo_am", "mv_950_signed"]
        + F9 + F12 + [f + "_pr" for f in F9 + F12])
BOOLS = ["y", "y_up", "y_dn", "y_pct", "fresh", "carried", "am_y", "lev", "fomc", "validcl", "earn_win", "hist_gap"]


def load(which):
    u = pd.read_parquet(os.path.join(DATA, f"universe12_{which}.parquet"), columns=COLS)
    u["session"] = u.session.astype(str)
    assert u.session.min() >= "2025-03-01", "locked block guard"
    for c in BOOLS:
        u[c] = u[c].fillna(False).astype(bool)
    return u.sort_values(["session", "symbol"]).reset_index(drop=True)


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    sd = x.std(ddof=1) if n > 2 else 0.0
    return float(x.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0


def nw(x, L=5):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def block_boot(x, B=4000, blk=10, seed=7):
    """Moving-block bootstrap of the mean over sessions in date order: returns (se, 2.5%, 97.5%, share <= 0)."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x); rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / blk)); st = rng.integers(0, n - blk + 1, size=(B, nb))
    idx = (st[:, :, None] + np.arange(blk)[None, None, :]).reshape(B, -1)[:, :n]
    m = x[idx].mean(axis=1)
    return float(m.std(ddof=1)), float(np.quantile(m, .025)), float(np.quantile(m, .975)), float((m <= 0).mean())


def signflip_p(x, B=20000, seed=11):
    """Sign-flip (session-level) permutation p of the mean, one-sided for the observed sign."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; rng = np.random.default_rng(seed)
    s = rng.choice([-1.0, 1.0], size=(B, len(x))); m = (s * x).mean(axis=1)
    return float((np.abs(m) >= abs(x.mean())).mean())


def full(x, label, **kw):
    """Every statistic the rules ask for, on one value per session (date-ordered Series)."""
    v = pd.Series(x).dropna().astype(float).sort_index(); a = v.values; n = len(a)
    s = np.sort(a)[::-1]; tot = s.sum()
    se, lo, hi, p0 = block_boot(a)
    ac1 = float(np.corrcoef(a[1:], a[:-1])[0, 1]) if n > 3 else np.nan
    from scipy.stats import binomtest, wilcoxon
    npos, nneg = int((a > 0).sum()), int((a < 0).sum())
    out = dict(row=label, sessions=n, avg=float(a.mean()), median=float(np.median(a)),
               wo_best=float(s[1:].mean()), wo_top2=float(s[2:].mean()), wo_top5=float(s[5:].mean()),
               wo_top10=float(s[10:].mean()), trim10=float(np.sort(a)[int(.1 * n):n - int(.1 * n)].mean()),
               best_share=float(s[0] / tot) if tot > 0 else np.nan, top5_share=float(s[:5].sum() / tot) if tot > 0 else np.nan,
               day_t=tstat(a), carry_t5=nw(a, 5), carry_t10=nw(a, 10), carry_t20=nw(a, 20),
               boot_t=float(a.mean() / se) if se > 0 else np.nan, boot_lo=lo, boot_hi=hi, boot_p_le0=p0,
               ac1=ac1, pos=npos, neg=nneg, zero=n - npos - nneg,
               sign_p=float(binomtest(npos, npos + nneg, 0.5).pvalue) if npos + nneg else np.nan,
               wilcoxon_p=float(wilcoxon(a[a != 0]).pvalue) if (a != 0).sum() > 5 else np.nan,
               flip_p=signflip_p(a))
    out.update(kw); return out


def fit(df, feats, ycol="y", C=1.0):
    from sklearn.linear_model import LogisticRegression
    cols = [f + "_pr" for f in feats]
    m = LogisticRegression(C=C, max_iter=3000, tol=1e-9)
    m.fit(df[cols].values.astype(float), df[ycol].values.astype(int))
    return cols, m.coef_[0].copy(), float(m.intercept_[0])


def score(df, model):
    cols, w, b = model
    return df[cols].values.astype(float) @ w + b


def rank(df, s):
    """0-based rank in session, highest first, ties A-Z (own implementation: lexsort)."""
    sess = df.session.values; sym = df.symbol.values.astype(str); s = np.asarray(s, float)
    o = np.lexsort((sym, -s, sess))
    r = np.empty(len(df), int); ss = sess[o]
    start = np.r_[0, np.flatnonzero(ss[1:] != ss[:-1]) + 1]
    first = np.repeat(start, np.diff(np.r_[start, len(df)]))
    r[o] = np.arange(len(df)) - first
    return r


def rec(df, rk, k=50, ycol="y", within=None):
    yy = df[ycol].values.astype(float)
    if within is not None:
        yy = yy * df[within].values.astype(float)
    tot = pd.Series(yy).groupby(df.session.values).sum()
    hit = pd.Series(yy * (np.asarray(rk) < k)).groupby(df.session.values).sum()
    return 100.0 * hit / tot.where(tot > 0), hit, tot


def write(rows, name):
    p = os.path.join(OUT, name); d = pd.DataFrame(rows)
    with open(p, "w") as f:
        f.write(DISC); d.to_csv(f, index=False, float_format="%.5f")
    return d


def write_indexed(df, name):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(DISC); df.to_csv(f)
