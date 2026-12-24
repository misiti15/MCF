"""Skeptic 3b (after the fact): does OLD (the Outsider's 159) beat new names beyond luck, and is it survivorship?
Point-in-time size = dollar volume of the last full calendar month before the event (raw monthly bars, v x vwap); "today" = November 2026.
Label: 1-minute event backtest. Educational only - not financial advice. Usage: EG_DATA=<dir> python sk3_luck.py"""
import os, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, net
from score import OLD159, RES
D = os.environ["EG_DATA"]; O = D + "/sk3"; os.makedirs(O, exist_ok=True); G = np.random.default_rng(1224)
A = pd.read_parquet(D + "/trades.parquet"); A = A[A.loud & A.hold & A.exit.notna()].copy(); A["in159"] = A.sym.isin(OLD159); A["y"] = A.day.str[:4]
from s2_intraday import common
if not os.path.exists(O + "/month.parquet"):
    C = pd.concat([pd.read_parquet(D + f"/cand{k}.parquet") for k in ("", "_dead", "_fix")]).drop_duplicates("sym"); sy = sorted(C.sym[[common(e) for _, e in C.iterrows()]]); print("names", len(sy))
    def f(a):
        s, st, en = a; r = net.pages("bars", s, st, en, timeframe="1Month", adjustment="raw"); return [(k, b["t"][:7], b["v"] * b["vw"]) for k, v in r.items() for b in v]
    J = [(sy[i:i + 100], a, b) for i in range(0, len(sy), 100) for a, b in (("2016-01-01T00:00:00Z", "2024-10-31T23:59:59Z"), ("2025-03-01T05:00:00Z", "2026-11-30T23:59:59Z"))]
    with ThreadPoolExecutor(8) as ex: pd.DataFrame([r for q in ex.map(f, J) for r in q], columns=["sym", "m", "dv"]).to_parquet(O + "/month.parquet")
M = pd.read_parquet(O + "/month.parquet"); assert not M.m.between("2024-11", "2025-02").any(); M["rk"] = M.groupby("m").dv.rank(ascending=False); K = M.set_index(["m", "sym"]).rk.to_dict()
pm = lambda d: str(pd.Period(d[:7], "M") - 1)
A["rk0"] = [K.get((pm(d), s)) for d, s in zip(A.day, A.sym)]; A["rkT"] = [K.get(("2026-11", s)) for s in A.sym]; A["rkT"] = A.rkT.fillna(9999); A.to_parquet(O + "/v1_ranked.parquet")
tab = []
def st(nm, x):
    if len(x) < 3: tab.append(dict(name=nm, n=len(x))); return
    d = x.groupby("day")[["R", "net", "gross", "gR"]].mean(); s = x.groupby("day").R.sum(); t = lambda q: q.mean() / q.std() * len(q) ** .5
    tab.append(dict(name=nm, n=len(x), days=len(d), names=x.sym.nunique(), R=d.R.mean(), t=t(d.R), R_wo_best_day=d.R.sort_values()[:-1].mean(), best_share=s.max() / s.sum() if s.sum() > 0 else np.nan, bp=d.net.mean(), gross_bp=d.gross.mean(), cost_bp=x.cost.mean(), pooledR=x.R.mean(), pooled_bp=x.net.mean(), grossR=d.gR.mean(), long_n=(x.side > 0).sum(), long_R=x.R[x.side > 0].mean(), short_R=x.R[x.side < 0].mean()))
L = A[A.day >= "2021"]; o, n = L[L.in159], L[~L.in159]; e = A[A.day < "2021"]
for nm, x in {"OLD 2021+": o, "new 2021+": n, "OLD fit years 2021-24": o[o.day < "2025"], "new 2021-24": n[n.day < "2025"], "OLD 2025-26": o[o.day > "2025"], "new 2025-26": n[n.day > "2025"], "the 159 in 2016-20 (part of N1)": e[e.in159], "other names 2016-20": e[~e.in159],
              "new 2021+ adv>=300M": n[n.adv >= 3e8], "new 2021+ adv>=100M": n[n.adv >= 1e8], "OLD adv<300M": o[o.adv < 3e8], "OLD adv>=300M": o[o.adv >= 3e8]}.items(): st(nm, x)
N = 105                                                    # number of stocks in the 159 list
for lab, X in (("2021+", L), ("2016+", A)):
    a, b = X.rk0 <= N, X.rkT <= N
    for nm, m in {"big at event": a, "big today": b, "big at event & today": a & b, "big at event, not today": a & ~b, "big ONLY today": ~a & b, "neither": ~a & ~b, "rank 106-300 at event": X.rk0.between(N + 1, 300), "rank>300 at event": X.rk0 > 300}.items(): st(f"{lab} {nm} (top {N})", X[m])
    for nm, m in {"in 159, big at event": X.in159 & a, "in 159, NOT big at event": X.in159 & ~a, "not in 159, big at event": ~X.in159 & a, "not in 159, big ONLY today": ~X.in159 & ~a & b, "in 159, big ONLY today": X.in159 & ~a & b}.items(): st(f"{lab} {nm}", X[m])
T = pd.DataFrame(tab).drop_duplicates("name"); T.to_csv(RES + "/sk3_groups.csv", index=False); pd.set_option("display.width", 260, "display.max_columns", 40); print(T.round(3).to_string())
def boot(a, b, col, k=10000):
    dy = pd.Index(sorted(set(a.day) | set(b.day))); f = lambda x: (x.groupby("day")[col].mean().reindex(dy).to_numpy(), x.groupby("day")[col].sum().reindex(dy, fill_value=0).to_numpy(), x.groupby("day").size().reindex(dy, fill_value=0).to_numpy())
    p, q = f(a), f(b); r = np.empty((k, 2))
    for i in range(k): j = G.integers(0, len(dy), len(dy)); r[i] = np.nanmean(p[0][j]) - np.nanmean(q[0][j]), p[1][j].sum() / p[2][j].sum() - q[1][j].sum() / q[2][j].sum()
    d = np.nanmean(p[0]) - np.nanmean(q[0]); d2 = a[col].mean() - b[col].mean(); return dict(daymean_diff=d, t=d / r[:, 0].std(), p_le0=(r[:, 0] <= 0).mean(), lo=np.quantile(r[:, 0], .025), hi=np.quantile(r[:, 0], .975), pooled_diff=d2, pooled_t=d2 / r[:, 1].std(), pooled_p_le0=(r[:, 1] <= 0).mean())
J = {"boot_R_OLD_vs_new_2021+": boot(o, n, "R"), "boot_bp_OLD_vs_new_2021+": boot(o, n, "net"), "boot_R_vs_new_adv300M": boot(o, n[n.adv >= 3e8], "R"), "boot_bp_vs_new_adv300M": boot(o, n[n.adv >= 3e8], "net"), "boot_R_check_2025-26": boot(o[o.day > "2025"], n[n.day > "2025"], "R"), "boot_R_big_at_event_vs_rest": boot(L[L.rk0 <= N], L[~(L.rk0 <= N)], "R"),
     "boot_R_big_today_vs_rest": boot(L[L.rkT <= N], L[~(L.rkT <= N)], "R")}
def sets(tg, pool, bands, lab, k=2000):
    """k random name sets: names in random order, each trade taken while its year x size cell still has room."""
    cell = lambda x: x.y + "_" + np.digitize(x.adv, bands).astype(str); q = cell(tg).value_counts(); pc = cell(pool); av = pc.value_counts(); short = {c: (int(v), int(av.get(c, 0))) for c, v in q.items() if av.get(c, 0) < v}
    P = pool.assign(cell=pc)[pc.isin(q.index)].reset_index(drop=True); nm = P.sym.astype("category").cat.codes.to_numpy(); r = []
    w = P.cell.map(q).to_numpy()
    for _ in range(k):
        x = P.assign(z=G.random(nm.max() + 1)[nm]).sort_values("z"); x = x[x.groupby("cell").cumcount().to_numpy() < w[x.index]]
        r.append((x.groupby("day").R.mean().mean(), x.groupby("day").net.mean().mean(), x.R.mean(), x.net.mean(), x.sym.nunique(), len(x)))
    r = np.array(r); t = (tg.groupby("day").R.mean().mean(), tg.groupby("day").net.mean().mean(), tg.R.mean(), tg.net.mean())
    return dict(label=lab, target=dict(n=len(tg), names=tg.sym.nunique(), days=tg.day.nunique()), set_n=r[:, 5].mean(), set_names=r[:, 4].mean(), short_cells=short, **{c: dict(target=t[i], sets_mean=r[:, i].mean(), sets_sd=r[:, i].std(), p95=np.quantile(r[:, i], .95), share_as_good=(r[:, i] >= t[i]).mean()) for i, c in enumerate(("daymean_R", "daymean_bp", "pooled_R", "pooled_bp"))})
B = [1e8, 3e8, 1e9]; J["sets_2021+"] = sets(o, n, B, "OLD 2021+ vs new, year x adv band"); J["sets_2025-26"] = sets(o[o.day > "2025"], n[n.day > "2025"], B, "OLD 2025-26"); J["sets_2021-24"] = sets(o[o.day < "2025"], n[n.day < "2025"], B, "OLD 2021-24")
u = n.copy(); u["y"] = "all"; v = o.copy(); v["y"] = "all"; J["sets_2021+_adv_only"] = sets(v, u, [1e8, 2e8, 3e8, 5e8, 1e9, 2e9], "adv bands only")
J["rank_OLD"] = dict(at_event_median=o.rk0.median(), today_median=o.rkT.median(), improved=(o.rkT < o.rk0).mean(), big_at_event=(o.rk0 <= N).mean(), new_at_event=n.rk0.median(), new_today=n.rkT.median(), new_improved=(n.rkT < n.rk0).mean())
json.dump(J, open(RES + "/sk3_luck.json", "w"), indent=1, default=float); print(json.dumps(J, indent=1, default=lambda x: round(float(x), 4)))
