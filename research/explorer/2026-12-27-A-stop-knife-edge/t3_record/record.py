"""A16 T3: stop range of each setup's record (bars B2, B3). Research only. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.analytics.robust import day_t
H = os.path.dirname(os.path.abspath(__file__)); T2 = H + "/../t2_sim/"
DATA = "/tmp/claude-0/-home-user-MCF/489e6e9e-3102-50b2-8dee-df5f315b49a9/scratchpad/data/"
CORE = ["R0", "S1-", "S1+", "S2-", "S2+", "S3-", "S3+"]; EARLY = ["R0", "S1-", "S2-", "S3-"]
K = ["account", "date", "setup"]; ND = 5000
D = pd.read_csv(T2 + "days.csv.gz"); U = pd.read_csv(T2 + "days_nounknown.csv.gz")
X = pd.read_parquet(DATA + "trades.parquet")

# ---------- 1. is days.csv consistent? ----------
chk = {}
g = D.groupby(K)
chk["setup_days"] = int(g.ngroups); chk["every_day_has_10_versions"] = bool((g.version.nunique() == 10).all() and len(D) == 10 * g.ngroups)
chk["covered_iff_no_unpriced_add"] = bool(((D.n_added_no_yard == 0) == (D.covered == 1)).all())
chk["blank_total_iff_uncovered"] = bool((D.total_r.isna() == (D.covered == 0)).all())
c = D[D.covered == 1]
chk["max_abs_total_minus_live_minus_offline"] = float((c.total_r - c.live_r - c.offline_r).abs().max())
chk["trade_count_identity_breaks"] = int((D.n_trades != D.live_n - D.n_removed + D.n_added).sum())
chk["changed_flag_breaks"] = int(((D.n_removed + D.n_added > 0).astype(int) != D.changed).sum())
x = X[X.run_id == 1] if "run_id" in X else X
t = x.groupby(["account", "date", "strategy"]).r_lr8.agg(["sum", "size"]).reset_index().rename(columns={"strategy": "setup"})
b = D[D.version == "R0"][K + ["live_total_r", "live_n"]].merge(t, on=K, how="outer")
chk["days_not_in_both"] = int(b[["live_n", "size"]].isna().any(axis=1).sum())
chk["max_abs_live_total_vs_trades"] = float((b.live_total_r - b["sum"]).abs().max()); chk["live_n_vs_trades_breaks"] = int((b.live_n != b["size"]).sum())
chk["live_trades"] = int(b["size"].sum())
kd = D[D.version.isin(CORE)].groupby(K).changed.max()
chk["knife_days"] = int(kd.sum()); chk["knife_flag_breaks"] = int((kd != D.groupby(K).knife.max()).sum())
chk["knife_days_with_no_covered_version"] = int((D[D.version.isin(CORE)].groupby(K).covered.max() == 0).sum())
L = pd.read_csv(T2 + "changed_lots.csv")
q = L[L.source.ne("none")].groupby(K + ["version", "change"]).r.sum().unstack(fill_value=0).reset_index()
q = D.merge(q, on=K + ["version"], how="left").fillna({"added": 0, "removed": 0}); q = q[q.covered == 1]
chk["max_abs_total_vs_changed_lots"] = float((q.live_total_r - q.removed + q.added - q.total_r).abs().max())

# ---------- 2. the record ----------
def stats(S, N):
    """S, N: (dates, draws) pooled total R and trades -> avg R, avg R without the best date (picked again in every draw)."""
    s, n = S.sum(0), N.sum(0)
    B = np.where(N > 0, S, -np.inf); i = B.argmax(0); a = np.arange(S.shape[1])
    n2 = n - N[i, a]
    with np.errstate(all="ignore"):
        return np.where(n > 0, s / n, np.nan), np.where(n2 > 0, (s - S[i, a]) / n2, np.nan)
def qtl(v, p): return np.nanquantile(v, p, method="inverted_cdf")
def flip(v, lo, hi): return bool((v > 0 and lo < 0) or (v < 0 and hi > 0))
base = D[D.version == "R0"]
pool = base.groupby("setup").agg(days=("date", "nunique"), trades=("live_n", "sum"))
MEM = sorted(pool[(pool.days >= 5) & (pool.trades >= 20)].index)          # fixed membership, Live's list

def score(src, versions=CORE, drop=(), accts=None, members=MEM, less=0.0, shared=False, seed=16):
    d = src[src.version.isin(versions) & ~src.date.isin(drop) & src.setup.isin(members)]
    if accts is not None: d = d[d.account.isin(accts)]
    d = d.assign(tr=d.total_r - less * (d.n_added - d.n_added_no_yard))
    d["o"] = d.version.map({v: i for i, v in enumerate(versions)}); d = d.sort_values(["setup", "date", "account", "o"])
    rng = np.random.default_rng(seed); out = []
    for st, h in d.groupby("setup"):
        dates = sorted(h.date.unique()); ix = {v: i for i, v in enumerate(dates)}; nd = len(dates)
        if nd < 3: continue
        S = np.zeros((nd, ND)); N = np.zeros((nd, ND)); S0 = np.zeros((nd, 1)); N0 = np.zeros((nd, 1))
        elo, ehi, nlo, nhi = np.zeros((nd, 1)), np.zeros((nd, 1)), np.zeros((nd, 1)), np.zeros((nd, 1)); opts = []
        k = unc = 0; H2 = [z for _, z in h.groupby(["date", "account"])]; kn = [z for z in H2 if z.changed.max() == 1]
        ok = [v for v in versions if all(z[z.version == v].covered.iloc[0] == 1 for z in kn)] if shared else None
        sd = rng.integers(0, len(ok), ND) if shared and ok else None
        for z in H2:
            i = ix[z.date.iloc[0]]; r0, n0 = z.live_total_r.iloc[0], z.live_n.iloc[0]; S0[i] += r0; N0[i] += n0
            if z.changed.max() == 0 or (shared and not ok):
                if z.changed.max(): k += 1
                S[i] += r0; N[i] += n0; elo[i] += r0; ehi[i] += r0; nlo[i] += n0; nhi[i] += n0; continue
            k += 1; unc += int((z.covered == 0).any()); w = z[z.covered == 1] if not shared else z[z.version.isin(ok)]
            tr, nt = w.tr.to_numpy(float), w.n_trades.to_numpy(float)
            j = sd if shared else rng.integers(0, len(w), ND)
            S[i] += tr[j]; N[i] += nt[j]; a, b_ = tr.argmin(), tr.argmax()
            elo[i] += tr[a]; nlo[i] += nt[a]; ehi[i] += tr[b_]; nhi[i] += nt[b_]
            opts.append((tr, nt))
        (m,), (mb,) = stats(S0, N0); a, ab = stats(S, N); s0, n0 = S0[:, 0], N0[:, 0]; T = n0.sum()
        se = np.sqrt(nd / (nd - 1) * ((s0 - m * n0) ** 2).sum()) / T
        lo, hi, blo, bhi = qtl(a, .05), qtl(a, .95), qtl(ab, .05), qtl(ab, .95)
        (xl,), (xlb,) = stats(elo, nlo); (xh,), (xhb,) = stats(ehi, nhi)
        side = max(hi - m, m - lo, 0.0); tot = s0.sum()
        out.append(dict(setup=st, traded_days=nd, trades=int(T), avg_r=m, avg_r_wo_best=mb, best_day=dates[int(s0.argmax())],
            best_day_share=s0.max() / tot if tot > 0 else np.nan, se=se, t_cluster=m / se, day_t=day_t(s0 / n0),
            stop_lo=lo, stop_hi=hi, half_width_max=side, half_width_plain=(hi - lo) / 2, ratio=side / se, ratio_plain=(hi - lo) / 2 / se,
            wo_best_lo=blo, wo_best_hi=bhi, extreme_lo=xl, extreme_hi=xh, extreme_lo_wo_best=xlb, extreme_hi_wo_best=xhb,
            knife_days=k, knife_days_partly_uncovered=unc, flip_avg=flip(m, lo, hi), flip_wo_best=flip(mb, blo, bhi),
            flip_extreme=flip(m, xl, xh) or flip(mb, xlb, xhb), z_avg=abs(m) / se, z_wo_best=abs(mb) / se, no_common_version=bool(shared and kn and not ok)))
    return pd.DataFrame(out)
def bars(r):
    n = len(r); p = r.ratio <= .25; kn = r.knife_days > 0; f = r.flip_avg | r.flip_wo_best
    zf = np.where(r.flip_avg, r.z_avg, np.inf); zb = np.where(r.flip_wo_best, r.z_wo_best, np.inf)
    near = f & (np.where(r.flip_avg, zf < .25, True)) & (np.where(r.flip_wo_best, zb < .25, True))
    o = dict(setups=n, b2_pass=int(p.sum()), b2_pct=round(100 * p.mean(), 2), knife_setups=int(kn.sum()), b2_pass_knife=int((p & kn).sum()),
        b2_pct_knife=round(100 * (p & kn).sum() / max(kn.sum(), 1), 2), b2_pass_plain_half_width=int((r.ratio_plain <= .25).sum()),
        b2_pass_plain_knife=int(((r.ratio_plain <= .25) & kn).sum()),
        flips=int(f.sum()), flip_pct=round(100 * f.mean(), 2), flip_avg=int(r.flip_avg.sum()), flip_wo_best=int(r.flip_wo_best.sum()),
        flips_all_near_zero=int(near.sum()), flips_extreme=int(r.flip_extreme.sum()),
        ratio_median=round(r.ratio.median(), 3), ratio_median_knife=round(r.ratio[kn].median(), 3), ratio_p90=round(float(qtl(r.ratio, .9)), 3), ratio_max=round(r.ratio.max(), 3),
        half_width_median_knife=round(r.half_width_max[kn].median(), 4), half_width_max=round(r.half_width_max.max(), 4), se_median=round(r.se.median(), 4),
        b2_miss=sorted(r.setup[~p]), flip_setups=sorted(r.setup[f]))
    o["B2"] = "could not tell" if kn.sum() < 10 else bool(p.mean() >= .9 and (p & kn).sum() / kn.sum() >= .8)
    o["B3"] = bool(f.mean() <= .05); return o

ALL = sorted(D.account.unique()); AH = [a for a in ALL if a != "gen"]
stopkeys = set(map(tuple, U[K].drop_duplicates().to_numpy()))
NU = pd.concat([D[[k not in stopkeys for k in map(tuple, D[K].to_numpy())]], U], ignore_index=True)
main = score(D); main["accounts"] = main.setup.map(base.groupby("setup").account.unique().map(lambda v: "+".join(sorted(v))))
R = {"main": bars(main)}; sens = {
 "without_1202_1215": dict(src=D, drop=("2026-12-02", "2026-12-15")), "without_half_day_1224": dict(src=D, drop=("2026-12-24",)),
 "testing_A_H_only": dict(src=D, accts=AH), "generator_only": dict(src=D, accts=["gen"]), "yardstick_less_0.05R": dict(src=D, less=.05),
 "earlier_side_only_Live": dict(src=D, versions=EARLY), "no_unknown_mask": dict(src=NU), "with_S5": dict(src=D, versions=CORE + ["S5"]),
 "shared_draw": dict(src=D, shared=True), "check_other_seed": dict(src=D, seed=17)}
Z = {}
for k, a in sens.items(): Z[k] = score(**a); R[k] = bars(Z[k])
R["shared_draw"]["setups_with_no_common_covered_version"] = int(Z["shared_draw"].no_common_version.sum())
# setups whose knife days are all fully covered: no version left out [added reading of the main draw, not a new draw]
full = main[(main.knife_days > 0) & (main.knife_days_partly_uncovered == 0)]; part = main[main.knife_days_partly_uncovered > 0]
R["main_fully_covered_knife_setups"] = bars(full); R["main_partly_uncovered_knife_setups"] = bars(part)
w1 = {v: score(D, versions=["R0", v]) for v in CORE[1:]}   # which shift carries it (description, no draws needed: extremes)
R["largest_move_by_single_shift_over_SE_gt_025"] = {v: int((np.maximum(z.extreme_hi - z.avg_r, z.avg_r - z.extreme_lo) / z.se > .25).sum()) for v, z in w1.items()}
main["b2_pass"] = main.ratio <= .25
for k in ("earlier_side_only_Live", "no_unknown_mask", "shared_draw"):
    main["ratio_" + k] = main.setup.map(Z[k].set_index("setup").ratio); 
main.drop(columns="no_common_version").sort_values("ratio", ascending=False).round(4).to_csv(H + "/setups.csv", index=False)
json.dump({"note": "Educational only - not financial advice", "source": "Live 12-02..12-24 (LR8 costs) for the record; later-stop versions add offline Yardstick R",
  "check_days_csv": chk, "members": len(MEM), "scores": R}, open(H + "/results.json", "w"), indent=1, default=str)
print(json.dumps(chk, indent=0)); 
print(pd.DataFrame({k: v for k, v in R.items() if isinstance(v, dict) and "B2" in v}).drop(["b2_miss", "flip_setups"]).T.to_string())
print(R["largest_move_by_single_shift_over_SE_gt_025"], R["shared_draw"]["setups_with_no_common_covered_version"])
pd.set_option("display.width", 300, "display.max_columns", 50, "display.max_colwidth", 60)
c = "setup accounts traded_days trades avg_r avg_r_wo_best best_day_share se t_cluster day_t stop_lo stop_hi ratio ratio_plain wo_best_lo wo_best_hi extreme_lo extreme_hi knife_days knife_days_partly_uncovered flip_avg flip_wo_best z_avg z_wo_best".split()
print(main[(main.ratio > .2) | main.flip_avg | main.flip_wo_best | main.flip_extreme].sort_values("ratio", ascending=False)[c].round(3).to_string())
for k in R: print(k, R[k].get("b2_miss"), "FLIP", R[k].get("flip_setups"))
