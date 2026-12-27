"""B16 skeptic 3 (meaning): is the small reversal an artefact, and is the cost bar fair? POST HOC, changes no verdict.
python sk3_meaning.py old|new   env B16_DATA. Educational only - not financial advice."""
import os, sys, pickle
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import score, panel
D = score.D; RES = score.RES; ROOT = Path(__file__).resolve().parents[4]; rg = sys.argv[1]; per = {"old": "MAIN", "new": "RECENT"}[rg]; HZ = score.HZ
e = score.load(rg, per); me = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); A = np.load(D / f"cube_{rg}.npy", mmap_mode="r"); U = np.array([d not in panel.HALF | panel.BAD for d in me["days"]])
def prices(i):
    o, h, l, c, _ = (np.array(x, np.float64)[U] for x in A[i]); p = np.c_[np.full((len(c), 1), np.nan), panel.ffill(c)[:, :-1]]; ty = (h + l + c) / 3
    return np.where(np.isfinite(o), o, p), np.where(np.isfinite(ty), ty, p)
SO, ST = prices(0); i, t, k = (e[c].to_numpy().astype(int) for c in "itk"); b = e.beta.to_numpy(np.float64); s = e.dir.to_numpy(float); order = np.argsort(i, kind="stable"); cut = np.flatnonzero(np.diff(i[order])) + 1
V = {(v, h): np.full(len(e), np.nan) for v in ("typ_in", "typ_both", "late_same_exit") for h in HZ}
for g in np.split(order, cut):
    O, T = prices(i[g[0]]); tt, kk = t[g], k[g]
    for h in HZ:
        x = kk + 1 + h // 5; r = lambda P0, P1, S0, S1, a: s[g] * 1e4 * (P1[tt, x] / P0[tt, a] - 1 - b[g] * (S1[tt, x] / S0[tt, a] - 1))
        V["typ_in", h][g] = r(T, O, ST, SO, kk + 1); V["typ_both", h][g] = r(T, T, ST, ST, kk + 1); V["late_same_exit", h][g] = r(O, O, SO, SO, kk + 2)
        if h == 60: assert np.nanmax(np.abs(r(O, O, SO, SO, kk + 1) - e.h60.to_numpy()[g])) < .1
for h in HZ:
    for a, c in (("open", "h"), ("late", "d"), ("excess", "x"), ("unhedged", "r")): V[a, h] = e[f"{c}{h}"].to_numpy()
ud, dd = np.unique(e.date.to_numpy().astype(str), return_inverse=True); nd = len(ud); ev = e.ev.to_numpy().astype(int); cell = ev * 2 + (s < 0); NC = 34
def day(y, m):
    m = m & np.isfinite(y); q = dd[m] * NC + cell[m]; n = np.bincount(q, minlength=nd * NC).reshape(nd, NC); x = np.bincount(q, y[m], nd * NC).reshape(nd, NC); return np.where(n >= 3, x / np.maximum(n, 1), np.nan), n
def stat(y, n, tot):
    f = np.isfinite(y); z = y[f]; m = z.mean(); q = np.sort(np.sign(m) * z)[::-1]
    return dict(n=int(n.sum()), days=len(z), move=m, day_t=m / (z.std(ddof=1) / len(z) ** .5), event_avg=tot, wo_best=np.sign(m) * q[1:].mean(), best_share=q[0] / q.sum(), pos_days=float((np.sign(m) * z > 0).mean()))
al = np.ones(len(e), bool); gh = e.ghost.to_numpy() > 0; R = []; Dy = {}
def add(tag, v, h, m, cells):
    y = V[v, h]; M, n = day(y, m); w = m & np.isfinite(y); tot = np.bincount(cell[w], y[w], NC) / np.maximum(np.bincount(cell[w], minlength=NC), 1)
    if tag == v: Dy[v, h] = M
    for c in cells:
        if np.isfinite(M[:, c]).sum() >= 10: R.append(dict(period=per, test=tag, ev=c // 2, dir="down" if c % 2 else "up", min=h, **stat(M[:, c], n[:, c], tot[c])))
cells = sorted(set(cell[ev > 0]))
for h in HZ:
    for v in ("open", "late", "late_same_exit", "typ_in", "typ_both", "excess", "unhedged"): add(v, v, h, al, cells)
    add("no_ghost", "open", h, ~gh, cells)
pd.DataFrame(R).round(4).to_csv(RES / f"sk3_variants_{rg}.csv", index=False); print("variant rows", len(R))
R = []; ssr = e.ssr.to_numpy() > 0; pl = e.plunge.to_numpy() > 0; dt = e.date.to_numpy().astype(str); yr = np.array([x[:4] for x in dt])
F = {"all": al, "no_ssr": ~ssr, "no_plunge": ~pl, "only_plunge": pl, "no_ssr_no_plunge_no_ghost": ~ssr & ~pl & ~gh} | {f"y{y}": yr == y for y in np.unique(yr)}
if rg == "new": F["no_apr2025"] = np.array([x[:7] != "2025-04" for x in dt])
for f, m in F.items():
    for h in HZ:
        for v in ("open", "excess"): add(f"{f}|{v}", v, h, m, [11, 21])
o = pd.DataFrame(R); o.round(4).to_csv(RES / f"sk3_slices_{rg}.csv", index=False)
for c, nme in ((21, "E10 DOWN"), (11, "E05 DOWN")):
    m = cell == c; print(nme, "n", m.sum(), "share ssr %.3f plunge %.3f ghost %.3f" % (ssr[m].mean(), pl[m].mean(), gh[m].mean()))
    n = np.bincount(dd[m], minlength=nd); y = Dy["open", 60][:, c]; q = np.argsort(-n); big = np.cumsum(n[q]) <= n.sum() / 2; z = y[q[:big.sum() + 1]]; rest = y[q[big.sum() + 1:]]; print("  half of all events sit on", len(z), "days: move there %.2f, other days %.2f (n days %d)" % (np.nanmean(z), np.nanmean(rest), np.isfinite(rest).sum()))
# pooled: every event-direction equal, one number a day
for v in ("open", "late", "typ_both", "excess", "unhedged"):
    for h in HZ:
        M = Dy[v, h][:, cells]; w = np.nanmean(M, 1); w = w[np.isfinite(w)]; print("pooled 28 cells", v, h, "%.2f bp day t %.2f days %d" % (w.mean(), w.mean() / (w.std(ddof=1) / len(w) ** .5), len(w)))
# measured spreads (live quotes 2026-10-06..12-01, median per name and clock band)
S = pd.read_csv(ROOT / "research/steady_1201/mechanism/spreads_by_symbol.csv").set_index("symbol").reindex(me["sym"]); q5 = S.n.to_numpy() >= 5
sp = np.column_stack([S["med_<1000"].fillna(S.med_bps), S["med_1000-1030"].fillna(S.med_bps), S["med_1030-1500"].fillna(S.med_bps)]); sp[~q5] = np.nan
en = sp[i, np.where(k <= 4, 0, np.where(k < 11, 1, 2))]; ex = sp[i, 2]; e["half2"] = en / 2 + ex / 2; e["full"] = e.half2 + 1.4; e["cent_bp"] = 100 / (e.pf * e.entry_ref); e["lr8"] = e.half2 + 1 + np.maximum(1, e.cent_bp)
C = []
for c in [-1] + cells:
    m = (ev > 0) if c < 0 else cell == c; g = e[m]; f = g.half2.notna(); C.append(dict(period=per, ev=c // 2 if c >= 0 else "all", dir="" if c < 0 else "down" if c % 2 else "up", n=len(g), covered=f.mean(), study_mean=g.cost.mean(), study_median=g.cost.median(), study_mean_covered=g.cost[f].mean(), spread_rt_median=g.half2.median(), spread_rt_mean=g.half2.mean(), spread_rt_p25=g.half2.quantile(.25), spread_rt_p75=g.half2.quantile(.75), spread_plus_1p4_mean=g.full.mean(), spread_plus_lr8_mean=g.lr8.mean(), share_study_above_spread=(g.cost[f] > g.half2[f]).mean()))
c = pd.DataFrame(C).round(3); c.to_csv(RES / f"sk3_cost_{rg}.csv", index=False); pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400); print(c.to_string())
print(o.round(2).to_string())
