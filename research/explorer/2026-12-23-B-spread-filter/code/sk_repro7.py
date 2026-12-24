"""SKEPTIC sk_repro7: own small simulation of best-day share at 20-30 eff days, SPY direction on best days, F01 rank, share decile sample.
2-year screen. Educational only - not financial advice."""
from sk_repro2 import *; import os
np.seterr(all="ignore"); F = st(N[:, fi], S[:, fi]); e = elig(F, fi.sum()); b = e & (F.avg > 0).to_numpy(); g = np.random.default_rng(12)
L = g.choice(np.flatnonzero(e & F.eff.between(20, 30).to_numpy()), 400, replace=False); n0 = N[L][:, fi]; e0 = S[L][:, fi] - F.avg.to_numpy()[L][:, None] * n0; nd = n0.shape[1]
for mode in ("boot", "flip"):
    for ed in (0, .05):
        a = c = 0
        for _ in range(150):
            if mode == "boot": ix = ((g.integers(0, nd, nd // 5 + 1)[:, None] + np.arange(5)) % nd).ravel()[:nd]; n, x = n0[:, ix], e0[:, ix]
            else: n, x = n0, e0 * np.repeat(g.choice([-1, 1], nd // 5 + 1), 5)[:nd]
            s = x + ed * n; T = s.sum(1); p = T > 0; a += p.sum(); c += (p & (s.max(1) >= .5 * T)).sum()
        print(mode, "edge", ed, "share>=50%% if positive %.3f" % (c / a))
E_ = lambda d: pd.Timestamp(d, tz="America/New_York"); q = pd.read_parquet(os.environ["MCF_ROOT"] + "/data/cache_hist/1Min/SPY.parquet", columns=["close"], filters=[[("__index_level_0__", "<", E_("2024-11-01"))], [("__index_level_0__", ">=", E_("2025-03-01"))]])
q.index = q.index.tz_convert("America/New_York"); q = q.between_time("09:30", "15:59"); d = q.index.strftime("%Y-%m-%d"); last = q.close.groupby(d).last(); a = q.between_time("09:49", "09:49"); a.index = a.index.strftime("%Y-%m-%d"); mv = (last / a.close - 1).reindex(dd[fi]).to_numpy()
print("SPY missing", np.isnan(mv).sum(), "best day with side", ((mv[F.best] * np.where(long, 1, -1)) > 0)[b].mean(), "all traded days of BASE, spec-mean", np.mean([((mv * (1 if long[i] else -1)) > 0)[N[i, fi] > 0].mean() for i in np.flatnonzero(b)]))
r = F[b]; print("F01 rank in BASE by t", int(r.t.rank(ascending=False)[9029]), "by eq_t", int(r.eq_t.rank(ascending=False)[9029]), "by avg", int(r.avg.rank(ascending=False)[9029])); print("BASE per cell", np.bincount(cell[b], minlength=8))
sg = (F.avg / F.t).abs() / 1; print("BASE specs expected t>=2 at .05:", int((.05 / sg >= 2)[b].sum()), "eligible:", int((.05 / sg >= 2)[e].sum()))
