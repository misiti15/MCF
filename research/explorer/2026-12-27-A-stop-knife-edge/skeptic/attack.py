"""A16 final skeptic. Attacks B1-B3 both ways. Research only. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); DATA = sys.argv[1]
D = pd.read_csv(H + "/../t2_sim/days.csv.gz"); K = ["account", "date", "setup"]
CORE = ["R0", "S1-", "S1+", "S2-", "S2+", "S3-", "S3+"]; ND = 5000
b = D[D.version == "R0"]; p = b.groupby("setup").agg(d=("date", "nunique"), n=("live_n", "sum"))
MEM = sorted(p[(p.d >= 5) & (p.n >= 20)].index); R = {}
def stat(S, N):
    s, n = S.sum(0), N.sum(0); a = np.arange(S.shape[1]); i = np.where(N > 0, S, -np.inf).argmax(0); n2 = n - N[i, a]
    with np.errstate(all="ignore"): return np.where(n > 0, s / n, np.nan), np.where(n2 > 0, (s - S[i, a]) / n2, np.nan)
q = lambda v, x: np.nanquantile(v, x, method="inverted_cdf")
def flip(v, lo, hi): return bool((v > 0 and lo < 0) or (v < 0 and hi > 0))
def ratio_ext(base_s, base_n, opts, sign):          # exact outer bound of total/trades over every mix
    lam = base_s / max(base_n, 1)
    for _ in range(30):
        s, n = base_s, base_n
        for tr, nt, r0, n0 in opts:
            j = (sign * (tr - lam * nt)).argmax(); s += tr[j] - r0; n += nt[j] - n0
        new = s / n if n > 0 else lam
        if abs(new - lam) < 1e-12: break
        lam = new
    return lam
def score(vers=CORE, drop=(), skip=(), weight=None, seed=16, qs=(.05, .95)):
    d = D[D.version.isin(vers) & D.setup.isin(MEM) & ~D.date.isin(drop)]; rng = np.random.default_rng(seed); out = []
    for st, h in d.groupby("setup"):
        ds = sorted(h.date.unique()); nd = len(ds)
        if nd < 3: continue
        ix = {v: i for i, v in enumerate(ds)}; S = np.zeros((nd, ND)); N = S.copy(); S0 = np.zeros((nd, 1)); N0 = S0.copy(); opts = []; k = 0
        for (dt, ac), z in h.groupby(["date", "account"]):
            i = ix[dt]; r0, n0 = z.live_total_r.iloc[0], z.live_n.iloc[0]; S0[i] += r0; N0[i] += n0
            if z.changed.max() == 0: S[i] += r0; N[i] += n0; continue
            z = z[~z.version.map(lambda v: (ac, dt, st, v) in skip)]
            if z.changed.max() == 0: S[i] += r0; N[i] += n0; continue
            k += 1; w = z[z.covered == 1]; tr, nt = w.total_r.to_numpy(float), w.n_trades.to_numpy(float)
            pr = None
            if weight is not None: pr = np.where(w.changed == 0, weight, 1.); pr = pr / pr.sum()
            j = rng.choice(len(w), ND, p=pr); S[i] += tr[j]; N[i] += nt[j]; opts.append((tr, nt, r0, n0))
        (m,), (mb,) = stat(S0, N0); a, ab = stat(S, N); s0, n0 = S0[:, 0], N0[:, 0]; T = n0.sum()
        se = np.sqrt(nd / (nd - 1) * ((s0 - m * n0) ** 2).sum()) / T
        lo, hi = q(a, qs[0]), q(a, qs[1]); bl, bh = q(ab, qs[0]), q(ab, qs[1])
        out.append(dict(setup=st, days=nd, trades=T, m=m, mb=mb, se=se, lo=lo, hi=hi, blo=bl, bhi=bh, reach=max(hi - m, m - lo, 0), k=k, rms=np.sqrt(np.nanmean((a - m) ** 2)),
            xlo=ratio_ext(s0.sum(), T, opts, -1), xhi=ratio_ext(s0.sum(), T, opts, 1), fl=flip(m, lo, hi) or flip(mb, bl, bh), fl_a=flip(m, lo, hi)))
    return pd.DataFrame(out)
def bars(r, sel=None):
    if sel is not None: r = r[sel]
    ok = r.reach / r.se <= .25; kn = r.k > 0
    return dict(n=len(r), b2=int(ok.sum()), b2_pct=round(100 * ok.mean(), 1), kn=int(kn.sum()), b2k=int((ok & kn).sum()), b2k_pct=round(100 * (ok & kn).sum() / max(kn.sum(), 1), 1), flips=int(r.fl.sum()), flip_pct=round(100 * r.fl.mean(), 1))
M = score(); R["main"] = bars(M); M["z"] = M.reach / M.se
NM = ("testing2", "2026-12-10", "NM-AR-AM-gapdown-capitulation-long", "S1-")
R["without_impossible_day"] = bars(score(skip=[NM]))
# stop-day setups only
sd = set(b[b.stop_day == 1].setup); v2 = set(b[b.vmin <= -2].setup)
R["only_setups_with_a_stop_refusal"] = bars(M, M.setup.isin(sd)); R["only_setups_that_reached_-2"] = bars(M, M.setup.isin(v2))
R["b1_denominators"] = {k: [int(x.knife.sum()), len(x), round(100 * x.knife.mean(), 1)] for k, x in {"all": b, "reached_-2": b[b.vmin <= -2], "stop_days": b[b.stop_day == 1], "days_vmin_below_0": b[b.vmin < 0], "2+_trades": b[b.live_n >= 2]}.items()}
g = b.groupby("date").agg(k=("knife", "sum"), n=("knife", "size")); f = (b.knife.sum() - g.k) / (len(b) - g.n)
sess = (g.k - g.k.sum() / g.n.sum() * g.n); seb = np.sqrt(17 / 16 * (sess ** 2).sum()) / g.n.sum()
R["b1_by_session"] = dict(loo_min=round(100 * f.min(), 2), loo_max=round(100 * f.max(), 2), sessions_over_10pct=int((g.k / g.n > .1).sum()), se_pts=round(100 * seb, 2))
# plain R
rk = M[M.k > 0]
R["plain_R"] = {n: dict(median=round(x.reach.median(), 4), p90=round(q(x.reach, .9), 3), max=round(x.reach.max(), 3), over={str(c): int((x.reach > c).sum()) for c in (.01, .02, .03, .05, .1, .2)}) for n, x in {"all67": M, "knife42": rk}.items()}
R["outer_bound_every_mix"] = dict(reach_over={str(c): int((np.maximum(M.xhi - M.m, M.m - M.xlo) > c).sum()) for c in (.02, .05, .1)}, over_quarter_se=int((np.maximum(M.xhi - M.m, M.m - M.xlo) / M.se > .25).sum()), sign_avg=int(sum(flip(a, c, d) for a, c, d in zip(M.m, M.xlo, M.xhi))))
# how much wider is the TOTAL doubt once the stop doubt is added
infl = np.sqrt(1 + (M.rms / M.se) ** 2) - 1
R["total_error_growth_pct"] = dict(median=round(100 * infl.median(), 2), median_knife=round(100 * infl[M.k > 0].median(), 2), p90=round(100 * q(infl, .9), 2), over_5pct=int((infl > .05).sum()), over_10pct=int((infl > .10).sum()), max=round(100 * infl.max(), 1))
# SE dependence: few vs many days; a standard SE from the pooled per-day spread
R["by_days"] = {k: bars(M, s) for k, s in {"5-7": M.days <= 7, "8-10": M.days.between(8, 10), "11+": M.days >= 11}.items()}
c = np.sqrt(np.median(M.se ** 2 * M.trades)); s2 = c / np.sqrt(M.trades)
R["b2_with_SE_from_trade_count_only"] = dict(all=int((M.reach / s2 <= .25).sum()), knife=int(((M.reach / s2 <= .25) & (M.k > 0)).sum()))
R["b2_with_SE_floor_0.10"] = dict(all=int((M.reach / M.se.clip(lower=.1) <= .25).sum()), knife=int(((M.reach / M.se.clip(lower=.1) <= .25) & (M.k > 0)).sum()))
R["b2_bar_level"] = {str(x): [int((M.z <= x).sum()), int(((M.z <= x) & (M.k > 0)).sum())] for x in (.25, .3, .4, .5, 1.)}
# version sets and weights
R["set_S2_S3_only"] = bars(score(["R0", "S2-", "S2+", "S3-", "S3+"])); R["set_S2_only"] = bars(score(["R0", "S2-", "S2+"])); R["set_S1_only"] = bars(score(["R0", "S1-", "S1+"])); R["set_S3_only"] = bars(score(["R0", "S3-", "S3+"]))
R["with_S4"] = bars(score(CORE + ["S4-", "S4+"])); R["later_side_only"] = bars(score(["R0", "S1+", "S2+", "S3+"])); R["quartile_range_25_75"] = bars(score(qs=(.25, .75))); R["range_10_90"] = bars(score(qs=(.10, .90)))
# common shift: one version on every setup-day of the arena at once
com = {}; w = D[D.setup.isin(MEM)]; L = b[b.setup.isin(MEM)]; ml = M.set_index("setup")
arena = b.live_total_r.sum() / b.live_n.sum()
for v in CORE + ["S4-", "S4+"]:
    x = w[w.version == v].copy(); un = x.covered == 0; bad = set(x[un].setup)
    x.loc[un, "total_r"] = x.live_total_r; x.loc[un, "n_trades"] = x.live_n
    P = x.groupby(["setup", "date"])[["total_r", "n_trades"]].sum().reset_index(); rows = []
    for st, h in P.groupby("setup"):
        a, ab = stat(h.total_r.to_numpy(float)[:, None], h.n_trades.to_numpy(float)[:, None]); rows.append((st, a[0], ab[0]))
    z = pd.DataFrame(rows, columns=["setup", "a", "ab"]).set_index("setup").join(ml[["m", "mb", "se", "k"]])
    dv = (z.a - z.m).abs(); z["f"] = (np.sign(z.a) * np.sign(z.m) < 0) | (np.sign(z.ab) * np.sign(z.mb) < 0); okc = ~z.index.isin(bad)
    com[v] = dict(setups_moved=int((dv > 1e-9).sum()), over_quarter_SE=int((dv / z.se > .25).sum()), over_0_05R=int((dv > .05).sum()), max_move=round(dv.max(), 3), flips=int(z.f.sum()), with_an_uncovered_day=len(bad), rank_corr=round(z.a.rank().corr(z.m.rank()), 4), max_rank_move=int((z.a.rank() - z.m.rank()).abs().max()))
R["common_shift_all_days"] = com
# leave one session out
lo = {d_: bars(score(drop=(d_,))) for d_ in sorted(b.date.unique())}
R["leave_one_session_out"] = {k: [v["n"], v["b2_pct"], v["b2k_pct"], v["flips"], v["flip_pct"]] for k, v in lo.items()}
# what one ordinary day does (jackknife), for scale
jm, jf, jo = [], [], []
for st, h in L.groupby("setup"):
    y = h.groupby("date")[["live_total_r", "live_n"]].sum(); s, n = y.live_total_r.sum(), y.live_n.sum(); o = (s - y.live_total_r) / (n - y.live_n)
    jm.append((o - s / n).abs().max()); jf.append(bool((np.sign(o) != np.sign(s / n)).any())); jo.append((o - s / n).abs().median())
R["drop_one_day_scale"] = dict(median_of_largest_move=round(float(np.median(jm)), 3), median_of_typical_move=round(float(np.median(jo)), 3), setups_whose_avgR_sign_changes=int(sum(jf)), stop_flips_avgR=int(M.fl_a.sum()))
# Live figures near zero: how many could never pass a sign test
R["near_zero"] = {"avg_or_wobest_within_0.25SE": int((np.minimum(M.m.abs(), M.mb.abs()) / M.se < .25).sum()), "flips_among_far": int((M.fl & (np.minimum(M.m.abs(), M.mb.abs()) / M.se >= .25)).sum())}
# V just before the stop on the days "one poll earlier" removes lots
P = pd.read_parquet(DATA + "/paths.parquet"); O = pd.read_parquet(DATA + "/polls.parquet").sort_values(["account", "date", "t"]); O["i"] = O.groupby(["account", "date"]).cumcount(); O["date"] = O.date.astype(str); P["date"] = P.date.astype(str)
def vat(ac, dt, st, i):
    t = O[(O.account == ac) & (O.date == dt) & (O.i == i)].t.iloc[0]; r = P[(P.account == ac) & (P.date == dt) & (P.setup == st) & (P.t == t)]
    if not len(r): return 0., 0
    r = r.iloc[0]; op = r.open if ac != "gen" and dt >= "2026-12-03" else 0.; return min(r.closed + op, r.closed) if False else r.closed + op, int(r.nlots)
rows = []
for s_ in D[(D.version.isin(["S1-", "S1+"])) & (D.changed == 1)].itertuples():
    v, n = vat(s_.account, s_.date, s_.setup, s_.latch_i if s_.version == "S1-" else s_.latch_i - 1); rows.append((s_.version, s_.account, s_.date, s_.setup, round(v, 3), n, s_.n_removed, s_.n_added))
V = pd.DataFrame(rows, columns="version account date setup V nlots removed added".split()); V.to_csv(H + "/s1_days.csv", index=False)
R["S1_days_V_at_the_poll_whose_entries_change"] = {v: dict(n=len(x), median=round(x.V.median(), 2), within_0_25=int(((x.V + 2).abs() <= .25).sum()), within_0_5=int(((x.V + 2).abs() <= .5).sum()), further_than_1R=int(((x.V + 2).abs() > 1).sum()), nothing_held_V0=int(((x.nlots == 0) & (x.V == 0)).sum())) for v, x in V.groupby("version")}
M.round(4).to_csv(H + "/setups_skeptic.csv", index=False); json.dump(R, open(H + "/results.json", "w"), indent=1, default=float)
for k, v in R.items(): print(k, json.dumps(v, default=float))
