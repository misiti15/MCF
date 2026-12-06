"""A1: reprice live MCF trades (10-06..12-04, liquid names, entry 09:50-15:00, same-day exit <= 15:55) as option
structures on real OPRA 1-minute bars. Per name-day: discover expiries traded that day, the strike grid, 1-minute bars;
pick strikes by Black-Scholes delta at each contract's own IV (last bar in the 10 minutes before entry); entry = vwap of
first bar in g..g+2; exit = vwap of first bar in x..x+2 else BS at entry IV (flag fb). Stores raw prices per leg; costs
are applied in a1_score.py. Read-only GET on data.alpaca.markets. Educational only - not financial advice.
usage: python -I a1_price.py <live.parquet> <liquidity_by_name.csv> <outdir>"""
import sys, datetime as dt, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L

live = pd.read_parquet(sys.argv[1]).drop_duplicates("k")
LQ = pd.read_csv(sys.argv[2], index_col=0)
OUT = Path(sys.argv[3]); (OUT / "parts").mkdir(parents=True, exist_ok=True)
liq = set(LQ[LQ.atm_W <= 10].index)
hm = live.entry_time.dt.hour * 60 + live.entry_time.dt.minute
xm = live.exit_time.dt.hour * 60 + live.exit_time.dt.minute
same = live.exit_time.dt.strftime("%Y-%m-%d") == live.date
X = live[(hm >= 590) & (hm <= 900) & same & (xm <= 955) & live.symbol.isin(liq)].copy()
X["g"] = (X.entry_time.dt.hour * 60 + X.entry_time.dt.minute - 570).astype(int)
X["x"] = (X.exit_time.dt.hour * 60 + X.exit_time.dt.minute - 570).astype(int)
X[["k", "strategy", "symbol", "side", "date", "acct", "g", "x", "entry", "exit", "r_lr8", "r_journal", "exit_reason"]].to_parquet(OUT / "trades_in.parquet")
print("trades", len(X), "name-days", X.groupby(["symbol", "date"]).ngroups, flush=True)
TARGETS = {"L50": [(0.5, +1)], "L70": [(0.7, +1)], "DV": [(0.5, +1), (0.3, -1)], "CV": [(0.3, -1), (0.15, +1)]}


def steps(s):
    if s < 25: return [0.5, 1.0]
    if s < 100: return [0.5, 1.0, 2.5]
    if s < 250: return [1.0, 2.5, 5.0]
    if s < 600: return [2.5, 5.0]
    return [5.0, 10.0]


def one(key):
    n, d = key
    f = OUT / "parts" / f"{n}_{d}.parquet"
    if f.exists():
        return
    E = X[(X.symbol == n) & (X.date == d)]
    try:
        U = L.stock_bars([n], d, d, "1Min", adjustment="raw")
    except Exception as e:
        print("ubars fail", n, d, e); return
    if not len(U):
        pd.DataFrame().to_parquet(f); return
    U["m"] = ((U.t - L.et(d, "09:30")).dt.total_seconds() // 60).astype(int)
    u = U[(U.m >= 0) & (U.m < 390)].set_index("m").c.reindex(range(391)).ffill().bfill().to_numpy()
    s0 = float(u[max(int(E.g.min()) - 1, 0)])
    dd = pd.Timestamp(d)
    # 1. expiries traded today
    cands = [dd + pd.Timedelta(days=int(k)) for k in range(0, 31)]
    cands = [c for c in cands if c.weekday() < 5]
    ks = sorted({round(s0 / st) * st for st in steps(s0)})
    probe = [L.occ(n, c.date(), True, k) for c in cands for k in ks] + [L.occ(n, c.date(), False, k) for c in cands for k in ks]
    Dd = L.option_daily(probe, d, d)
    have = sorted({L.parse_occ(s)["expiry"] for s in Dd.sym})
    pick = {}
    for b, (lo, hi, tgt) in {"0D": (0, 0, 0), "W": (1, 7, 3), "M": (14, 28, 21)}.items():
        c = [(abs((pd.Timestamp(e) - dd).days - tgt), e) for e in have if lo <= (pd.Timestamp(e) - dd).days <= hi]
        if c:
            pick[b] = min(c)[1]
    if not pick:
        pd.DataFrame().to_parquet(f); return
    # 2. strike grid (traded today)
    lo_u, hi_u = float(np.nanmin(u)), float(np.nanmax(u))
    syms = []
    for b, e in pick.items():
        w = 0.25 if b == "M" else 0.14
        a, z = lo_u * (1 - w), hi_u * (1 + w)
        grid = sorted({round(k, 2) for st in steps(s0) for k in np.arange(np.floor(a / st) * st, z + st, st)})
        syms += [L.occ(n, e, c, k) for k in grid for c in (True, False)]
    syms = sorted(set(syms))
    Dg = L.option_daily(syms, d, d)
    tr = sorted(set(Dg.sym))
    if not tr:
        pd.DataFrame().to_parquet(f); return
    B = L.option_bars(tr, d)
    if not len(B):
        pd.DataFrame().to_parquet(f); return
    B = B[(B.m >= 0) & (B.m < 390)]
    meta = {s: L.parse_occ(s) for s in tr}
    B["K"] = [meta[s]["strike"] for s in B.sym]; B["call"] = [meta[s]["call"] for s in B.sym]
    B["ex"] = [meta[s]["expiry"] for s in B.sym]
    B["S"] = u[B.m.to_numpy()]
    B["T"] = [L.t_years(d, m + 1, e) for m, e in zip(B.m, B.ex)]
    B["iv"] = L.iv_vec(B.vw.to_numpy(), B.S.to_numpy(), B.K.to_numpy(), B["T"].to_numpy(), B.call.to_numpy())
    G = {}
    for s, gg in B.groupby("sym"):
        a = {c: np.full(391, np.nan) for c in ("vw", "iv", "h", "l", "n")}
        m = gg.m.to_numpy()
        for c in a:
            a[c][m] = gg[c].to_numpy()
        G[s] = a
    bykey = {}
    for s in G:
        mm = meta[s]; bykey.setdefault((mm["expiry"], mm["call"]), []).append(s)

    def last_iv(a, g):
        w = a["iv"][max(g - 10, 0):g]
        ok = np.flatnonzero(~np.isnan(w))
        return w[ok[-1]] if len(ok) else np.nan

    def first_vw(a, lo, hi):
        w = a["vw"][lo:hi + 1]
        ok = np.flatnonzero(~np.isnan(w))
        return w[ok[0]] if len(ok) else np.nan
    rows = []
    for t in E.itertuples(index=False):
        g, x = int(t.g), int(t.x)
        for b, e in pick.items():
            Tg = L.t_years(d, g, e)
            cache = {}
            for call in (True, False):
                cl = []
                for s in bykey.get((e, call), []):
                    iv = last_iv(G[s], g)
                    if np.isnan(iv):
                        continue
                    cl.append((s, meta[s]["strike"], abs(L.bs_delta(u[g - 1], meta[s]["strike"], Tg, iv, call)), iv))
                cache[call] = cl
            for dirn in ("sig", "flip"):
                sd = t.side if dirn == "sig" else -t.side
                for shape, legs in TARGETS.items():
                    call = (sd > 0) if shape != "CV" else (sd < 0)
                    cand = cache[call]
                    if not cand:
                        continue
                    legrows, ok = [], True
                    for tgt, sgn in legs:
                        c = min(cand, key=lambda z: abs(z[2] - tgt))
                        if abs(c[2] - tgt) > 0.12:
                            ok = False; break
                        a = G[c[0]]
                        ep = first_vw(a, g, g + 2)
                        if np.isnan(ep):
                            ok = False; break
                        xp = first_vw(a, x, x + 2); fb = 0
                        if np.isnan(xp):
                            xp = float(L.bs(u[x], c[1], L.t_years(d, x + 1, e), c[3], call)); fb = 1
                        act = float(np.mean(~np.isnan(a["vw"][g:x + 1])))
                        lo_, hi_ = max(g - 30, 0), min(g + 31, 391)
                        msk = a["n"][lo_:hi_] >= 2
                        hlp = float(np.nanmedian(((a["h"][lo_:hi_] - a["l"][lo_:hi_]) / a["vw"][lo_:hi_])[msk]) * 100) if msk.any() else np.nan
                        legrows.append(dict(sym=c[0], K=c[1], delta=round(c[2], 3), iv=round(c[3], 4), sgn=sgn, ep=float(ep), xp=float(xp),
                                            fb=fb, act=round(act, 3), hl=hlp, tgt=tgt))
                    if not ok or (len(legrows) == 2 and legrows[0]["sym"] == legrows[1]["sym"]):
                        continue
                    rows.append(dict(k=t.k, exp_b=b, expiry=str(e), dte=(pd.Timestamp(e) - dd).days, dirn=dirn, shape=shape,
                                     legs=json.dumps(legrows), S_e=float(u[g]), S_x=float(u[x])))
    pd.DataFrame(rows).to_parquet(f)


keys = sorted(X.groupby(["symbol", "date"]).groups)
L.pmap(one, keys, 16)
P = [pd.read_parquet(p) for p in (OUT / "parts").glob("*.parquet")]
R = pd.concat([p for p in P if len(p)], ignore_index=True)
R.to_parquet(OUT / "priced.parquet")
print("priced rows", len(R), "trades", R.k.nunique(), L.STATS, flush=True)
