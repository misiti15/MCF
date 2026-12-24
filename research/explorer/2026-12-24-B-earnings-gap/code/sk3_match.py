"""Skeptic 3a (after the fact): rebuild the Outsider's s51 on its own terms (159 symbols incl. ETFs, adjustment=all, prior 15:59 close, own calendar, own cost formula),
then match trade by trade with this study's OLD block. Label: 1-minute event backtest. Educational only - not financial advice.
Usage: EG_DATA=<dir> python sk3_match.py"""
import os, re, sys, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, net
from score import walk, OLD159, RES
D = os.environ["EG_DATA"]; O = D + "/sk3"; os.makedirs(O, exist_ok=True)
x = open(os.path.dirname(os.path.abspath(__file__)) + "/../../../outsider_1222/code/engine.py").read()
g = {}; exec(re.search(r'HIVOL = .*?(?=\nclass Panel)', x, re.S).group(0), g); HV, LI, ETFS = g["HIVOL"], g["LEVINV"], g["ETFS"]
SY = sorted(OLD159 - {"FB", "GOOG"})
def q15(a):
    s, st, en = a; r = net.pages("bars", [s], st + "T00:00:00Z", en + "T23:59:59Z", timeframe="15Min", adjustment="all").get(s, [])
    if not r: return None
    d = pd.DataFrame(r); t = pd.to_datetime(d.t).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute; d["day"] = t.dt.strftime("%Y-%m-%d"); d["m"] = m
    d = d[(m >= 570) & (m < 960)]; b = d[d.m == 570].set_index("day"); return pd.DataFrame(dict(o=b.o, v15=b.v)).join(d.groupby("day").agg(dc=("c", "last"), dv=("v", "sum")), how="outer").assign(sym=s).reset_index()
if not os.path.exists(O + "/b15.parquet"):
    J = [(s, a, b) for s in SY for a, b in [("2021-01-01", "2021-12-31"), ("2022-01-01", "2022-12-31"), ("2023-01-01", "2023-12-31"), ("2024-01-01", "2024-10-31"), ("2025-03-01", "2025-12-31"), ("2026-01-01", "2026-12-22")]]
    with ThreadPoolExecutor(16) as ex: pd.concat([r for r in ex.map(q15, J) if r is not None]).to_parquet(O + "/b15.parquet")
b = pd.read_parquet(O + "/b15.parquet"); c = pd.read_parquet(D + "/cal.parquet")
days = [d for d in c.date[c.close == "16:00"] if ("2021-01-04" <= d <= "2024-10-31") or ("2025-03-03" <= d <= "2026-12-21")]; ix = pd.Index(days)
W = {k: b.pivot(index="day", columns="sym", values=k).reindex(ix) for k in ("o", "v15", "dc", "dv")}; tr = W["o"].notna()
pc = W["dc"].shift(1); i0 = days.index("2025-03-03"); pc.iloc[i0] = np.nan; full = tr.rolling(20).sum().shift(1) == 20
gap = W["o"] / pc - 1; adv = W["dv"].fillna(0).rolling(20).mean().shift(1); rv = (W["v15"] / W["v15"].rolling(20).mean().shift(1)).where(full); ok = (pc >= 5) & (adv * pc >= 20e6) & full & tr
k = ok & (gap.abs() >= .05) & (rv >= 5); C = k.stack(); C = C[C].index.to_frame(index=False); C.columns = ["day", "sym"]
C["gap"] = [gap.at[d, s] for d, s in zip(C.day, C.sym)]; C["rv"] = [rv.at[d, s] for d, s in zip(C.day, C.sym)]; print("events", len(C))
def m1(a):
    d, s = a; off = pd.Timestamp(d + " 09:30", tz="America/New_York").tz_convert("UTC"); f = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ"); r = net.pages("bars", [s], f(off), f(off + pd.Timedelta(minutes=389)), timeframe="1Min", adjustment="all").get(s, [])
    z = {k: np.full((1, 390), np.nan) for k in "ohlc"}; z["v"] = np.zeros((1, 390))
    for q in r:
        m = int((pd.Timestamp(q["t"]) - off).total_seconds() // 60)
        for k in "ohlcv": z[k][0, m] = q[k]
    return z
if not os.path.exists(O + "/s51.parquet"):
    with ThreadPoolExecutor(16) as ex: Z = list(ex.map(m1, zip(C.day, C.sym)))
    out = []
    for e, z in zip(C.itertuples(), Z):
        sd = int(np.sign(e.gap)); c30 = pd.Series(z["c"][0]).ffill().iloc[29]; hi, lo = np.nanmax(z["h"][0, :15]), np.nanmin(z["l"][0, :15])
        if not ((c30 > hi) if sd > 0 else (c30 < lo)): continue
        st = np.nanmin(z["l"][0, :30]) if sd > 0 else np.nanmax(z["h"][0, :30]); ep, xp, t, kd = walk(z, 0, sd, st)
        if xp is None: continue
        hs = max(.005 / ep, .5e-4) * 1e4 * (2 if e.sym in HV else 1); co = 2 * (1 + hs) + .25 + (kd == "stop") + ((5 if e.sym in HV | LI else 2) if sd < 0 else 0); gr = sd * (xp / ep - 1) * 1e4
        out.append(dict(day=e.day, sym=e.sym, side=sd, gap=e.gap, rv=e.rv, kind=kd, gross=gr, net=gr - co, R=(gr - co) / max(abs(ep - st) / ep * 1e4, 5), etf=e.sym in ETFS))
    T = pd.DataFrame(out); T.to_parquet(O + "/s51.parquet"); T.to_csv(RES + "/sk3_s51_rebuild.csv", index=False)
T = pd.read_parquet(O + "/s51.parquet")
def s(x, n="net", r="R"):
    d = x.groupby("day")[[n, r]].mean(); D_ = x.groupby("day")[[n, r]].sum(); t = lambda q: q.mean() / q.std() * len(q) ** .5; b_ = D_[n].idxmax(); w = x[x.day != b_]
    return dict(n=len(x), days=len(d), pooled_bp=x[n].mean(), pooled_R=x[r].mean(), daymean_bp=d[n].mean(), daymean_R=d[r].mean(), t_bp=t(d[n]), t_R=t(d[r]), bp_wo_best=w[n].mean(), R_wo_best=w[r].mean(), best=b_, best_share_bp=D_[n].max() / D_[n].sum(), best_share_R=D_[r].max() / D_[r].sum())
P = lambda n, x, *a: print(n, {k: round(v, 3) if isinstance(v, float) else v for k, v in s(x, *a).items()})
P("rebuild fit", T[T.day < "2025"]); P("rebuild check", T[T.day > "2025"])
A = pd.read_parquet(D + "/trades.parquet"); A = A[A.old & A.loud & A.hold & A.exit.notna()]
M = T.merge(A[["day", "sym", "side", "rv15", "gap", "gross", "cost", "net", "onet", "R", "oR", "kind"]], on=["day", "sym", "side"], how="outer", suffixes=("", "_our"), indicator="mg")
S = pd.read_parquet(D + "/signals.parquet").set_index(["day", "sym"])
for nm, m in (("fit", M.day < "2025"), ("check", M.day > "2025")):
    x = M[m]; print(nm, x.mg.value_counts().to_dict()); y = x[x.mg == "both"]; print("  matched: theirs gross/net/R", y[["gross", "net", "R"]].mean().round(3).to_dict(), "ours", y[["gross_our", "net_our", "R_our", "onet", "oR"]].mean().round(3).to_dict())
    for r in x[x.mg != "both"].itertuples():
        q = S.loc[(r.day, r.sym)] if (r.day, r.sym) in S.index else None
        if isinstance(q, pd.DataFrame): q = q.iloc[0]
        print("  ", r.mg, r.day, r.sym, r.side, "their gap/rv", round(gap.at[r.day, r.sym], 4) if r.day in gap.index else "no day", round(rv.at[r.day, r.sym], 2) if r.day in gap.index else "", "net", r.net if r.mg == "left_only" else r.net_our, "| our signal row:", None if q is None else dict(gap=round(q.gap, 4), rv=round(q.rv15, 2), hold=bool(q.hold), adj=bool(q.adj)))
print("dup days in check:", T[(T.day > "2025") & T.duplicated("day", keep=False)][["day", "sym", "gap", "rv", "net", "R"]].round(3).to_string())
