"""B3 skeptic check 2 (POST HOC, no config). 2-year screen. Educational only - not financial advice. sk_meaning2.py <score dir> <results dir>"""
import filters as F
from filters import *
a = day_stats(N[:, FIT], S[:, FIT]); el, base, _ = make(a, FIT.sum()); n, s = N[base][:, FIT], S[base][:, FIT]; d = days[FIT]
bd = d[np.where(n > 0, s, -np.inf).argmax(1)]; vc = pd.Series(bd).value_counts(normalize=True)
print("base", base.sum(), "med share", a.share[base].median(), "ge50", (a.share[base] >= .5).mean(), "ge100", (a.share[base] >= 1).mean(), "eff", a.eff[base].median(), a.eff[el].median(), "days", a.days[base].median(), a.days[el].median(), "ratio", (a.eff / a.days)[base].median(), (a.eff / a.days)[el].median())
print("top10", vc.head(10).sum(), "apr7-10", vc.reindex(["2025-04-07", "2025-04-08", "2025-04-09", "2025-04-10"]).sum())
k = ~((d >= "2025-04-02") & (d <= "2025-04-11")); q = day_stats(n[:, k], s[:, k]); print("no-April days dropped", (~k).sum(), "still >0", (q.avg > 0).sum())
v = day_stats(N[:, VAL], S[:, VAL]); m = el & (a.avg <= 0).to_numpy()
print("BASE FIT/VALID", a.avg[base].mean(), v.avg[base].mean(), "losers", m.sum(), a.avg[m].mean(), v.avg[m].mean(), "VALID days", VAL.sum())
T = pd.read_csv(OUT / "finalists_frozen.csv"); print(T[["id", "n", "days", "eff", "eq_t", "share", "max_overlap"]].round(3).to_string())
