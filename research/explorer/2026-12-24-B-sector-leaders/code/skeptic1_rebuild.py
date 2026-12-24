"""SKEPTIC 1: independent rebuild from the raw 5-minute bars (no import of panel.py / lib.py). Day-by-day loops over explicit past slices.
Scores only plan configs. 10-year ETF bars, event-study returns. Educational only - not financial advice."""
import datetime as dt, json, os
import numpy as np, pandas as pd
ROOT = os.environ["B4_DATA"]; RES = os.path.dirname(os.path.abspath(__file__)) + "/../results"
CORE = "XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC".split(); EXT = "SMH XBI KRE IGV GDX XOP ITB XRT IYT IBB OIH KBE".split()
PER = [f"{y}-01" for y in range(2016, 2025)] + ["2025-03", "2026-01"]; CS = (630, 690, 780); HALT = ["2020-03-09", "2020-03-12", "2020-03-16", "2020-03-18"]
def half_day(s):                                   # exchange calendar rule, not volume
    d = dt.date.fromisoformat(s)
    return (d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29) or (d.month == 12 and d.day == 24) or (d.month == 7 and d.day == 3)
dq = {}
def bars(s):
    x = pd.concat([pd.read_parquet(f"{ROOT}/raw/{s}_{p}.parquet") for p in PER if os.path.exists(f"{ROOT}/raw/{s}_{p}.parquet")])
    assert not x.date.between("2024-11-01", "2025-02-28").any()
    dq[s] = dict(dups=int(x.duplicated(["date", "m"]).sum()), bad_ohlc=int(((x.h < x[["o", "c"]].max(axis=1) - 1e-9) | (x.l > x[["o", "c"]].min(axis=1) + 1e-9) | (x.l <= 0)).sum()))
    return x[~x.date.map(half_day)]
B = {s: bars(s) for s in ["SPY"] + CORE + EXT}
days = sorted(B["SPY"].date.unique()); di = {d: i for i, d in enumerate(days)}; N = len(days); DAY = np.array(days)
def cube(x):                                       # day x 78 x (o,h,l,c), NaN where no bar
    a = np.full((N, 78, 4), np.nan); a[x.date.map(di).to_numpy(), ((x.m - 570) // 5).to_numpy()] = x[["o", "h", "l", "c"]].to_numpy(); return a
A = {s: cube(x) for s, x in B.items()}; k = lambda m: (m - 570) // 5
def out_px(a, m):                                  # open at m, else last close before
    p = a[:, k(m), 0].copy()
    for i in np.where(np.isnan(p))[0]:
        q = a[i, :k(m), 3]; q = q[~np.isnan(q)]; p[i] = q[-1] if len(q) else np.nan
    return p
S = A["SPY"]; bs = np.log(S[:, :, 3] / S[:, :, 0]); rows = []
sp = pd.read_csv(f"{RES}/t4_spreads.csv"); SP = {(a, str(b)): max(.01, c) for a, b, c in zip(sp.sym, sp.year, sp.spread_usd)}
yr = [d[:4] for d in days]
def costs(px, s):                                  # LR8: 1 bp in + max(1c, 1 bp) out + spread + SEC/TAF/CAT, bp of price
    q = np.array([SP.get((s, y), np.nan) for y in yr]); sf = (q + .000195 + 2 * .00005) / px * 1e4 + .206
    return 1 + np.where(px < 100, 100 / px, 1.) + sf, sf
ks, ks_sf = {}, {}
for s in CORE + EXT:
    a = A[s]; be = np.log(a[:, :, 3] / a[:, :, 0]); have = ~np.isnan(a[:, :, 3])
    f = [pd.read_parquet(f"{ROOT}/daily/{s}_{t}.parquet").drop_duplicates("date").set_index("date").c for t in ("all", "raw")]; fac = (f[0] / f[1]).reindex(days).ffill().to_numpy()
    hi, lo = [g(np.where(have, a[:, :, j], np.nan), axis=1) if 0 else pd.DataFrame(a[:, :, j]).agg(n, axis=1).to_numpy() for g, j, n in ((np.nanmax, 1, "max"), (np.nanmin, 2, "min"))]
    cl = pd.DataFrame(a[:, :, 3]).ffill(axis=1).iloc[:, -1].to_numpy(); pc = np.r_[np.nan, cl[:-1] * fac[:-1] / fac[1:]]
    for j, d in enumerate(days):
        if d == "2025-03-03" or (s == "XLF" and d == "2016-09-19"): pc[j] = np.nan
    tr = np.fmax(hi - lo, np.fmax(abs(hi - pc), abs(lo - pc))) / cl
    beta = np.full(N, np.nan); cov = beta.copy(); atr = beta.copy()
    for i in range(60, N):
        w = slice(i - 60, i); u, v = bs[w].ravel(), be[w].ravel(); g = ~(np.isnan(u) | np.isnan(v)); cov[i] = have[w].mean(); atr[i] = tr[i - 14:i].mean()
        if g.sum() > 500: u, v = u[g], v[g]; beta[i] = min(2.5, max(.2, ((u - u.mean()) @ (v - v.mean())) / ((u - u.mean()) @ (u - u.mean()))))
    for c in CS:
        li = np.log(a[:, k(c) - 1, 3] / a[:, k(590), 0]); lm = np.log(S[:, k(c) - 1, 3] / S[:, k(590), 0]); z = np.full(N, np.nan)
        for i in range(60, N):
            h = li[i - 60:i] - beta[i] * lm[i - 60:i]; h = h[~np.isnan(h)]
            if len(h) >= 57: z[i] = (li[i] - beta[i] * lm[i]) / np.sqrt((h * h).mean())
        en = c + 5; e, es = a[:, k(en), 0], S[:, k(en), 0]; d = dict(date=DAY, sym=s, c=c, beta=beta, z=z, atr=atr, ok=(~np.isnan(z)) & (cov >= .95), px=e)
        d["cost"], d["sf"] = costs(e, s); x, y = costs(es, "SPY"); d["cost_h"], d["sf_h"] = d["cost"] + beta * x, d["sf"] + beta * y
        for h, m in (("60", en + 60), ("eod", 955)):
            r, rm = out_px(a, m), out_px(S, m)
            for t, p, q in (("", e, es), ("_late", a[:, k(en), 3], S[:, k(en), 3])): d[f"out_{h}{t}"] = 1e4 * (r / p - 1); d[f"hed_{h}{t}"] = 1e4 * ((r / p - 1) - beta * (rm / q - 1))
        rows.append(pd.DataFrame(d))
P = pd.concat(rows, ignore_index=True); P = P[(P.date >= "2016-04-01") & ~P.date.between("2024-11-01", "2025-03-31")]; P["R1"] = 2500 * P.atr
def picks(names):
    e = P[P.ok & P.sym.isin(names)]; e = e[e.groupby(["date", "c"]).z.transform("count") >= 8].sort_values(["date", "c", "z"]); g = e.groupby(["date", "c"])
    a, b = g.tail(1), g.head(1); return {"leader": a[a.z > 0], "laggard": b[b.z < 0]}
K = picks(CORE); per = {"ALL": ("2016", "2027"), "FIT": ("2016", "2022"), "UNSEEN": ("2016", "2021"), "VALID": ("2022", "2024-11"), "TEST": ("2025-04", "2027"), "VALID+TEST": ("2022", "2027")} | {str(y): (str(y), str(y + 1)) for y in range(2016, 2027)}
def nw(x, L=5):
    u = x - x.mean(); n = len(u); return np.sqrt(sum((1 if j == 0 else 2 * (1 - j / (L + 1))) * (u[j:] * u[:n - j]).sum() for j in range(L + 1))) / n
out = {}; tab = []
for t in ("", "_late"):
    j = K["leader"].set_index(["date", "c"]).join(K["laggard"].set_index(["date", "c"]), lsuffix="_a", rsuffix="_b", how="inner")
    q = pd.DataFrame({"m": j[f"hed_eod{t}_a"] - j[f"hed_eod{t}_b"], "K": j.cost_h_a + j.cost_h_b, "Ksf": j.sf_h_a + j.sf_h_b, "R": j[f"hed_eod{t}_a"] / j.R1_a - j[f"hed_eod{t}_b"] / j.R1_b, "KR": j.cost_h_a / j.R1_a + j.cost_h_b / j.R1_b}).dropna().groupby(level=0).mean()
    for n, (a, b) in per.items():
        x = q[(q.index >= a) & (q.index < b)]; s = nw(x.m.to_numpy()); v = np.sort(x.m); tab.append(dict(entry=t or "main", cut=n, days=len(x), m_bp=x.m.mean(), nw_t=x.m.mean() / s, lo95=x.m.mean() - 1.96 * s, hi95=x.m.mean() + 1.96 * s, K_full=x.K.mean(), K_sf=x.Ksf.mean(), m_R=x.R.mean(), K_R=x.KR.mean(), wo_best1=v[:-1].mean(), wo_best2=v[:-2].mean()))
T = pd.DataFrame(tab); T["entry"] = T.entry.replace("_late", "late"); T.round(4).to_csv(f"{RES}/skeptic1_primary.csv", index=False)
o = pd.read_csv(f"{RES}/primary.csv"); o = o[o.part == "gap"]; M = T.merge(o, on=["entry", "cut"], suffixes=("", "_theirs")); out["primary_max_abs_diff"] = {c: round(float((M[c] - M[c + "_theirs"]).abs().max()), 4) for c in ("days", "m_bp", "nw_t", "K_full", "K_sf", "m_R", "K_R", "wo_best2")}
def ser(p, leg, form, hold, dirn, t=""): return ((1 if leg == "leader" else -1) * (1 if dirn == "follow" else -1)) * p[f"{form}_{hold}{t}"]
def st(x): x = x.dropna(); v = np.sort(x); return dict(n=len(x), mean=x.mean(), t=x.mean() / (x.std() / len(x) ** .5), wo1=v[:-1].mean(), wo2=v[:-2].mean(), best_share=v[-1] / v.sum() if v.sum() > 0 else np.nan)
G = []; nm = {630: "10:30", 690: "11:30", 780: "13:00"}
def grid(PK, strengths, forms, holds, tag):
    for c in CS:
        for leg in PK:
            for sg in strengths:
                p = PK[leg]; p = p[(p.c == c) & (p.date < "2022")]; p = p[p.z.abs() >= 2] if sg == "strong" else p; p = p.set_index("date")
                for fo in forms:
                    for ho in holds:
                        for dr in ("follow", "fade"):
                            g = ser(p, leg, fo, ho, dr); s = st(g - p["cost_h" if fo == "hed" else "cost"]); y = g.dropna().groupby(lambda i: i[:4]).size(); G.append(dict(config=f"{nm[c]}|{leg}|{fo}|{sg}|{ho}|{dr}", test=tag, gross=g.mean(), full=s["mean"], full_t=s["t"], n=s["n"], min_year=y.loc["2017":].min(), cell=f"{leg}|{fo}"))
grid(K, ("every", "strong"), ("out", "hed"), ("60", "eod"), "T1"); K2 = picks(CORE + EXT); grid(K2, ("every",), ("hed",), ("eod",), "T3b"); G = pd.DataFrame(G)
G.round(4).to_csv(f"{RES}/skeptic1_grid_fit.csv", index=False); th = pd.read_csv(f"{RES}/t1_grid_fit.csv"); X = G[G.test == "T1"].merge(th, on="config", suffixes=("", "_th"))
out["grid"] = dict(matched=len(X), max_diff_gross_bp=round(float((X.gross - X.gross_bp).abs().max()), 4), max_diff_full_bp=round(float((X.full - X.full_bp).abs().max()), 4), max_diff_t=round(float((X.full_t - X.full_t_th).abs().max()), 4), max_diff_trades=int((X.n - X.trades).abs().max()), best={a: g.sort_values("full_t").iloc[-1][["config", "full", "full_t", "n", "min_year"]].to_dict() for a, g in G.groupby("cell")}, T3b=G[G.test == "T3b"][["config", "full", "full_t"]].round(2).to_dict("records"))
fin = []
for leg, dr in (("laggard", "follow"), ("leader", "fade")):
    p = K[leg]; p = p[(p.c == 780) & (p.z.abs() >= 2)].set_index("date"); g, h = ser(p, leg, "out", "60", dr), ser(p, leg, "hed", "60", dr)
    for nme, s in {"before": g, "spread+fees": g - p.sf, "full": g - p.cost, "full late": ser(p, leg, "out", "60", dr, "_late") - p.cost, "hedged before": h, "hedged full": h - p.cost_h}.items():
        s = s.where(g.notna())
        for n, (a, b) in per.items():
            w = (s.index >= a) & (s.index < b); q, r = st(s[w]), st((s / p.R1)[w]); fin.append(dict(finalist=f"13:00|{leg}|out|strong|60|{dr}", series=nme, cut=n, **q, R=r["mean"], R_t=r["t"], R_wo1=r["wo1"], R_wo2=r["wo2"]))
F = pd.DataFrame(fin); F.round(4).to_csv(f"{RES}/skeptic1_finalists.csv", index=False)
b = pd.read_csv(f"{RES}/finalists_by_period.csv"); b["series"] = b.series.replace({"finalist before cost": "before", "finalist spread+fees only": "spread+fees", "finalist": "full", "finalist late entry": "full late", "hedged twin before cost": "hedged before", "hedged twin full cost": "hedged full"})
Y = F.merge(b, on=["finalist", "series", "cut"]); out["finalists"] = dict(rows=len(Y), max_diff_days=int((Y.n - Y.days).abs().max()), max_diff_bp=round(float((Y["mean"] - Y.mean_bp).abs().max()), 4), max_diff_t=round(float((Y.t - Y.day_t).abs().max()), 4), max_diff_R=round(float((Y.R - Y.mean_R).abs().max()), 5))
# row by row against the shared panel
g = pd.read_parquet(f"{ROOT}/panel_sig.parquet"); q = pd.concat([pd.read_parquet(f"{ROOT}/panel_out{x}.parquet") for x in ("", "_TEST")]).drop(columns="split"); g = g.merge(q, on=["date", "sym", "c"])
J = P.merge(g, on=["date", "sym", "c"], suffixes=("", "_p")); mx = lambda x: round(float(np.nanmax(np.abs(x))), 8); W = {}
W["rows_mine_theirs_joined"] = [len(P), int((g.c.isin(CS) & (g.group != "IDX")).sum()), len(J)]
for c in ("beta", "z", "px", "atr"): W[c + "_max_diff"] = mx(J[c] - J[c + "_p"]); W[c + "_nan_mismatch"] = int((J[c].isna() != J[c + "_p"].isna()).sum())
W["atr_ratio_1_99_pct"] = (J.atr / J.atr_p).quantile([.01, .99]).round(4).tolist(); W["eligible_mismatch"] = int((J.ok != J.elig).sum())
for h in ("60", "eod"):
    for t, e in (("", "e"), ("_late", "late")): W[f"ret_{h}{t}_max_diff_bp"] = mx(J[f"out_{h}{t}"] - 1e4 * J[f"f_{e}_{h}"]); W[f"hed_{h}{t}_max_diff_bp"] = mx(J[f"hed_{h}{t}"] - 1e4 * (J[f"f_{e}_{h}"] - J.beta_p * J[f"m_{e}_{h}"]))
e = J[J.elig & J.sym.isin(CORE)]; h = e.groupby(["date", "c"]).z_p
for leg, ix in (("leader", h.idxmax()), ("laggard", h.idxmin())):
    t = e.loc[ix].set_index(["date", "c"]).sym; m = K[leg].set_index(["date", "c"]).sym; W[f"same_{leg}"] = round(float((m == t.reindex(m.index)).mean()), 5)
out["panel"] = W
# data hunt
out["dq"] = dict(days=N, half_days_dropped=len({d for d in pd.read_parquet(f"{ROOT}/raw/SPY_2025-03.parquet").date if half_day(d)}), dups=sum(v["dups"] for v in dq.values()), bad_ohlc=sum(v["bad_ohlc"] for v in dq.values()), spy_missing_bars=int(np.isnan(S[:, :, 3]).sum()), first_last=[P.date.min(), P.date.max()], dates_near_block=[max(d for d in days if d < "2025"), min(d for d in days if d > "2024-11")])
jmp = []
for s in CORE + ["SPY"]:
    a = A[s]; r = abs(np.log(a[:, 1:, 0] / a[:, :-1, 3])); i, m = np.where(r > .01); jmp += [(s, days[x], 575 + 5 * int(y), round(float(r[x, y]) * 1e4)) for x, y in zip(i, m)]
out["dq"]["core_open_vs_prev_close_gt_1pct"] = dict(n=len(jmp), non_2020=[j for j in jmp if j[1][:4] != "2020"][:15])
pc = {s: np.r_[np.nan, A[s][1:, 0, 0] / A[s][:-1, 77, 3]] for s in CORE}; out["dq"]["overnight_gt_20pct"] = [(s, days[i], round(float(v[i]), 3)) for s, v in pc.items() for i in np.where(abs(v - 1) > .2)[0]]
# clock check, close check, ATR gaps, and a plain re-run of T5 (0.5 x ATR stop, 15:55 exit, before costs)
ck = {}
for s in ["SPY"] + CORE:                            # 09:30 bar open vs the official daily open (raw), winter and summer apart: a clock error would show
    v = pd.read_parquet(f"{ROOT}/daily/{s}_raw.parquet").drop_duplicates("date").set_index("date").o.reindex(days).to_numpy(); e = 1e4 * abs(A[s][:, 0, 0] / v - 1); mo = np.array([d[5:7] for d in days]); wi = np.isin(mo, ["12", "01", "02"]); ck[s] = [round(float(np.nanquantile(e[q], .9)), 1) for q in (wi, ~wi)]
out["clock_open_vs_daily_open_bp_p90_winter_rest"] = ck
D = (J.assign(d=(J.atr / J.atr_p - 1)).loc[J.sym.isin(CORE) & (J.c == 780)]); D = D.reindex(D.d.abs().sort_values(ascending=False).index); out["atr_gap_core"] = dict(worst=D[["sym", "date", "atr", "atr_p"]].head(6).round(5).to_dict("records"), share_over_2pct=round(float((D.d.abs() > .02).mean()), 4), split_week=D[(D.date >= "2025-12-08") & (D.date <= "2025-12-12") & D.sym.isin(["XLK", "XLE", "XLY", "XLU", "XLB"])].d.abs().max())
t5 = []
for leg, dr in (("laggard", "follow"), ("leader", "fade")):
    p = K[leg]; p = p[(p.c == 780) & (p.z.abs() >= 2) & p.px.notna()]
    for r in p.itertuples():
        a = A[r.sym][di[r.date]]; q = a[:k(780), 3]; ref = q[~np.isnan(q)][-1]; one = .5 * r.atr * ref; stop = r.px + one; ex = np.nan
        for b in range(k(785), k(955)):
            if a[b, 1] >= stop: ex = max(stop, a[b, 0]); break
        else: ex = out_px(A[r.sym][[di[r.date]]], 955)[0]
        t5.append((f"13:00|{leg}|out|strong|60|{dr}", r.date, (r.px - ex) / one))
t5 = pd.DataFrame(t5, columns=["finalist", "date", "R"]); o5 = pd.read_csv(f"{RES}/t5_backtester.csv"); o5 = o5[o5.form == "outright"]
out["t5_before_R"] = {f"{f}|{n}": dict(mine=round(float(g[(g.date >= per[n][0]) & (g.date < per[n][1])].R.mean()), 4), theirs=float(o5[(o5.finalist == f) & (o5.period == n)].before_R.iloc[0])) for f, g in t5.groupby("finalist") for n in ("FIT", "UNSEEN", "VALID", "TEST")}
# without the 4 halt days; years positive; grid counts
v = F[(F.series == "full") & F.cut.str.isdigit()]; out["years_positive"] = v.groupby("finalist")["mean"].apply(lambda x: int((x > 0).sum())).to_dict(); out["grid"]["n_full_gt0"] = int((G[G.test == "T1"].full > 0).sum()); out["grid"]["hedged_full_gt0"] = int((G[(G.test == "T1") & G.config.str.contains("hed")].full > 0).sum())
json.dump(out, open(f"{RES}/skeptic1_checks.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)); print(json.dumps(out, indent=0, default=str)); print(T[T.cut.isin(list(per)[:6])].round(3).to_string()); print(F[F.cut.isin(list(per)[:6])].round(3).to_string())
