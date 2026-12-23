"""B1 part 2b - one-factor cuts in the up tape, short, same-minute control. Source: 2-year screen. Educational only - not financial advice.
Choices the PREREG leaves open, fixed before the first run:
- rows = all decision bars 10:00,10:30..15:00 with spy_fo > 0.25, adv20 >= 95M (not first-hit); tercile edges on all FIT up-tape rows.
- up day = SPY 09:50->close > +0.3%; daily difference = mean excess(top) - mean excess(bottom); a day needs >= 5 rows a side; t over days (equal day weight).
- time buckets: 10:00-11:00, 11:30-13:30, 14:00-15:00. The control is the mean of the same names at the same minute, so excess per
  time bucket is 0 by construction; raw R is used there (labelled)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import *

OUT = Path(__file__).parents[1] / "results"
MAP = Path(__file__).parents[3] / "bdi/upshort_1222r2/sector_map.csv"
BIG = "2025-04-07"
P = Panel()
tod = np.asarray(P.a["tod"])
BARS = [h * 100 + m for h in range(10, 16) for m in (0, 30) if h * 100 + m <= 1500]
idx = np.flatnonzero(np.isin(tod, BARS) & (np.asarray(P.a["spy_fo"]) > np.float16(.25)))
idx = idx[P.a["adv20"][idx] >= 95e6]
day = np.asarray(P.day[idx]); dates = P.days[day].astype(str)
up = (P.daytype[day] == "up"); fit = dates <= "2025-12-31"; big = dates == BIG
T = tod[idx]
g = lambda c: np.asarray(P.a[c][idx], np.float64)
F = {c: g(c) for c in ("ret_since950_atr", "or_high_dist_atr", "gap", "range_exp", "rvol_day", "bars_since_hod", "atr_d_pct")}
F["rel_strength"] = g("fromOpen") - g("spy_fo")
m = pd.read_csv(MAP, keep_default_na=False); m = dict(zip(m.symbol, m.sector))
sec = np.array([m.get(s, "unmapped") for s in P.sym_names], object)[P.sym_codes[idx]].astype(str)
tb = np.select([T <= 1100, T <= 1330], ["10:00-11:00", "11:30-13:30"], "14:00-15:00").astype(str)


def paired(x, top, bot, sel, minrow=5):
    s = sel & np.isfinite(x)
    n = lambda k: np.bincount(day[s & k], minlength=P.n_days)
    a, b = n(top), n(bot); ok = (a >= minrow) & (b >= minrow)
    sm = lambda k: np.bincount(day[s & k], x[s & k], minlength=P.n_days)
    d = (sm(top)[ok] / a[ok]) - (sm(bot)[ok] / b[ok])
    if len(d) < 5: return dict(days=len(d), diff=np.nan, t=np.nan)
    so = np.sort(d)
    return dict(days=len(d), diff=d.mean(), t=d.mean() / (d.std(ddof=1) / np.sqrt(len(d))), wo_best=so[:-1].mean(), wo_worst=so[1:].mean(), med=np.median(d))


rows, lev = [], []
def test(f, label, geom, x, top, bot, kind):
    r = dict(factor=f, contrast=label, exit=geom, basis=kind)
    for nm, sel in (("FIT", up & fit), ("VALID", up & ~fit), ("FIT_x0407", up & fit & ~big), ("FITall", fit), ("VALIDall", ~fit)):
        for k, v in paired(x, top, bot, sel).items(): r[f"{nm}_{k}"] = v
    same = np.sign(r["FIT_diff"]) == np.sign(r["VALID_diff"])
    r["PASS_2.8"] = bool(abs(r["FIT_t"]) >= 2.8 and same and abs(r["VALID_t"]) >= 2)
    rows.append(r)


for geom in ("t1s1", "hold"):
    R = P.r(geom, idx); ex = R - P.control(geom, idx)
    def level(f, b, mask):
        r = dict(factor=f, bucket=b, exit=geom)
        ok = mask & np.isfinite(R)
        for nm, sel in (("up", up), ("up_FIT", up & fit), ("up_VALID", up & ~fit), ("up_x0407", up & ~big), ("up_FIT_x0407", up & fit & ~big),
                        ("all", up | True), ("all_FIT", fit), ("all_VALID", ~fit), ("all_x0407", ~big)):
            for k, v in stats(R[ok & sel], day[ok & sel]).items(): r[f"{nm}_{k}"] = v
        r["up_excess"] = np.nanmean(ex[ok & up]); lev.append(r)
    level("ALL", "random short", np.ones(len(idx), bool))
    for f, v in F.items():
        q1, q2 = np.nanquantile(v[fit], [1 / 3, 2 / 3])
        lo, hi = v <= q1, v > q2; mid = (v > q1) & (v <= q2)
        test(f, f"top(>{q2:.3f})-bottom(<={q1:.3f})", geom, ex, hi, lo, "excess")
        for b, k in (("bottom", lo), ("middle", mid), ("top", hi)): level(f, b, k)
        if f == "bars_since_hod": level(f, "NaN", np.isnan(v))
    for f, c, x, kind in (("time", tb, R, "raw R (excess is 0 by construction)"), ("sector", sec, ex, "excess")):
        for b in np.unique(c):
            test(f, f"{b} vs rest", geom, x, c == b, c != b, kind); level(f, b, c == b)
    for t in BARS: level("bar", str(t), T == t)
    for b in np.unique(tb): print(geom, b, "mean excess", np.nanmean(ex[tb == b]))

r, l = pd.DataFrame(rows), pd.DataFrame(lev)
N = len(r); from statistics import NormalDist
bonf = NormalDist().inv_cdf(1 - .025 / N)
r["PASS_bonf_all"] = r["PASS_2.8"] & (r.FIT_t.abs() >= bonf)
r.round(4).to_csv(OUT / "p2b_contrasts.csv", index=False); l.round(4).to_csv(OUT / "p2b_levels.csv", index=False)
json.dump(dict(source="2-year screen", note="Educational only - not financial advice", rows=len(idx), up_rows=int(up.sum()),
     days=len(np.unique(day)), up_days_FIT=len(np.unique(day[up & fit])), up_days_VALID=len(np.unique(day[up & ~fit])), comparisons=N, bonf_t=bonf,
     n_pass=int(r["PASS_2.8"].sum())), open(OUT / "p2b_summary.json", "w"), indent=1)
pd.set_option("display.width", 260, "display.max_columns", 60, "display.max_rows", 300, "display.max_colwidth", 44)
print(open(OUT / "p2b_summary.json").read())
print(r[["factor", "contrast", "exit", "FIT_days", "FIT_diff", "FIT_t", "VALID_days", "VALID_diff", "VALID_t", "FIT_x0407_diff", "FIT_x0407_t", "FITall_t", "VALIDall_t", "PASS_2.8", "PASS_bonf_all"]].round(3).to_string())
print(l[["factor", "bucket", "exit", "up_n", "up_avg", "up_t", "up_wo_best", "up_best_share", "up_FIT_avg", "up_VALID_avg", "up_x0407_avg", "up_excess", "all_n", "all_avg", "all_t", "all_wo_best", "all_best_share", "all_FIT_avg", "all_VALID_avg", "all_x0407_avg"]].round(3).to_string())
