"""A4 / A5 data: SPY + QQQ 1-minute SIP bars (raw) 2020-12-01..2026-12-04 (locked block never requested) and, for every
option-era session (2024-02-01..2024-10-31, 2025-03-03..2026-12-04), real OPRA 1-minute bars for the 0DTE strikes within
+-3% of the 09:50 price and the ATM pair of the 1-7 DTE expiries. Computes per session: straddle values at checkpoints,
ATM IV at checkpoints, and the legs of S1 (long 0DTE straddle), S2 (short 0DTE iron butterfly, wings +-1x straddle),
S3 (short 0DTE iron condor, shorts +-0.6x, wings +-1.2x), entry 09:50 (first bar 09:50-09:52), exit 15:55 (first bar
15:55-15:57; else intrinsic at the 15:55 underlying price, flagged). Read-only GET. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L
OUT = Path(sys.argv[1]); (OUT / "days").mkdir(parents=True, exist_ok=True)
UND = ["SPY", "QQQ"]
fb = OUT / "spyqqq_1m.parquet"
if not fb.exists():
    months = [m for m in pd.period_range("2020-12", "2026-12", freq="M")]
    jobs = []
    for m in months:
        a, b = str(m.start_time.date()), str(min(m.end_time.date(), pd.Timestamp("2026-12-04").date()))
        if b < "2024-11-01" or a > "2025-02-28":
            jobs.append((a, b))
    parts = L.pmap(lambda j: L.stock_bars(UND, j[0], j[1], "1Min", adjustment="raw"), jobs, 8)
    U = pd.concat(parts, ignore_index=True)
    U["date"] = U.t.dt.strftime("%Y-%m-%d"); U["m"] = (U.t.dt.hour * 60 + U.t.dt.minute - 570).astype(int)
    U = U[(U.m >= 0) & (U.m < 390)].drop(columns="t")
    U.to_parquet(fb)
U = pd.read_parquet(fb)
print("stock 1m", len(U), U.date.min(), U.date.max(), flush=True)
CK = [5, 20, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 385]
days = sorted(d for d in U.date.unique() if ("2024-02-01" <= d <= "2024-10-31") or ("2025-03-03" <= d <= "2026-12-04"))
UG = {k: g.set_index("m").c.reindex(range(390)).ffill().bfill().to_numpy() for k, g in U[U.date.isin(days)].groupby(["sym", "date"])}


def one(job):
    n, d = job
    f = OUT / "days" / f"{n}_{d}.json"
    if f.exists() or (n, d) not in UG:
        return
    u = UG[(n, d)]; s = float(u[19])
    dd = pd.Timestamp(d)
    k0 = np.arange(np.floor(s * 0.97), np.ceil(s * 1.03) + 1, 1.0)
    syms = [L.occ(n, dd.date(), c, k) for k in k0 for c in (True, False)]
    katm = round(s)
    wexp = [dd + pd.Timedelta(days=i) for i in range(1, 8)]
    wexp = [e for e in wexp if e.weekday() < 5]
    syms += [L.occ(n, e.date(), c, katm) for e in wexp for c in (True, False)]
    B = L.option_bars(syms, d)
    res = dict(n=n, d=d, s950=s)
    if not len(B):
        json.dump(res, open(f, "w")); return
    A = {}
    for sy, g in B.groupby("sym"):
        v = np.full(390, np.nan); m = g.m.to_numpy(); ok = (m >= 0) & (m < 390)
        v[m[ok]] = g.vw.to_numpy()[ok]; A[sy] = v
    def at(sy, m, w=3):
        v = A.get(sy)
        if v is None: return np.nan
        x = v[m:m + w]; i = np.flatnonzero(~np.isnan(x))
        return float(x[i[0]]) if len(i) else np.nan
    ks0 = sorted({L.parse_occ(sy)["strike"] for sy in A if L.parse_occ(sy)["expiry"] == dd.date()})
    out = {}
    if ks0:
        K = min(ks0, key=lambda k: abs(k - s))
        c0, p0 = L.occ(n, dd.date(), True, K), L.occ(n, dd.date(), False, K)
        out["K0"] = K
        out["strad0"] = [at(c0, m) + at(p0, m) for m in CK]
        out["iv0"] = []
        for m in CK:
            T = L.t_years(d, m + 1, d)
            cv, pv = at(c0, m), at(p0, m)
            ivs = [L.iv(cv, u[m], K, T, True) if cv == cv else np.nan, L.iv(pv, u[m], K, T, False) if pv == pv else np.nan]
            ivs = [x for x in ivs if x is not None and x == x]
            out["iv0"].append(float(np.mean(ivs)) if ivs else np.nan)
        P = at(c0, 20) + at(p0, 20)
        if P == P:
            def near(x): return min(ks0, key=lambda k: abs(k - x))
            legs = {}
            legs["S1"] = [(c0, K, True, +1), (p0, K, False, +1)]
            wc, wp = near(K + P), near(K - P)
            if wc > K and wp < K:
                legs["S2"] = [(c0, K, True, -1), (p0, K, False, -1), (L.occ(n, dd.date(), True, wc), wc, True, +1), (L.occ(n, dd.date(), False, wp), wp, False, +1)]
            sc, sp = near(K + 0.6 * P), near(K - 0.6 * P); lc, lp = near(K + 1.2 * P), near(K - 1.2 * P)
            if lc > sc > K - 1e-9 and lp < sp < K + 1e-9 and sc != lc and sp != lp:
                legs["S3"] = [(L.occ(n, dd.date(), True, sc), sc, True, -1), (L.occ(n, dd.date(), False, sp), sp, False, -1),
                              (L.occ(n, dd.date(), True, lc), lc, True, +1), (L.occ(n, dd.date(), False, lp), lp, False, +1)]
            st = {}
            for nm, lg in legs.items():
                rows = []
                for sy, k, c, sg in lg:
                    e = at(sy, 20); x = at(sy, 385); fbk = 0
                    if x != x:
                        x = max(0.0, (u[385] - k) if c else (k - u[385])); fbk = 1
                    rows.append(dict(sym=sy, K=k, call=c, sgn=sg, ep=e, xp=x, fb=fbk))
                st[nm] = rows
            out["structs"] = st; out["P950"] = P
    # 1-7 DTE ATM straddle (nearest DTE to 3 with data at 09:50)
    best = None
    for e in wexp:
        c, p = L.occ(n, e.date(), True, katm), L.occ(n, e.date(), False, katm)
        if at(c, 20) == at(c, 20) and at(p, 20) == at(p, 20):
            dte = (e - dd).days
            if best is None or abs(dte - 3) < abs(best[0] - 3):
                best = (dte, e, c, p)
    if best:
        dte, e, c, p = best
        out["W"] = dict(dte=dte, K=katm, strad=[at(c, m) + at(p, m) for m in CK], iv=[])
        for m in CK:
            T = L.t_years(d, m + 1, e.date()); cv, pv = at(c, m), at(p, m)
            ivs = [L.iv(cv, u[m], katm, T, True) if cv == cv else np.nan, L.iv(pv, u[m], katm, T, False) if pv == pv else np.nan]
            ivs = [x for x in ivs if x is not None and x == x]
            out["W"]["iv"].append(float(np.mean(ivs)) if ivs else np.nan)
    res.update(out); res["S"] = [float(u[m]) for m in CK]
    json.dump(res, open(f, "w"), default=float)


jobs = [(n, d) for d in days for n in UND]
print("jobs", len(jobs), flush=True)
L.pmap(one, jobs, 16)
print("done", L.STATS, flush=True)
