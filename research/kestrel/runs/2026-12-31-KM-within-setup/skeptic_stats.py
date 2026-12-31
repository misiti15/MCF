"""KM-03 Kestrel-M v3 "within-setup ranking" - SKEPTIC (statistics). Educational only - not financial advice.

Tries to break analyst A's result with code. No model is fitted here (post-hoc fits: 0): every score is read from
analyst A's per-lot OOS file; features come from ds_v3.parquet. Source: Live lots (paper fills), R after LR8 costs
(trades.meta basis), OOS walk-forward 36 sessions 2026-11-04..2026-12-24. Nothing after 2026-12-24 is loaded, the
locked block is never read, no Alpaca request is made. Report only: a within-setup score is never a live per-setup
filter (rule 26 STOP2).

Sections: 0 reproduction; 1 null calibration at the real cell sizes; 2 error clustering (session / fold / week /
setup / family / two-way); 3 carry (sessions, setups, families, folds); 4 multiple testing; 5 power / MDE;
6 ARENA halves; 7 geometry vs cost arithmetic; 8 analyst C's post-hoc pockets under BH.

usage: python skeptic_stats.py <ds_v3.parquet> <v3_oos_scores.parquet> <v3_results.json> <analyst_c.json> <out.json>
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import rankdata

LAST, ARENA = "2026-12-24", "2026-12-02"
MIN_CELL, MIN_SESS_CELLS, MIN_SESS_LOTS = 5, 3, 30
SCORES = ["s_w1", "s_w2", "s_geo", "s_state", "s_fill", "r_hat_v0", "s_raw", "s_early"]
MAIN = ["s_w1", "s_w2", "s_geo", "s_early"]
MET = ["rho", "rho_o", "gap", "gap_o"]
W1COLS = ["stop_pct_dec", "stop_atr_dec", "tgt_r_dec", "log_price_dec", "spread_bps", "stop_cost_r",
          "mins_from_open", "side", "gap_pct", "gap_atr", "atr_pct_prior", "log_adv", "ret5d_prior",
          "dist_vwap_atr_dec", "from_open_atr", "range_pos", "range_so_far_atr", "or_pos", "rvol_so_far",
          "spy_vs_open", "spy_vs_0950", "day_lots_before", "setup_lots_today_before", "sym_lots_today_before"]


# ------------------------------------------------------------------ cells (vectorised)
class Cells:
    """Eligible (setup, session) cells: >= 5 lots, non-constant r. Lots are stored contiguous by cell."""

    def __init__(self, P):
        Q = P.sort_values(["date", "strategy", "entry_time", "lot_id"]).reset_index(drop=True)
        g = Q.groupby(["date", "strategy"], sort=False).r
        ok = (g.transform("size") >= MIN_CELL) & ((g.transform("max") - g.transform("min")) > 0)
        Q = Q[ok].reset_index(drop=True)
        key = Q.date + "|" + Q.strategy
        self.cid = (key != key.shift()).cumsum().to_numpy() - 1
        self.Q, self.N, self.M = Q, len(Q), int(self.cid.max()) + 1
        self.starts = np.flatnonzero(np.r_[True, self.cid[1:] != self.cid[:-1]])
        self.ends = np.r_[self.starts[1:], self.N]
        self.n = (self.ends - self.starts).astype(float)
        self.k = np.maximum(1, np.floor(self.n / 4 + 0.5))
        self.posin = np.arange(self.N) - self.starts[self.cid]
        self.tie = Q.tie.to_numpy()
        f = Q.iloc[self.starts]
        self.C = pd.DataFrame({"date": f.date.to_numpy(), "strategy": f.strategy.to_numpy(),
                               "family": f.family.to_numpy(), "fold": f.fold.to_numpy(), "n": self.n, "k": self.k})
        a = self.C.groupby("date").n.agg(["size", "sum"])
        assert ((a["size"] >= MIN_SESS_CELLS) & (a["sum"] >= MIN_SESS_LOTS)).all()
        self.ro = self.crank(Q.entry_time.astype("int64").to_numpy().astype(float))
        self.roc = self.cen(self.ro)
        self.soo = self.cs(self.roc ** 2)

    def cs(self, a):
        return np.add.reduceat(a, self.starts)

    def cen(self, a):
        return a - (self.cs(a) / self.n)[self.cid]

    def crank(self, x):
        out = np.empty(self.N)
        for s, e in zip(self.starts, self.ends):
            out[s:e] = rankdata(x[s:e])
        return out

    def ykit(self, y):
        ry = self.crank(y)
        ryc = self.cen(ry)
        b = np.divide(self.cs(ryc * self.roc), self.soo, out=np.zeros(self.M), where=self.soo > 1e-12)
        ryres = ryc - self.roc * b[self.cid]
        return dict(y=y, ryc=ryc, syy=self.cs(ryc ** 2), ryres=ryres, syres=self.cs(ryres ** 2), tot=self.cs(y))

    def metrics(self, rx, Y):
        """per-cell rho, order-neutral rho, gap, order-neutral gap from within-cell mid-ranks rx."""
        rxc = self.cen(rx)
        sxx = self.cs(rxc ** 2)
        den = np.sqrt(sxx * Y["syy"])
        rho = np.divide(self.cs(rxc * Y["ryc"]), den, out=np.zeros(self.M), where=den > 1e-12)
        b = np.divide(self.cs(rxc * self.roc), self.soo, out=np.zeros(self.M), where=self.soo > 1e-12)
        rxres = rxc - self.roc * b[self.cid]
        sxr = self.cs(rxres ** 2)
        den = np.sqrt(sxr * Y["syres"])
        ok = (sxr > 1e-12) & (Y["syres"] > 1e-12)
        rho_o = np.where(ok, np.divide(self.cs(rxres * Y["ryres"]), den, out=np.zeros(self.M), where=den > 1e-12), 0.0)
        out = dict(rho=rho, rho_o=rho_o)
        for nm, v in (("gap", rx), ("gap_o", np.round(rxres, 9))):
            order = np.lexsort((self.tie, -v, self.cid))
            top = np.zeros(self.N)
            top[order[self.posin < self.k[self.cid]]] = 1.0
            ts = self.cs(Y["y"] * top)
            out[nm] = ts / self.k - (Y["tot"] - ts) / (self.n - self.k)
            out["top_" + nm] = top.astype(bool)
        return out

    def rank_score(self, x):
        x = np.asarray(x, float).copy()
        if np.isnan(x).any():                       # single columns: missing -> the cell median (neutral rank)
            for s, e in zip(self.starts, self.ends):
                v = x[s:e]
                m = np.isnan(v)
                if m.any():
                    v[m] = np.nanmedian(v) if not m.all() else 0.0
        return self.crank(x)


def sess_series(C, x, w, mask=None):
    """lot- (or top-lot-) weighted session values; re-applies the session rule on a cell subset."""
    D = pd.DataFrame({"date": C.date.to_numpy(), "x": x * w, "w": w, "n": C.n.to_numpy()})
    if mask is not None:
        D = D[mask]
    a = D.groupby("date").agg(x=("x", "sum"), w=("w", "sum"), cells=("n", "size"), lots=("n", "sum"))
    a = a[(a.cells >= MIN_SESS_CELLS) & (a.lots >= MIN_SESS_LOTS)]
    return a.x / a.w


def tstat(v):
    v = np.asarray(v, float)
    n = len(v)
    if n < 3 or v.std(ddof=1) == 0:
        return dict(n=int(n), mean=float(v.mean()) if n else None, t=0.0, p1=0.5, p2=1.0, se=0.0)
    se = v.std(ddof=1) / np.sqrt(n)
    t = v.mean() / se
    return dict(n=int(n), mean=float(v.mean()), se=float(se), t=float(t), p1=float(stats.t.sf(t, n - 1)),
                p2=float(2 * stats.t.sf(abs(t), n - 1)))


def summ(v):
    """v = per-session Series."""
    s = np.sort(v.to_numpy())
    o = tstat(s)
    tot = s.sum()
    o.update(wo_best=float(s[:-1].mean()), wo_top2=float(s[:-2].mean()),
             best_share=float(s[-1] / tot) if tot > 0 else None, pos_share=float((s > 0).mean()),
             before=tstat(v[v.index < ARENA]), frm=tstat(v[v.index >= ARENA]))
    half = stats.t.ppf(0.975, o["n"] - 1) * o["se"]
    o["ci95"] = [o["mean"] - half, o["mean"] + half]
    return o


def robust(g):
    d = g.groupby("date").r.agg(["count", "sum"]).sort_values("sum", ascending=False)
    n, tot = int(d["count"].sum()), float(d["sum"].sum())
    wo = lambda k: float(d["sum"].iloc[k:].sum() / d["count"].iloc[k:].sum())  # noqa: E731
    dm = (d["sum"] / d["count"]).to_numpy()
    return dict(lots=n, sessions=int(len(d)), avg_r=tot / n, wo_best_day=wo(1), wo_top2_days=wo(2),
                best_day_share=float(d["sum"].iloc[0] / tot) if tot > 0 else None,
                day_t=float(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))))


def cluster_t(x, w, groups):
    """theta = sum(w x) with sum(w) = 1; cluster-robust sandwich se for each grouping; two-way (CGM) for pairs."""
    theta = float((w * x).sum())
    u = w * (x - theta)

    def V(keys):
        s = pd.Series(u).groupby(keys).sum()
        G = len(s)
        return float((s ** 2).sum() * G / (G - 1)), G
    out = dict(theta=theta)
    for nm, k in groups.items():
        v, G = V(k)
        out[nm] = dict(G=G, se=float(np.sqrt(v)), t=theta / float(np.sqrt(v)) if v > 0 else 0.0)
    return out, V


def main(ds_path, sc_path, res_path, c_path, out_path):
    rng = np.random.default_rng(20261231)
    P = pd.read_parquet(sc_path)
    assert P.date.max() <= LAST and P.entry_time.dt.strftime("%Y-%m-%d").max() <= LAST
    assert not ((P.date >= "2024-11-01") & (P.date <= "2025-02-28")).any()
    D = pd.read_parquet(ds_path, columns=["lot_id", "date"] + [c for c in W1COLS if c not in ("side", "mins_from_open")])
    assert D.date.max() <= LAST
    P = P.merge(D.drop(columns="date"), on="lot_id", how="left", validate="1:1")
    A = json.load(open(res_path))
    CE = Cells(P)
    Q, C = CE.Q, CE.C
    R = dict(source="Live (paper fills), LR8 R (trades.meta basis), OOS 36 sessions 2026-11-04..2026-12-24",
             note="Educational only - not financial advice. Report only; never a live per-setup filter (STOP2).",
             fits=0, coverage=dict(cells=CE.M, lots=CE.N, sessions=int(C.date.nunique()),
                                   setups=int(C.strategy.nunique()), top_lots=int(CE.k.sum())))
    Yr = CE.ykit(Q.r.to_numpy(float))
    days = np.array(sorted(C.date.unique()))
    wn, wk = C.n.to_numpy(), C.k.to_numpy()
    W = {"rho": wn, "rho_o": wn, "gap": wk, "gap_o": wk}

    # ---------------- 0. reproduction
    RX, E, SV = {}, {}, {}
    for s in SCORES:
        RX[s] = CE.rank_score(Q[s].to_numpy())
        E[s] = CE.metrics(RX[s], Yr)
        SV[s] = {m: sess_series(C, E[s][m], W[m]) for m in MET}
    R["reproduction"] = {}
    for s in SCORES:
        R["reproduction"][s] = {m: summ(SV[s][m]) for m in MET}
        for m in MET:
            a = A["scores"][s][m]
            R["reproduction"][s][m]["analystA_mean"], R["reproduction"][s][m]["analystA_t"] = a["mean"], a["t"]
            R["reproduction"][s][m]["abs_diff_mean"] = abs(a["mean"] - R["reproduction"][s][m]["mean"])
    R["reproduction_max_abs_diff"] = max(R["reproduction"][s][m]["abs_diff_mean"] for s in SCORES for m in MET)
    R["top_groups"] = {s: dict(top=robust(Q[E[s]["top_gap"]]), rest=robust(Q[~E[s]["top_gap"]]),
                               top_before=robust(Q[E[s]["top_gap"] & (Q.date < ARENA).to_numpy()]),
                               top_from=robust(Q[E[s]["top_gap"] & (Q.date >= ARENA).to_numpy()])) for s in MAIN}
    print("reproduction max |diff| vs analyst A:", R["reproduction_max_abs_diff"], flush=True)

    # ---------------- 1. null calibration at the real cells
    def draw_stats(E1):
        o = {}
        for m in MET:
            v = sess_series(C, E1[m], W[m]).to_numpy()
            se = v.std(ddof=1) / np.sqrt(len(v))
            o[m] = (v.mean(), v.mean() / se, se)
        return o

    def null_table(draws, obs_scores=MAIN):
        o = {}
        for m in MET:
            a = np.array([d[m] for d in draws])
            o[m] = dict(draws=len(a), mean=float(a[:, 0].mean()), sd_of_mean=float(a[:, 0].std(ddof=1)),
                        bias_z=float(a[:, 0].mean() / (a[:, 0].std(ddof=1) / np.sqrt(len(a)))),
                        q025=float(np.quantile(a[:, 0], .025)), q975=float(np.quantile(a[:, 0], .975)),
                        share_day_t_ge_2=float((a[:, 1] >= 2.0).mean()), share_abs_t_ge_2=float((np.abs(a[:, 1]) >= 2.0).mean()),
                        median_session_se=float(np.median(a[:, 2])),
                        perm_p_one_sided={s: float((1 + (a[:, 0] >= SV[s][m].mean()).sum()) / (len(a) + 1)) for s in obs_scores})
        return o
    # (a) score permuted inside each cell: the exact "no information inside the cell" null. For a tie-free score
    #     its distribution is the same for every score, so one table serves W1 / W2 / W3.
    base = CE.crank(rng.random(CE.N))
    dr = []
    for _ in range(2000):
        dr.append(draw_stats(CE.metrics(base[np.lexsort((rng.random(CE.N), CE.cid))], Yr)))
    R["null_a_score_permuted_inside_cells"] = null_table(dr)
    # the same with W1's own (tied?) ranks
    dr = []
    for _ in range(500):
        dr.append(draw_stats(CE.metrics(RX["s_w1"][np.lexsort((rng.random(CE.N), CE.cid))], Yr)))
    R["null_a2_W1_ranks_permuted_inside_cells"] = null_table(dr, ["s_w1"])
    # (b) r shuffled over the whole covered OOS window, scores fixed (cell sizes, score structure kept)
    r0 = Q.r.to_numpy(float)
    drs = {s: [] for s in ("s_w1", "s_w2", "s_geo")}
    for _ in range(300):
        Yp = CE.ykit(r0[rng.permutation(CE.N)])
        for s in drs:
            drs[s].append(draw_stats(CE.metrics(RX[s], Yp)))
    R["null_b_r_shuffled_whole_window"] = {s: null_table(drs[s], [s]) for s in drs}
    # (c) r shuffled inside each session across cells (keeps the session's R level, breaks cells)
    sid = pd.factorize(Q.date)[0]
    drs = {s: [] for s in ("s_w1", "s_w2", "s_geo")}
    for _ in range(300):
        Yp = CE.ykit(r0[np.lexsort((rng.random(CE.N), sid))][np.argsort(np.argsort(sid, kind="stable"), kind="stable")]
                     if False else _shuffle_within(r0, sid, rng))
        for s in drs:
            drs[s].append(draw_stats(CE.metrics(RX[s], Yp)))
    R["null_c_r_shuffled_inside_session"] = {s: null_table(drs[s], [s]) for s in drs}
    # (d) analyst A's 60 refits on shuffled targets + 20 random scores: is the DAY t calibrated for fitted scores?
    cal = {}
    for nm, cols in (("N1_whole_window_refits", [f"s_n1_{i:02d}" for i in range(30)]),
                     ("N2_within_setup_refits", [f"s_n2_{i:02d}" for i in range(30)]),
                     ("B0_random", [f"rand_{i:02d}" for i in range(20)])):
        rows = [draw_stats(CE.metrics(CE.rank_score(Q[c].to_numpy()), Yr)) for c in cols]
        cal[nm] = {}
        for m in MET:
            a = np.array([d[m] for d in rows])
            cal[nm][m] = dict(n=len(a), mean=float(a[:, 0].mean()), sd_of_mean=float(a[:, 0].std(ddof=1)),
                              min=float(a[:, 0].min()), max=float(a[:, 0].max()),
                              median_session_se=float(np.median(a[:, 2])),
                              t_min=float(a[:, 1].min()), t_max=float(a[:, 1].max()),
                              n_t_ge_2=int((a[:, 1] >= 2).sum()), n_abs_t_ge_2=int((np.abs(a[:, 1]) >= 2).sum()),
                              rank_from_top={s: int(1 + (a[:, 0] >= SV[s][m].mean()).sum()) for s in ("s_w1", "s_w2", "s_geo")},
                              z={s: float((SV[s][m].mean() - a[:, 0].mean()) / a[:, 0].std(ddof=1)) for s in ("s_w1", "s_w2", "s_geo")})
    R["null_d_refits_day_t_calibration"] = cal
    # (e) session-level sign-flip p (symmetric null on the 36 session values)
    flips = rng.choice([-1.0, 1.0], size=(20000, len(days)))
    R["signflip_p_one_sided"] = {s: {m: float(((flips * SV[s][m].to_numpy()).mean(1) >= SV[s][m].mean()).mean())
                                     for m in MET} for s in MAIN}
    print("nulls done", flush=True)

    # ---------------- 2. clustering of the error
    D_ = len(days)
    ndate = C.groupby("date").n.transform("sum").to_numpy()
    kdate = C.groupby("date").k.transform("sum").to_numpy()
    WS = {"rho": wn / ndate / D_, "rho_o": wn / ndate / D_, "gap": wk / kdate / D_, "gap_o": wk / kdate / D_}
    iso = pd.to_datetime(C.date).dt.strftime("%G-%V").to_numpy()
    grp = dict(session=C.date.to_numpy(), fold=C.fold.to_numpy(), week=iso, setup=C.strategy.to_numpy(),
               family=C.family.to_numpy(), cell=np.arange(CE.M))
    clus = {}
    series = {s: {m: E[s][m] for m in MET} for s in MAIN}
    series["s_w1-s_geo"] = {m: E["s_w1"][m] - E["s_geo"][m] for m in MET}
    series["s_w2-s_geo"] = {m: E["s_w2"][m] - E["s_geo"][m] for m in MET}
    for s in series:
        clus[s] = {}
        for m in MET:
            o, V = cluster_t(series[s][m], WS[m], grp)
            for a, b in (("session", "setup"), ("session", "family")):
                va, vb = V(grp[a])[0], V(grp[b])[0]
                vab = V(pd.Series(grp[a]).astype(str) + "|" + pd.Series(grp[b]).astype(str))[0]
                v2 = va + vb - vab
                o[f"twoway_{a}_{b}"] = dict(se=float(np.sqrt(v2)) if v2 > 0 else None,
                                            t=o["theta"] / float(np.sqrt(v2)) if v2 > 0 else None)
            v = sess_series(C, series[s][m], W[m]) if "-" not in s else \
                sess_series(C, E[s.split("-")[0]][m], W[m]) - sess_series(C, E[s.split("-")[1]][m], W[m])
            x = v.to_numpy()
            # block means (fold / ISO week), equal weight per block
            fo = pd.Series(x, index=v.index).groupby(C.drop_duplicates("date").set_index("date").fold.reindex(v.index).to_numpy()).mean()
            wk_ = pd.Series(x, index=v.index).groupby(pd.to_datetime(v.index).strftime("%G-%V")).mean()
            o["fold_means_t"] = tstat(fo.to_numpy())
            o["week_means_t"] = tstat(wk_.to_numpy())
            o["lag1_autocorr"] = float(np.corrcoef(x[:-1], x[1:])[0, 1])
            xc = x - x.mean()
            g0 = (xc ** 2).sum() / len(x)
            nw = g0 + 2 * sum((1 - L / 4) * (xc[L:] * xc[:-L]).sum() / len(x) for L in (1, 2, 3))
            o["newey_west_lag3_t"] = float(x.mean() / np.sqrt(nw / len(x))) if nw > 0 else None
            bs = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(5000)])
            o["session_bootstrap_ci95"] = [float(np.quantile(bs, .025)), float(np.quantile(bs, .975))]
            o["day_t"] = tstat(x)["t"]
            clus[s][m] = o
    R["clustering"] = clus
    # per-setup equal-weight read: one value per setup (>= 30 covered lots), t over setups (twins move together)
    ps = {}
    for s in MAIN:
        g = pd.DataFrame({"setup": C.strategy, "family": C.family, "n": wn, "k": wk, "rho": E[s]["rho"] * wn,
                          "rho_o": E[s]["rho_o"] * wn, "gap": E[s]["gap"] * wk, "gap_o": E[s]["gap_o"] * wk})
        a = g.groupby("setup").agg(family=("family", "first"), n=("n", "sum"), k=("k", "sum"), rho=("rho", "sum"),
                                   rho_o=("rho_o", "sum"), gap=("gap", "sum"), gap_o=("gap_o", "sum"))
        a = a[a.n >= 30]
        ps[s] = {}
        for m in MET:
            v = a[m] / (a.n if m.startswith("rho") else a.k)
            f = v.groupby(a.family).mean()
            ps[s][m] = dict(setups=int(len(v)), mean=float(v.mean()), t_over_setups=tstat(v.to_numpy())["t"],
                            median=float(v.median()), share_pos=float((v > 0).mean()),
                            sign_p=float(stats.binomtest(int((v > 0).sum()), int((v != 0).sum()), 0.5).pvalue) if (v != 0).any() else 1.0,
                            families=int(len(f)), t_over_family_means=tstat(f.to_numpy())["t"],
                            family_share_pos=float((f > 0).mean()))
    R["per_setup_equal_weight"] = ps
    print("clustering done", flush=True)

    # ---------------- 3. carry
    lots_by_setup = C.groupby("strategy").n.sum().sort_values(ascending=False)
    lots_by_family = C.groupby("family").n.sum().sort_values(ascending=False)
    carry = dict(busiest_setups=lots_by_setup.head(3).to_dict(), busiest_families=lots_by_family.head(3).to_dict())
    for s in MAIN:
        carry[s] = {}
        for m in MET:
            x = E[s][m]
            o = {}
            full = sess_series(C, x, W[m])
            loo = [tstat(full.drop(d).to_numpy()) for d in full.index]
            o["leave_one_session_out_t"] = [min(z["t"] for z in loo), max(z["t"] for z in loo)]
            o["leave_one_session_out_mean"] = [min(z["mean"] for z in loo), max(z["mean"] for z in loo)]
            srt = full.sort_values(ascending=False)
            o["wo_best_session"] = tstat(srt.iloc[1:].to_numpy())
            o["wo_top2_sessions"] = tstat(srt.iloc[2:].to_numpy())
            o["wo_worst_session"] = tstat(srt.iloc[:-1].to_numpy())
            o["best_session"], o["worst_session"] = srt.index[0], srt.index[-1]
            for nm, key, names in (("wo_busiest_setup", "strategy", lots_by_setup.index[:1]),
                                   ("wo_top3_setups", "strategy", lots_by_setup.index[:3]),
                                   ("wo_top10_setups", "strategy", lots_by_setup.index[:10]),
                                   ("wo_busiest_family", "family", lots_by_family.index[:1]),
                                   ("wo_second_family", "family", lots_by_family.index[1:2]),
                                   ("wo_top2_families", "family", lots_by_family.index[:2]),
                                   ("only_busiest_family", "family", lots_by_family.index[1:])):
                o[nm] = summ(sess_series(C, x, W[m], ~C[key].isin(names).to_numpy()))
            lf = []
            for f in lots_by_family.index[:15]:
                z = tstat(sess_series(C, x, W[m], (C.family != f).to_numpy()).to_numpy())
                lf.append((f, z["mean"], z["t"]))
            o["leave_one_family_out_t_range_top15"] = [min(z[2] for z in lf), max(z[2] for z in lf)]
            o["leave_one_family_out_lowest"] = min(lf, key=lambda z: z[2])
            ls = []
            for st in lots_by_setup.index[:40]:
                z = tstat(sess_series(C, x, W[m], (C.strategy != st).to_numpy()).to_numpy())
                ls.append((st, z["mean"], z["t"]))
            o["leave_one_setup_out_t_range_top40"] = [min(z[2] for z in ls), max(z[2] for z in ls)]
            lo = []
            for f in sorted(C.fold.unique()):
                z = tstat(sess_series(C, x, W[m], (C.fold != f).to_numpy()).to_numpy())
                lo.append((int(f), z["mean"], z["t"]))
            o["leave_one_fold_out_t_range"] = [min(z[2] for z in lo), max(z[2] for z in lo)]
            o["fold_means"] = full.groupby(C.drop_duplicates("date").set_index("date").fold.reindex(full.index).to_numpy()).mean().round(4).tolist()
            carry[s][m] = o
    R["carry"] = carry
    print("carry done", flush=True)

    # ---------------- 4. multiple testing
    cells = []

    def walk(o, path):
        if isinstance(o, dict):
            if isinstance(o.get("t"), (int, float)) and o.get("t") is not None and np.isfinite(o["t"]):
                n = o.get("sessions") or o.get("n") or 36
                if isinstance(n, (int, float)) and n >= 3:
                    cells.append((path, float(o["t"]), int(n)))
            for k, v in o.items():
                walk(v, path + "/" + str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, path + f"[{i}]")
    for sec in ("scores", "paired", "robustness", "S2_top_tenth_all_lots_r_dm", "S3_block_cells_descriptive_only",
                "skeptic"):
        walk(A[sec], sec)
    T = pd.DataFrame(cells, columns=["path", "t", "n"])
    T["p2"] = 2 * stats.t.sf(T.t.abs(), T.n - 1)
    T = T.sort_values("p2").reset_index(drop=True)
    mt = len(T)
    T["holm"] = np.minimum(1, np.maximum.accumulate(T.p2 * (mt - np.arange(mt))))
    T["bh"] = np.minimum(1, (T.p2 * mt / (np.arange(mt) + 1))[::-1].cummin()[::-1])
    key_paths = ["scores/s_w1/rho", "scores/s_w2/rho", "scores/s_geo/rho", "scores/s_w1/rho_o", "scores/s_w2/rho_o",
                 "scores/s_geo/rho_o", "scores/s_geo/gap", "scores/s_geo/gap_o", "scores/s_early/rho",
                 "scores/s_fill/rho", "scores/r_hat_v0/rho", "scores/r_hat_v0/rho_o", "paired/s_w1_minus_s_geo/gap",
                 "paired/s_w1_minus_s_geo/rho", "paired/s_w2_minus_s_geo/rho", "scores/s_geo/rho/from_ARENA",
                 "scores/s_early/rho/from_ARENA", "scores/s_w2/rho/from_ARENA", "scores/s_w1/rho_o/before_ARENA",
                 "S2_top_tenth_all_lots_r_dm/s_w2"]
    p1 = {s: R["reproduction"][s]["rho"]["p1"] for s in ("s_w1", "s_w2")}
    lo_, hi_ = sorted(p1, key=p1.get)
    holm2 = {lo_: min(1.0, 2 * p1[lo_])}
    holm2[hi_] = max(holm2[lo_], p1[hi_])
    R["multiple_testing"] = dict(
        registered_primary_family_holm=holm2, cells_with_t_in_v3_results=mt, abs_t_ge_2=int((T.t.abs() >= 2).sum()),
        survive_holm_05=int((T.holm <= .05).sum()), survive_bh_05=int((T.bh <= .05).sum()),
        expected_abs_t_ge_2_by_chance=float(mt * 2 * stats.t.sf(2, 35)),
        key={p: T[T.path == p][["t", "n", "p2", "holm", "bh"]].iloc[0].to_dict() for p in key_paths if (T.path == p).any()},
        missing_key_paths=[p for p in key_paths if not (T.path == p).any()],
        holm_survivors=T[T.holm <= .05].path.tolist()[:80])
    print("multiple testing done", mt, flush=True)

    # ---------------- 5. power / MDE
    n_ = len(days)
    mult = float(stats.t.ppf(0.975, n_ - 1) + stats.t.ppf(0.80, n_ - 1))
    pw = dict(multiplier=mult, SE0_perm={m: R["null_a_score_permuted_inside_cells"][m]["sd_of_mean"] for m in MET},
              SE0_perm_median_session_se={m: R["null_a_score_permuted_inside_cells"][m]["median_session_se"] for m in MET},
              analystA_SE0={m: A["MDE"][m]["SE0"] for m in MET}, scores={})
    for s in MAIN + ["s_state", "s_fill", "r_hat_v0", "s_raw"]:
        pw["scores"][s] = {}
        for m in MET:
            z = R["reproduction"][s][m]
            se = z["se"] or 1e-12
            o = dict(mean=z["mean"], se_own=se, se_ratio_vs_random=se / pw["SE0_perm_median_session_se"][m],
                     mde_own=mult * se, ci95=z["ci95"], upper95_one_sided=z["mean"] + stats.t.ppf(0.95, n_ - 1) * se)
            for nm, eff in (("rho_0.02", .02), ("rho_0.03", .03), ("rho_0.05", .05)) if m.startswith("rho") else \
                    (("gap_0.03R", .03), ("gap_0.05R", .05), ("gap_0.10R", .10)):
                o["power_" + nm + "_own_se"] = float(stats.nct.sf(2.0, n_ - 1, eff / se))
                o["power_" + nm + "_random_se"] = float(stats.nct.sf(2.0, n_ - 1, eff / pw["SE0_perm_median_session_se"][m]))
            pw["scores"][s][m] = o
    # is the session-to-session spread of a fitted score larger than a random score's? (sd of session values)
    rs = np.array([[sess_series(C, CE.metrics(CE.rank_score(Q[f"rand_{i:02d}"].to_numpy()), Yr)[m], W[m]).std(ddof=1)
                    for m in MET] for i in range(20)])
    pw["random_score_session_sd_range"] = {m: [float(rs[:, j].min()), float(rs[:, j].max())] for j, m in enumerate(MET)}
    pw["fitted_score_session_sd"] = {s: {m: float(SV[s][m].std(ddof=1)) for m in MET} for s in SCORES}
    nf = [f"s_n1_{i:02d}" for i in range(30)]
    ns = np.array([[sess_series(C, CE.metrics(CE.rank_score(Q[c].to_numpy()), Yr)[m], W[m]).std(ddof=1) for m in MET] for c in nf])
    pw["N1_refit_session_sd_median"] = {m: float(np.median(ns[:, j])) for j, m in enumerate(MET)}
    R["power"] = pw

    # ---------------- 6. ARENA halves
    ar = {}
    for s in SCORES:
        ar[s] = {}
        for m in MET:
            v = SV[s][m]
            a, b = v[v.index < ARENA].to_numpy(), v[v.index >= ARENA].to_numpy()
            w = stats.ttest_ind(b, a, equal_var=False)
            ar[s][m] = dict(before=tstat(a), frm=tstat(b), diff_from_minus_before=float(b.mean() - a.mean()),
                            welch_t=float(w.statistic), welch_p2=float(w.pvalue),
                            before_wo_best=float(np.sort(a)[:-1].mean()), from_wo_best=float(np.sort(b)[:-1].mean()))
    R["arena_halves"] = ar

    # ---------------- 7. geometry or cost arithmetic
    geo = {}
    Yg = CE.ykit(Q.r_gross.to_numpy(float))
    Yc = CE.ykit((Q.r - Q.r_gross).to_numpy(float))          # minus the cost in R (higher = cheaper)
    for s in SCORES:
        geo[s] = {}
        for nm, Y in (("gross_R", Yg), ("minus_cost_R", Yc)):
            Eg = CE.metrics(RX[s], Y)
            geo[s][nm] = {m: summ(sess_series(C, Eg[m], W[m])) for m in MET}
    R["gross_and_cost"] = geo
    R["cost_r_covered"] = dict(mean=float((Q.r_gross - Q.r).mean()), median=float((Q.r_gross - Q.r).median()),
                               within_cell_sd=float(np.sqrt((CE.cen((Q.r_gross - Q.r).to_numpy(float)) ** 2).mean())),
                               within_cell_sd_net_r=float(np.sqrt((CE.cen(r0) ** 2).mean())))

    def partial(xr, ctrl_ranks, Y=Yr):
        """within-cell partial rank corr of x with r given entry order + controls (rank residuals, least squares)."""
        out = np.zeros(CE.M)
        for i, (s_, e_) in enumerate(zip(CE.starts, CE.ends)):
            Z = np.column_stack([np.ones(e_ - s_), CE.ro[s_:e_]] + [c[s_:e_] for c in ctrl_ranks])
            a = xr[s_:e_] - Z @ np.linalg.lstsq(Z, xr[s_:e_], rcond=None)[0]
            b = Y["ryc"][s_:e_] - Z @ np.linalg.lstsq(Z, Y["ryc"][s_:e_], rcond=None)[0]
            d = np.sqrt((a * a).sum() * (b * b).sum())
            out[i] = (a * b).sum() / d if d > 1e-9 else 0.0
        return summ(sess_series(C, out, wn))
    FR = {c: CE.rank_score(Q[c].to_numpy()) for c in W1COLS}
    par = {}
    for nm, x, ctrl in (("W1 | W3", RX["s_w1"], [RX["s_geo"]]), ("W2 | W3", RX["s_w2"], [RX["s_geo"]]),
                        ("W3 | W1", RX["s_geo"], [RX["s_w1"]]), ("W3 | W2", RX["s_geo"], [RX["s_w2"]]),
                        ("W3 | stop_pct_dec", RX["s_geo"], [FR["stop_pct_dec"]]),
                        ("W3 | spread_bps", RX["s_geo"], [FR["spread_bps"]]),
                        ("W3 | stop_pct_dec, spread_bps", RX["s_geo"], [FR["stop_pct_dec"], FR["spread_bps"]]),
                        ("W3 | atr_pct_prior", RX["s_geo"], [FR["atr_pct_prior"]]),
                        ("W3 | atr_pct_prior, log_adv", RX["s_geo"], [FR["atr_pct_prior"], FR["log_adv"]]),
                        ("stop_pct_dec | atr_pct_prior", FR["stop_pct_dec"], [FR["atr_pct_prior"]]),
                        ("atr_pct_prior | stop_pct_dec", FR["atr_pct_prior"], [FR["stop_pct_dec"]]),
                        ("W1 | spy_vs_0950", RX["s_w1"], [FR["spy_vs_0950"]]),
                        ("W2 | spy_vs_0950", RX["s_w2"], [FR["spy_vs_0950"]])):
        par[nm] = partial(x, ctrl)
        par[nm + " (gross R)"] = partial(x, ctrl, Yg)
    R["partial_rho_given_order_and"] = par
    # 7b. scale or direction? R is measured in stop distances, so a wide-stop / high-ATR lot has a compressed R;
    #     with a negative average R, compression alone lifts R without any information on direction. Compression
    #     cannot change the SIGN of a lot's R: win-rate gap = direction; |R| rank = scale; and a pure scale effect
    #     flips the sign of the gap between cells whose mean R is below / above zero.
    Yw = CE.ykit((Q.r > 0).to_numpy(float))
    Ywg = CE.ykit((Q.r_gross > 0).to_numpy(float))
    Ya = CE.ykit(np.abs(r0))
    cm = Yr["tot"] / CE.n
    sd_ = {}
    cand = {s: RX[s] for s in SCORES}
    cand.update({"col:atr_pct_prior": FR["atr_pct_prior"], "col:stop_pct_dec": FR["stop_pct_dec"],
                 "col:log_adv": FR["log_adv"], "col:-spread_bps": CE.rank_score(-Q.spread_bps.to_numpy(float))})
    for s, rx in cand.items():
        Ew, Ewg, Ea, Er = CE.metrics(rx, Yw), CE.metrics(rx, Ywg), CE.metrics(rx, Ya), CE.metrics(rx, Yr)
        sd_[s] = dict(win_rate_gap=summ(sess_series(C, Ew["gap"], wk)), win_rate_gap_o=summ(sess_series(C, Ew["gap_o"], wk)),
                      win_rate_gap_gross=summ(sess_series(C, Ewg["gap"], wk)),
                      rho_with_abs_r=summ(sess_series(C, Ea["rho"], wn)), abs_r_gap=summ(sess_series(C, Ea["gap"], wk)),
                      gap_cells_mean_r_below_0=summ(sess_series(C, Er["gap"], wk, cm < 0)),
                      gap_cells_mean_r_at_or_above_0=summ(sess_series(C, Er["gap"], wk, cm >= 0)),
                      gap_o_cells_mean_r_below_0=summ(sess_series(C, Er["gap_o"], wk, cm < 0)),
                      gap_o_cells_mean_r_at_or_above_0=summ(sess_series(C, Er["gap_o"], wk, cm >= 0)))
    sd_["cells_mean_r_below_0"] = int((cm < 0).sum())
    sd_["cells_mean_r_at_or_above_0"] = int((cm >= 0).sum())
    sd_["covered_win_rate"] = float((Q.r > 0).mean())
    R["scale_or_direction"] = sd_
    print("geometry / cost done", flush=True)

    # ---------------- 8. analyst C's pockets under BH; single columns re-read
    Cj = json.load(open(c_path))
    rows = []
    for s, S in Cj["splits"].items():
        for grp_ in ("arena", "tercile", "family", "side", "tod", "score_spread"):
            for g, v in S[grp_].items():
                for m in MET:
                    z = v.get(m) if isinstance(v, dict) else None
                    if isinstance(z, dict) and z.get("t") is not None and np.isfinite(z["t"]) and z["sessions"] >= 3:
                        rows.append((f"{grp_}/{g}/{s}/{m}", grp_, z["mean"], z["t"], z["sessions"]))
        v = S["twin_collapsed"]
        for m in MET:
            rows.append((f"twin/{s}/{m}", "twin", v[m]["mean"], v[m]["t"], v[m]["sessions"]))
        for r_ in S["top30"]["rows"]:
            for m, tk in (("rho", "rho_t"), ("rho_o", "rho_o_t"), ("gap", "gap_t"), ("gap_o", "gap_o_t")):
                if r_.get(tk) is not None and np.isfinite(r_[tk]) and r_["cells"] >= 3:
                    rows.append((f"top30/{r_['setup']}/{s}/{m}", "top30", r_[m], r_[tk], r_["cells"]))
    for f in Cj["features"]:
        rows.append((f"feature/{f['feature']}/rho_o", "feature", f["rho_o"], f["rho_o_t"], f["sessions"]))
        rows.append((f"feature/{f['feature']}/gap_o", "feature", f["gap_o"], f["gap_o_t"], f["sessions"]))
    for f, v in Cj["features_gross"].items():
        rows.append((f"feature_gross/{f}/rho_o", "feature_gross", v["rho_o"], v["rho_o_t"], 36))
        rows.append((f"feature_gross/{f}/gap_o", "feature_gross", v["gap_o"], v["gap_o_t"], 36))
    B = pd.DataFrame(rows, columns=["cell", "group", "value", "t", "n"]).dropna()
    B["p2"] = 2 * stats.t.sf(B.t.abs(), B.n - 1)
    B = B.sort_values("p2").reset_index(drop=True)
    mb = len(B)
    B["bh"] = np.minimum(1, (B.p2 * mb / (np.arange(mb) + 1))[::-1].cummin()[::-1])
    B["holm"] = np.minimum(1, np.maximum.accumulate(B.p2 * (mb - np.arange(mb))))
    sl = B[~B.group.isin(["feature", "feature_gross"])].copy().reset_index(drop=True)
    ms = len(sl)
    sl["bh_slices_only"] = np.minimum(1, (sl.p2 * ms / (np.arange(ms) + 1))[::-1].cummin()[::-1])
    named = ["tod/20-30/s_w1/rho_o", "tod/20-30/s_w2/rho_o", "tod/61-120/s_w1/rho_o", "tod/61-120/s_w2/rho_o",
             "tod/61-120/s_geo/rho_o", "tod/61-120/s_geo/gap", "tod/61-120/s_geo/gap_o", "family/GEN/s_geo/rho_o",
             "family/GEN/s_geo/gap_o", "family/GEN/s_geo/gap", "tercile/mid/s_w2/rho_o", "tercile/mid/s_geo/rho_o",
             "tercile/mid/s_geo/gap", "score_spread/high/s_geo/rho_o", "arena/from/s_geo/rho_o", "arena/from/s_geo/gap",
             "arena/before/s_w1/rho_o", "side/short/s_geo/rho_o", "side/long/s_geo/gap", "twin/s_geo/rho_o",
             "twin/s_geo/gap", "feature/atr_pct_prior/rho_o", "feature/atr_pct_prior/gap_o", "feature/stop_pct_dec/rho_o",
             "feature/stop_pct_dec/gap_o", "feature/log_adv/rho_o", "feature/spread_bps/rho_o", "feature/spread_bps/gap_o",
             "feature/sym_lots_today_before/rho_o", "feature/rvol_so_far/rho_o", "feature/range_so_far_atr/rho_o",
             "feature/spy_vs_0950/rho_o", "feature_gross/atr_pct_prior/rho_o", "feature_gross/atr_pct_prior/gap_o",
             "feature_gross/stop_pct_dec/rho_o", "feature_gross/stop_pct_dec/gap_o", "feature_gross/log_adv/rho_o",
             "feature_gross/spread_bps/rho_o"]
    nm_ = {}
    for c in named:
        z = B[B.cell == c]
        if len(z):
            d = z[["value", "t", "n", "p2", "bh", "holm"]].iloc[0].to_dict()
            z2 = sl[sl.cell == c]
            if len(z2):
                d["bh_slices_only"] = float(z2.bh_slices_only.iloc[0])
            nm_[c] = d
    R["analystC_BH"] = dict(tests_collected=mb, by_group=B.group.value_counts().to_dict(),
                            abs_t_ge_2=int((B.t.abs() >= 2).sum()), bh_05=int((B.bh <= .05).sum()),
                            holm_05=int((B.holm <= .05).sum()), slices_tests=ms,
                            slices_bh_05=int((sl.bh_slices_only <= .05).sum()),
                            slices_bh_05_cells=sl[sl.bh_slices_only <= .05].cell.tolist(),
                            slices_bh_05_by_group=sl[sl.bh_slices_only <= .05].group.value_counts().to_dict(),
                            tod_bh_05=sl[(sl.group == "tod") & (sl.bh_slices_only <= .05)].cell.tolist(),
                            top30_bh_05=sl[(sl.group == "top30") & (sl.bh_slices_only <= .05)].cell.tolist(),
                            named=nm_, missing=[c for c in named if c not in nm_])
    # my own read of the 24 registered single columns (no fit), net and gross, with a carry check on the top ones
    fe = []
    for c in W1COLS:
        Ef, Eg = CE.metrics(FR[c], Yr), CE.metrics(FR[c], Yg)
        z, zg = summ(sess_series(C, Ef["rho_o"], wn)), summ(sess_series(C, Eg["rho_o"], wn))
        g_, gg = summ(sess_series(C, Ef["gap_o"], wk)), summ(sess_series(C, Eg["gap_o"], wk))
        o, V = cluster_t(Ef["rho_o"], WS["rho_o"], grp)
        v2 = V(grp["session"])[0] + V(grp["setup"])[0] - V(grp["cell"])[0]
        nog = summ(sess_series(C, Ef["rho_o"], wn, (C.family != lots_by_family.index[0]).to_numpy()))
        fe.append(dict(feature=c, rho_o=z["mean"], t=z["t"], p2=z["p2"], wo_best=z["wo_best"], wo_top2=z["wo_top2"],
                       best_share=z["best_share"], before=z["before"]["mean"], before_t=z["before"]["t"],
                       frm=z["frm"]["mean"], frm_t=z["frm"]["t"], twoway_session_setup_t=o["theta"] / np.sqrt(v2) if v2 > 0 else None,
                       setup_cluster_t=o["setup"]["t"], wo_busiest_family=nog["mean"], wo_busiest_family_t=nog["t"],
                       gap_o=g_["mean"], gap_o_t=g_["t"], gap_o_wo_best=g_["wo_best"], gap_o_wo_top2=g_["wo_top2"],
                       gap_o_best_share=g_["best_share"], gross_rho_o=zg["mean"], gross_t=zg["t"],
                       gross_gap_o=gg["mean"], gross_gap_o_t=gg["t"]))
    F = pd.DataFrame(fe).sort_values("p2").reset_index(drop=True)
    mf = 26                                                # analyst C's family: 24 inputs + 2 extras
    F["holm26"] = np.minimum(1, np.maximum.accumulate(F.p2 * (mf - np.arange(len(F)))))
    F["bh26"] = np.minimum(1, (F.p2 * mf / (np.arange(len(F)) + 1))[::-1].cummin()[::-1])
    R["single_columns"] = F.to_dict("records")
    cnt = [0]

    def count(o):
        if isinstance(o, dict):
            cnt[0] += int(isinstance(o.get("t"), (int, float)))
            for v in o.values():
                count(v)
        elif isinstance(o, list):
            for v in o:
                count(v)
    count(R)
    R["posthoc_numbers_with_a_t_in_this_file"] = cnt[0]
    json.dump(R, open(out_path, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", out_path)


def _shuffle_within(x, gid, rng):
    out = x.copy()
    order = np.lexsort((rng.random(len(x)), gid))
    out[np.argsort(gid, kind="stable")] = x[order]
    return out


if __name__ == "__main__":
    main(*sys.argv[1:6])
