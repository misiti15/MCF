# Educational only — not financial advice
"""KH-10 statistics skeptic, part 1: independent recompute of the gated holdout cells + robustness.

Bar study on Live session bars with live-ingested Alpaca news stamps.  No trade, no R, no cost line.
Run AFTER the holdout was scored (commit 708b1eb6); nothing here can change a verdict of the run.
Own code throughout: no import from analyst_*.py / holdout.py.  Frozen weights are read from frozen/coefs.json
and independently refitted on DEV as a cross-check.

Sections
  1  gated cells A1, A2, B1, PB1, B1-PB1, C1, C1-PB1 rebuilt; compared with holdout/cells.csv
  2  robustness of each series: pooled vs mean of day means, sign / Wilcoxon, session bootstrap, jackknife,
     drop-a-week, lag-1 autocorrelation, test against the +1.0 floor
  3  within-session permutation of the headline mark (A1, A2: 2,000 shuffles; B1, C1: 500 shuffles inside the
     session x matching cell, re-matched each time)
  4  multiple testing over every scored row of holdout/cells.csv
  5  MDE with 24 sessions
  6  matching fairness of the two large descriptive rows (DB4_in, DC3) + stricter re-matches (extra configurations)
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
import pandas as pd
from scipy import stats as ss
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
OUT = os.path.join(RUN, "skeptic_stats")
SCR = "/home/user/kh10-scratch"
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261231)
EXTRA = []  # extra configurations tried by this skeptic (name, note)


def load(p):
    return pd.read_parquet(p).sort_values(["session", "symbol"]).reset_index(drop=True)


U = load(f"{SCR}/locked/universe10_holdout.parquet")
D = load(f"{SCR}/universe10_dev.parquet")
assert U.session.min() >= "2026-11-16" and U.session.max() <= "2026-12-23" and U.session.nunique() == 24
assert D.session.min() >= "2026-10-20" and D.session.max() <= "2026-11-10" and D.session.nunique() == 16
C = json.load(open(f"{RUN}/frozen/coefs.json"))["fits"]
CELLS = pd.read_csv(f"{RUN}/holdout/cells.csv")


# ----------------------------------------------------------------------------------------------- helpers
def sess_codes(df):
    s = df.session.to_numpy()
    uniq, code = np.unique(s, return_inverse=True)
    return uniq, code


def top_mask(df, score, k):
    """k best per session; ties by symbol A-Z (df already sorted session, symbol)."""
    uniq, code = sess_codes(df)
    score = np.asarray(score, float)
    m = np.zeros(len(df), bool)
    for c in range(len(uniq)):
        ix = np.nonzero(code == c)[0]
        o = ix[np.argsort(-score[ix], kind="stable")]  # stable on A-Z order
        m[o[:k]] = True
    return m


def recall(df, mask, ycol="y"):
    uniq, code = sess_codes(df)
    y = df[ycol].to_numpy(float)
    hit = np.bincount(code, weights=y * mask, minlength=len(uniq))
    tot = np.bincount(code, weights=y, minlength=len(uniq))
    return pd.Series(100 * hit / tot, index=uniq), hit, tot


def reorder(df, s9, flag, pool, keep):
    uniq, code = sess_codes(df)
    m = np.zeros(len(df), bool)
    for c in range(len(uniq)):
        ix = np.nonzero(code == c)[0]
        o = ix[np.argsort(-s9[ix], kind="stable")][:pool]
        o = np.concatenate([o[flag[o]], o[~flag[o]]])
        m[o[:keep]] = True
    return m


def nw_t(x, L=3):
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    v = e @ e / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def series_stats(v: pd.Series) -> dict:
    v = v.dropna().sort_index()
    x = v.to_numpy(float)
    n = len(x)
    srt = np.sort(x)[::-1]
    tot = x.sum()
    sd = x.std(ddof=1)
    se = sd / math.sqrt(n)
    t = x.mean() / se if sd > 0 else 0.0
    o = dict(sessions=n, mean=x.mean(), wo_best=srt[1:].mean(), wo_top2=srt[2:].mean(), wo_worst=srt[:-1].mean(),
             best_day=v.idxmax(), best_val=srt[0], best_share=(srt[0] / tot if tot > 0 else np.nan),
             sd=sd, se=se, day_t=t, carry_t=nw_t(x), p_one_sided_gt0=float(ss.t.sf(t, n - 1)),
             pos=int((x > 0).sum()), neg=int((x < 0).sum()), zero=int((x == 0).sum()), median=float(np.median(x)))
    nz = x[x != 0]
    o["sign_p_one_sided"] = float(ss.binomtest(int((nz > 0).sum()), len(nz), 0.5, alternative="greater").pvalue) if len(nz) else np.nan
    o["wilcoxon_p_one_sided"] = float(ss.wilcoxon(nz, alternative="greater").pvalue) if len(nz) > 5 else np.nan
    bs = RNG.choice(x, size=(20000, n), replace=True).mean(axis=1)
    o["boot_lo95"], o["boot_hi95"] = float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))
    o["boot_p_le0"] = float((bs <= 0).mean())
    o["t_upper95_one_sided"] = x.mean() + ss.t.ppf(0.95, n - 1) * se
    o["t_lo95_two_sided"] = x.mean() - ss.t.ppf(0.975, n - 1) * se
    o["t_hi95_two_sided"] = x.mean() + ss.t.ppf(0.975, n - 1) * se
    jk = np.array([np.delete(x, i).mean() for i in range(n)])
    o["jack_min"], o["jack_max"] = float(jk.min()), float(jk.max())
    o["lag1_autocorr"] = float(np.corrcoef(x[1:], x[:-1])[0, 1]) if sd > 0 else np.nan
    # drop one ISO week at a time
    wk = pd.to_datetime(v.index).isocalendar().week.to_numpy()
    dw = {int(w): float(x[wk != w].mean()) for w in np.unique(wk)}
    o["drop_week_min"], o["drop_week_max"] = min(dw.values()), max(dw.values())
    # first half vs second half
    o["first_half"], o["second_half"] = float(x[: n // 2].mean()), float(x[n // 2:].mean())
    return o


def match_pairs(df, unit, pool, bins=("or20_q5", "gap_t3", "rvol_t3"), k=5, dist="s9", caliper=None):
    """Own matcher: same session x bins; k nearest pool names by |dist|; ties A-Z. Returns arrays (i, rank, j)."""
    key = df.gidx.to_numpy().astype(np.int64)
    for b in bins:
        key = key * 10 + df[b].to_numpy().astype(np.int64)
    x = df[dist].to_numpy(float)
    order = np.argsort(key, kind="stable")  # keeps A-Z inside a key (df sorted session, symbol)
    ks = key[order]
    cuts = np.nonzero(np.diff(ks))[0] + 1
    I, R, J = [], [], []
    for grp in np.split(order, cuts):
        ev = grp[unit[grp]]
        pl = grp[pool[grp]]
        if not len(ev) or not len(pl):
            continue
        Dm = np.abs(x[ev][:, None] - x[pl][None, :])
        Dm[ev[:, None] == pl[None, :]] = np.inf
        o = np.argsort(Dm, axis=1, kind="stable")[:, :k]
        dd = np.take_along_axis(Dm, o, axis=1)
        ok = np.isfinite(dd) if caliper is None else (dd <= caliper)
        a, b = np.nonzero(ok)
        I.append(ev[a]); R.append(b + 1); J.append(pl[o[a, b]])
    if not I:
        return np.array([], int), np.array([], int), np.array([], int)
    return np.concatenate(I), np.concatenate(R), np.concatenate(J)


def matched_series(df, I, R, J, yv, report=None):
    """per-session unit rate - mean(control mean), points; + pooled rates."""
    uniq, code = sess_codes(df)
    t = pd.DataFrame({"i": I, "yj": yv[J]})
    cm = t.groupby("i").yj.mean()
    idx = cm.index.to_numpy()
    cmv = cm.to_numpy()
    if report is not None:
        keep = report[idx]
        idx, cmv = idx[keep], cmv[keep]
    g = pd.DataFrame({"s": uniq[code[idx]], "u": yv[idx], "c": cmv}).groupby("s")
    ur, cr = 100 * g.u.mean(), 100 * g.c.mean()
    return (ur - cr), ur, cr, len(idx), 100 * yv[idx].mean(), 100 * cmv.mean()


def placebo_first_vs_rest(df, I, R, J, yv):
    uniq, code = sess_codes(df)
    t = pd.DataFrame({"i": I, "r": R, "yj": yv[J]})
    nc = t.groupby("i").size()
    t = t[t.i.isin(nc.index[nc >= 2])]
    first = t[t.r == 1].set_index("i").yj
    rest = t[t.r > 1].groupby("i").yj.mean().reindex(first.index)
    s = uniq[code[first.index.to_numpy()]]
    g = pd.DataFrame({"s": s, "u": first.to_numpy(), "c": rest.to_numpy()}).groupby("s")
    return 100 * g.u.mean() - 100 * g.c.mean(), 100 * g.u.mean(), 100 * g.c.mean(), len(first)


res = {"note": "Educational only - not financial advice",
       "source": "bar study on Live session bars with live-ingested Alpaca news stamps (HOLDOUT 24 sessions 2026-11-16..2026-12-23)"}

# ----------------------------------------------------------------------------------------------- 1. rebuild
y = U.y.to_numpy(float)
hl = U.hl_any.to_numpy(bool)
s9 = U.s9.to_numpy(float)
b, c = C["S1"]["coef"]["s9"], C["S1"]["coef"]["hl_any"]
# independent refit of the one fitted number on DEV
m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(np.c_[D.s9.to_numpy(float), D.hl_any.to_numpy(float)], D.y.to_numpy(int))
res["S1_weight"] = dict(frozen_b=b, frozen_c=c, frozen_ratio=c / b, my_b=float(m.coef_[0][0]), my_c=float(m.coef_[0][1]),
                        my_ratio=float(m.coef_[0][1] / m.coef_[0][0]))
# the same weight with DEV 2026-10-30 left out (the session the amended floor concerned)
Dx = D[D.session != "2026-10-30"]
mx = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(np.c_[Dx.s9.to_numpy(float), Dx.hl_any.to_numpy(float)], Dx.y.to_numpy(int))
ratio_wo1030 = float(mx.coef_[0][1] / mx.coef_[0][0])

top9 = top_mask(U, s9, 50)
top1 = top_mask(U, b * s9 + c * hl, 50)
r9, h9, tot = recall(U, top9)
r1, h1, _ = recall(U, top1)
A1 = r1 - r9
mA2 = reorder(U, s9, hl, 100, 50)
rA2, hA2, _ = recall(U, mA2)
A2 = rA2 - r9
top1x = top_mask(U, s9 + ratio_wo1030 * hl, 50)
A1_wo1030 = recall(U, top1x)[0] - r9
EXTRA.append(("A1 with the headline weight fitted without DEV 2026-10-30", "Amendment 1 sensitivity"))

I, R, J = match_pairs(U, hl, ~hl)
B1, B1u, B1c, B1n, B1pu, B1pc = matched_series(U, I, R, J, y)
PB1, PB1u, PB1c, PB1n = placebo_first_vs_rest(U, I, R, J, y)
ho = U.hl_other.to_numpy(bool)
Ic, Rc, Jc = match_pairs(U, ho, ~hl)
C1, C1u, C1c, C1n, C1pu, C1pc = matched_series(U, Ic, Rc, Jc, y)

series = {"A1": A1, "A2": A2, "B1": B1, "PB1": PB1, "B1-PB1": B1 - PB1, "C1": C1, "C1-PB1": C1 - PB1}
levels = {"A1": (r1.mean(), r9.mean()), "A2": (rA2.mean(), r9.mean()), "B1": (B1u.mean(), B1c.mean()),
          "PB1": (PB1u.mean(), PB1c.mean()), "C1": (C1u.mean(), C1c.mean())}
pooled = {"A1": 100 * (h1.sum() - h9.sum()) / tot.sum(), "A2": 100 * (hA2.sum() - h9.sum()) / tot.sum(),
          "B1": B1pu - B1pc, "C1": C1pu - C1pc}
rows = []
for k, v in series.items():
    st = series_stats(v)
    st["cell"] = k
    pub = CELLS[CELLS.cfg == k]
    st["published_mean"] = float(pub["mean"].iloc[0]) if len(pub) else np.nan
    st["published_day_t"] = float(pub["day_t"].iloc[0]) if len(pub) else np.nan
    st["published_carry_t"] = float(pub["carry_t"].iloc[0]) if len(pub) else np.nan
    st["diff_vs_published"] = st["mean"] - st["published_mean"]
    st["level"], st["base"] = levels.get(k, (np.nan, np.nan))
    st["pooled_diff"] = pooled.get(k, np.nan)
    rows.append(st)
T1 = pd.DataFrame(rows).set_index("cell")
T1.to_csv(f"{OUT}/01_gated_recompute.csv")
pd.DataFrame(series).to_csv(f"{OUT}/01_per_session.csv")
res["counts"] = dict(rows=len(U), movers=int(y.sum()), hl_any=int(hl.sum()), hl_other=int(ho.sum()), hits_s9=int(h9.sum()),
                     hits_S1=int(h1.sum()), hits_A2=int(hA2.sum()), B1_units=B1n, C1_units=C1n, PB1_units=PB1n,
                     swapped_in=int((top1 & ~top9).sum()), in_hits=int(y[top1 & ~top9].sum()), out_hits=int(y[top9 & ~top1].sum()))
res["A1_weight_without_2026-10-30"] = dict(ratio=ratio_wo1030, A1=float(A1_wo1030.mean()))
# tests against the pre-registered floors (H0: true mean = floor)
n = 24
res["floor_tests"] = {
    "A1_vs_+1.0": dict(t=float((A1.mean() - 1.0) / T1.loc["A1", "se"]), p_one_sided=float(ss.t.cdf((A1.mean() - 1.0) / T1.loc["A1", "se"], n - 1))),
    "A2_vs_+1.0": dict(t=float((A2.mean() - 1.0) / T1.loc["A2", "se"]), p_one_sided=float(ss.t.cdf((A2.mean() - 1.0) / T1.loc["A2", "se"], n - 1))),
    "B1net_vs_+1.0": dict(t=float(((B1 - PB1).mean() - 1.0) / T1.loc["B1-PB1", "se"]),
                          p_one_sided=float(ss.t.cdf(((B1 - PB1).mean() - 1.0) / T1.loc["B1-PB1", "se"], n - 1))),
    "C1net_vs_+0.5": dict(t=float(((C1 - PB1).mean() - 0.5) / T1.loc["C1-PB1", "se"]),
                          p_one_sided=float(ss.t.cdf(((C1 - PB1).mean() - 0.5) / T1.loc["C1-PB1", "se"], n - 1)))}

# ----------------------------------------------------------------------------------------------- 3. permutations
uniq, code = sess_codes(U)
sess_ix = [np.nonzero(code == k)[0] for k in range(len(uniq))]


def shuffle_within(groups, flag):
    f = flag.copy()
    for ix in groups:
        f[ix] = flag[ix][RNG.permutation(len(ix))]
    return f


NP_A = 2000
pa1, pa2 = np.empty(NP_A), np.empty(NP_A)
for k in range(NP_A):
    f = shuffle_within(sess_ix, hl)
    pa1[k] = (recall(U, top_mask(U, b * s9 + c * f, 50))[0] - r9).mean()
    pa2[k] = (recall(U, reorder(U, s9, f, 100, 50))[0] - r9).mean()
EXTRA.append(("within-session shuffle of hl_any, A1 / A2 (control, 2,000 shuffles)", "control, not a configuration"))
# shuffle that keeps the tag's link to the price score: inside session x s9-rank band (top 100 in 10-name bands, the rest in deciles)
rk = U.s9_rank.to_numpy()
band = np.where(rk <= 100, (rk - 1) // 10, 10 + np.minimum(9, ((rk - 101) * 10) // np.maximum(1, U.n_E.to_numpy() - 100)))
bkey = code * 100 + band
band_ix = [g for g in np.split(np.argsort(bkey, kind="stable"), np.nonzero(np.diff(np.sort(bkey, kind="stable")))[0] + 1)]
pa1b, pa2b = np.empty(NP_A), np.empty(NP_A)
for k in range(NP_A):
    f = shuffle_within(band_ix, hl)
    pa1b[k] = (recall(U, top_mask(U, b * s9 + c * f, 50))[0] - r9).mean()
    pa2b[k] = (recall(U, reorder(U, s9, f, 100, 50))[0] - r9).mean()


def perm_summary(obs, null):
    return dict(observed=float(obs), null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)),
                null_q05=float(np.quantile(null, 0.05)), null_q95=float(np.quantile(null, 0.95)),
                p_ge=float(((null >= obs).sum() + 1) / (len(null) + 1)), p_le=float(((null <= obs).sum() + 1) / (len(null) + 1)),
                shuffles=int(len(null)))


res["perm"] = {"A1_within_session": perm_summary(A1.mean(), pa1), "A2_within_session": perm_summary(A2.mean(), pa2),
               "A1_within_session_x_s9_band": perm_summary(A1.mean(), pa1b), "A2_within_session_x_s9_band": perm_summary(A2.mean(), pa2b)}

# B1 / C1: shuffle the mark inside session x matching cell (45 groups), re-match each time
ckey = U.gidx.to_numpy().astype(np.int64)
for bb in ("or20_q5", "gap_t3", "rvol_t3"):
    ckey = ckey * 10 + U[bb].to_numpy().astype(np.int64)
o_ = np.argsort(ckey, kind="stable")
cell_ix = np.split(o_, np.nonzero(np.diff(ckey[o_]))[0] + 1)
NP_B = 500
pb1 = np.empty(NP_B); pb1s = np.empty(NP_B)
res_flag = U.hl_res.to_numpy(bool)
for k in range(NP_B):
    f = shuffle_within(cell_ix, hl)
    i_, r_, j_ = match_pairs(U, f, ~f)
    pb1[k] = matched_series(U, i_, r_, j_, y)[0].mean()
    f2 = shuffle_within(sess_ix, hl)
    i_, r_, j_ = match_pairs(U, f2, ~f2)
    pb1s[k] = matched_series(U, i_, r_, j_, y)[0].mean()
res["perm"]["B1_within_session_x_cell"] = perm_summary(B1.mean(), pb1)
res["perm"]["B1_within_session"] = perm_summary(B1.mean(), pb1s)
res["perm"]["C1_vs_B1_cell_null"] = perm_summary(C1.mean(), pb1)
EXTRA.append(("within-cell and within-session shuffle of hl_any, B1 (control, 500 shuffles each)", "control, not a configuration"))
np.savez(f"{OUT}/03_perm_nulls.npz", a1=pa1, a2=pa2, a1_band=pa1b, a2_band=pa2b, b1_cell=pb1, b1_session=pb1s)

# ----------------------------------------------------------------------------------------------- 4. multiple testing
ct = CELLS[CELLS.counted & CELLS.day_t.notna()].copy()
levels_rows = {"DA10", "U1", "U2", "U3"}  # levels, not tests
ct = ct[~ct.cfg.isin(levels_rows)]
ct["df"] = ct.sessions - 1
ct["tmin"] = np.where(ct.day_t.abs() < ct.carry_t.abs(), ct.day_t, ct.carry_t)
ct["p_two_day"] = 2 * ss.t.sf(ct.day_t.abs(), ct.df)
ct["p_two_tmin"] = 2 * ss.t.sf(ct.tmin.abs(), ct.df)
mt = len(ct)
ct = ct.sort_values("p_two_tmin")
ct["holm_thresh"] = 0.05 / (mt - np.arange(mt))
ct["holm_pass"] = (ct.p_two_tmin <= ct.holm_thresh).cummin()
ct["bonf_pass"] = ct.p_two_tmin <= 0.05 / mt
# Benjamini-Hochberg 5%
ct["bh_thresh"] = 0.05 * (np.arange(mt) + 1) / mt
passed = np.nonzero((ct.p_two_tmin <= ct.bh_thresh).to_numpy())[0]
ct["bh_pass"] = np.arange(mt) <= (passed.max() if len(passed) else -1)
ct[["lane", "cfg", "role", "n", "sessions", "mean", "day_t", "carry_t", "tmin", "p_two_day", "p_two_tmin", "bonf_pass", "holm_pass", "bh_pass"]].to_csv(
    f"{OUT}/04_multiple_testing.csv", index=False)
res["multiple_testing"] = dict(
    tested_rows=int(mt), t_crit_gated_4_one_sided=float(ss.t.ppf(1 - 0.05 / 4, 23)),
    t_crit_4_plus_KH06_look_one_sided=float(ss.t.ppf(1 - 0.05 / 5, 23)),
    t_crit_all_rows_two_sided=float(ss.t.ppf(1 - 0.025 / mt, 23)), t_crit_81_two_sided=float(ss.t.ppf(1 - 0.025 / 81, 23)),
    bonferroni_survivors=ct[ct.bonf_pass].cfg.tolist(), holm_survivors=ct[ct.holm_pass].cfg.tolist(), bh_survivors=ct[ct.bh_pass].cfg.tolist(),
    expected_rows_abs_t_ge_2_by_chance=float(mt * 2 * ss.t.sf(2.0, 23)), rows_abs_tmin_ge_2=int((ct.tmin.abs() >= 2).sum()),
    rows_abs_tmin_ge_2_positive=int((ct.tmin >= 2).sum()), rows_abs_tmin_ge_2_negative=int((ct.tmin <= -2).sum()))

# ----------------------------------------------------------------------------------------------- 5. MDE
za = {"t2.40": 2.40, "t1.71": 1.71}
pw = ss.t.ppf(0.80, 23)
mde = {}
for k in ("A1", "A2", "B1", "B1-PB1", "C1", "C1-PB1"):
    sd = T1.loc[k, "sd"]
    mde[k] = dict(sd=float(sd), se=float(sd / math.sqrt(24)), **{f"MDE80_{a}": float((tv + pw) * sd / math.sqrt(24)) for a, tv in za.items()},
                  MDE50_t240=float(2.40 * sd / math.sqrt(24)),
                  power_at_floor=float(1 - ss.nct.cdf(2.40, 23, (1.0 if k != "C1-PB1" and k != "C1" else 0.5) / (sd / math.sqrt(24)))))
mde["shuffle_sd_of_mean_A1"] = float(pa1.std(ddof=1))
res["mde"] = mde

# ----------------------------------------------------------------------------------------------- 6. fairness of DB4_in / DC3
top = U.s9_rank.to_numpy() <= 50
fair = []


def balance(tag, I_, J_, rep=None):
    t = pd.DataFrame({"i": I_, "j": J_})
    if rep is not None:
        t = t[rep[t.i.to_numpy()]]
    o = dict(row=tag, units=int(t.i.nunique()))
    for cn in ("s9", "or20_pr", "gap_pr", "rvol20_pr", "ladv_pr", "atr_pct_pr", "common"):
        x = U[cn].to_numpy(float)
        o[f"{cn}_u"] = float(x[t.i.unique()].mean())
        o[f"{cn}_c"] = float(pd.Series(x[t.j.to_numpy()]).groupby(t.i.to_numpy()).mean().mean())
    o["ctrl_in_top50_share"] = float(top[t.j.to_numpy()].mean())
    fair.append(o)


balance("B1 all units", I, J)
balance("DB4_in (units inside s9 top 50)", I, J, rep=top)
balance("DB4_out", I, J, rep=~top)
db4 = matched_series(U, I, R, J, y, report=top)
# stricter re-matches of DB4_in (extra configurations, descriptive, post-hoc)
extra_rows = []


def add_extra(name, v, n_, lvl, base, note):
    st = series_stats(v)
    extra_rows.append(dict(cfg=name, n=n_, level=lvl, base=base, note=note,
                           **{k2: st[k2] for k2 in ("sessions", "mean", "wo_best", "wo_top2", "best_share", "best_day", "day_t", "carry_t", "pos", "neg")}))
    EXTRA.append((name, note))


add_extra("DB4_in (rebuilt, registered form)", db4[0], db4[3], db4[1].mean(), db4[2].mean(), "rebuild of a registered row, not an extra")
EXTRA.pop()
i2, r2, j2 = match_pairs(U, hl & top, ~hl & top, bins=())
v = matched_series(U, i2, r2, j2, y)
add_extra("X1 DB4_in, controls also inside s9 top 50 (session only, 5 nearest s9)", v[0], v[3], v[1].mean(), v[2].mean(), "post-hoc")
balance("X1", i2, j2)
i3, r3, j3 = match_pairs(U, hl & top, ~hl, caliper=0.10)
v = matched_series(U, i3, r3, j3, y)
add_extra("X2 DB4_in, registered cells + s9 caliper 0.10", v[0], v[3], v[1].mean(), v[2].mean(), "post-hoc")
balance("X2", i3, j3)
# unmatched inside the top 50: hit rate headline vs no headline, per session
g = pd.DataFrame({"s": U.session.to_numpy()[top], "hl": hl[top], "y": y[top]})
v = 100 * g[g.hl].groupby("s").y.mean() - 100 * g[~g.hl].groupby("s").y.mean()
add_extra("X3 inside s9 top 50, unmatched: P(y|hl) - P(y|no hl)", v, int(g.hl.sum()), 100 * g[g.hl].y.mean(), 100 * g[~g.hl].y.mean(), "post-hoc")
# DC3 (results) rebuilt + balance + within top 50 only
ir, rr, jr = match_pairs(U, res_flag, ~hl)
v = matched_series(U, ir, rr, jr, y)
add_extra("DC3 (rebuilt, registered form)", v[0], v[3], v[1].mean(), v[2].mean(), "rebuild of a registered row, not an extra")
EXTRA.pop()
balance("DC3 units hl_res", ir, jr)
i4, r4, j4 = match_pairs(U, res_flag, ~hl, caliper=0.10)
v = matched_series(U, i4, r4, j4, y)
add_extra("X4 DC3 with s9 caliper 0.10", v[0], v[3], v[1].mean(), v[2].mean(), "post-hoc")
balance("X4", i4, j4)
# B1 with ladv tercile AND common added (the imbalance the run itself reports)
U["common_i"] = U.common.astype(int)
i5, r5, j5 = match_pairs(U, hl, ~hl, bins=("or20_q5", "gap_t3", "rvol_t3", "ladv_t3", "common_i"))
v = matched_series(U, i5, r5, j5, y)
add_extra("X5 B1 with ladv tercile + common added to the match", v[0], v[3], v[1].mean(), v[2].mean(), "post-hoc")
balance("X5", i5, j5)
p5 = placebo_first_vs_rest(U, i5, r5, j5, y)
add_extra("X6 PB1 form on the X5 match", p5[0], p5[3], p5[1].mean(), p5[2].mean(), "post-hoc placebo")
pd.DataFrame(fair).to_csv(f"{OUT}/06_match_balance.csv", index=False)
pd.DataFrame(extra_rows).to_csv(f"{OUT}/06_extra_rows.csv", index=False)
res["results_rows_in_top50"] = dict(hl_res_units=int(res_flag.sum()), hl_res_movers=int(y[res_flag].sum()),
                                    hl_res_movers_in_s9_top50=int(y[res_flag & top].sum()), hl_res_in_top50=int((res_flag & top).sum()))
res["season"] = dict(dev_res_share_of_flag=float(100 * D.hl_res.sum() / D.hl_any.sum()), holdout_res_share_of_flag=float(100 * res_flag.sum() / hl.sum()),
                     dev_flag_share=float(100 * D.hl_any.mean()), holdout_flag_share=float(100 * hl.mean()),
                     dev_base_rate=float(100 * D.y.mean()), holdout_base_rate=float(100 * y.mean()))
res["extra_configurations_part1"] = [dict(name=a, note=b_) for a, b_ in EXTRA]
json.dump(res, open(f"{OUT}/01_summary.json", "w"), indent=1, default=float)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
print(T1.T.to_string())
print(json.dumps({k: res[k] for k in ("S1_weight", "counts", "A1_weight_without_2026-10-30", "floor_tests", "perm", "multiple_testing", "mde",
                                      "results_rows_in_top50", "season")}, indent=1, default=float))
print(pd.DataFrame(extra_rows).to_string())
print(pd.DataFrame(fair).round(3).to_string())
