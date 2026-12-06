"""OPTIONS_HOLD_1206 fetch: for sampled entry days x names, pick 0.30/0.50/0.70-delta calls and puts at 12 expiry targets
at ~10:00, then their prices near 15:55 on trading days 0..4 after entry (+ day-1 ~09:40). Real Alpaca OPRA 1-minute
bars (trade vwap as the mid proxy); BS fallback at entry IV only where an exit bar is missing (flag fb).
Read-only GET on data.alpaca.markets. Locked block never requested (idlib.assert_open in every fetch).
Educational only - not financial advice.   usage: python -I f1_fetch.py <workdir> [stride]"""
import sys, math
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import ndtri
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L, common as C
W = Path(sys.argv[1]); STRIDE = int(sys.argv[2]) if len(sys.argv) > 2 else 4
PARTS = W / "parts"; PARTS.mkdir(parents=True, exist_ok=True)
D = pd.read_parquet(W / "daily.parquet")
CAL = sorted(D[D.sym == "SPY"].date.unique())
D = D.sort_values(["sym", "date"])
D["pc"] = D.groupby(["sym", "seg"]).c.shift(1)
D["tr"] = np.maximum(D.h, D.pc) - np.minimum(D.l, D.pc)
D["trp"] = D.tr / D.c
# ATR% known BEFORE the entry day: mean of the prior 14 true ranges (min 5) within the segment
D["atrp"] = D.groupby(["sym", "seg"]).trp.transform(lambda s: s.shift(1).rolling(14, min_periods=5).mean())
ATRP = D.set_index(["sym", "date"]).atrp.to_dict()
ENTRY = []
for a, b in C.SEGS:
    days = [d for d in CAL if a <= d <= b]
    ENTRY += days[::STRIDE]
IDX = {d: i for i, d in enumerate(CAL)}


def steps(s):
    if s < 25: return [0.5, 1.0]
    if s < 100: return [0.5, 1.0, 2.5]
    if s < 250: return [1.0, 2.5, 5.0]
    if s < 600: return [1.0, 2.5, 5.0]
    return [1.0, 5.0, 10.0]


def kstar(S, T, sig, delta, call, r=0.04):
    d1 = ndtri(delta) if call else -ndtri(delta)
    return S * math.exp(-d1 * sig * math.sqrt(T) + (r + sig * sig / 2) * T)


def one(key):
    n, d = key
    f = PARTS / f"{n}_{d}.parquet"
    if f.exists():
        return
    atrp = ATRP.get((n, d), np.nan)
    i0 = IDX[d]; exd = CAL[i0:i0 + 5]
    if not np.isfinite(atrp) or len(exd) < 5:
        pd.DataFrame().to_parquet(f); return
    try:
        U = L.stock_bars([n], d, exd[-1], "1Min", adjustment="raw")
    except Exception as e:
        print("ubars fail", n, d, e, flush=True); return
    if not len(U):
        pd.DataFrame().to_parquet(f); return
    U["day"] = U.t.dt.strftime("%Y-%m-%d"); U["m"] = ((U.t - U.t.dt.normalize()).dt.total_seconds() // 60).astype(int) - 570
    U = U[(U.m >= 0) & (U.m < 390)]
    UU = {}
    for day, g in U.groupby("day"):
        UU[day] = g.set_index("m").c.reindex(range(390)).ffill().bfill().to_numpy()
    if any(x not in UU for x in exd):
        pd.DataFrame().to_parquet(f); return
    s0 = float(UU[d][29]); dd = pd.Timestamp(d)
    sig = max(0.12, atrp * math.sqrt(252) / 1.3)
    # 1. listed expiries (ATM probe, daily bars over the fetch window)
    cands = [dd + pd.Timedelta(days=int(k)) for k in range(0, 76)]
    cands = [c for c in cands if c.weekday() < 5]
    ks = sorted({round(s0 / st) * st for st in steps(s0)} | {math.floor(s0 / st) * st for st in steps(s0)})
    probe = [L.occ(n, c.date(), True, k) for c in cands for k in ks]
    Dd = L.option_daily(probe, d, exd[-1])
    have = sorted({L.parse_occ(s)["expiry"] for s in Dd.sym})
    pick = {}
    for T, hi in zip(C.DTES, C.DTE_HI):
        c = [e for e in have if T <= (pd.Timestamp(e) - dd).days < hi]
        if c:
            pick[T] = min(c)
    if not pick:
        pd.DataFrame().to_parquet(f); return
    # 2. candidate strikes per expiry spanning |delta| 0.2..0.8 under sigma x [0.6, 1.7]
    syms = set()
    for T, e in pick.items():
        Ty = L.t_years(d, 30, e)
        kl = min(kstar(s0, Ty, sig * m_, 0.8, True) for m_ in (0.6, 1.7)); kh = max(kstar(s0, Ty, sig * m_, 0.2, True) for m_ in (0.6, 1.7))
        kl = min(kl, s0 * 0.995); kh = max(kh, s0 * 1.005)
        pts = np.exp(np.linspace(math.log(kl), math.log(kh), 16))
        for st in steps(s0):
            for k in pts:
                kk = round(round(k / st) * st, 2)
                syms.add(L.occ(n, e, True, kk)); syms.add(L.occ(n, e, False, kk))
    syms = sorted(syms)
    B = L.option_bars(syms, d, "09:45", "10:16")
    if not len(B):
        pd.DataFrame().to_parquet(f); return
    B = B[(B.m >= 15) & (B.m <= 45)].copy()
    B["dist"] = (B.m - 30).abs() + (B.m > 30) * 0.5
    B = B.sort_values("dist").drop_duplicates("sym")
    meta = {s: L.parse_occ(s) for s in B.sym}
    B["K"] = [meta[s]["strike"] for s in B.sym]; B["call"] = [meta[s]["call"] for s in B.sym]; B["ex"] = [meta[s]["expiry"] for s in B.sym]
    B["S"] = [UU[d][m] for m in B.m]
    B["T"] = [L.t_years(d, m + 1, e) for m, e in zip(B.m, B.ex)]
    B["iv"] = L.iv_vec(B.vw.values, B.S.values, B.K.values, B["T"].values, B.call.values)
    B = B[B.iv.notna()].copy()
    from scipy.special import ndtr
    d1 = (np.log(B.S / B.K) + (0.04 + B.iv ** 2 / 2) * B["T"]) / (B.iv * np.sqrt(B["T"]))
    B["ad"] = np.where(B.call, ndtr(d1), 1 - ndtr(d1))
    chosen = []
    for T, e in pick.items():
        for call in (True, False):
            g = B[(B.ex == e) & (B.call == call)]
            for dl in C.DELTAS:
                if not len(g): continue
                gg = g.assign(err=(g.ad - dl).abs()).sort_values(["err", "v"], ascending=[True, False])
                r = gg.iloc[0]
                if r.err <= 0.08:
                    chosen.append(dict(T=T, expiry=str(e), dte=(pd.Timestamp(e) - dd).days, call=call, tgt=dl, sym=r.sym, K=r.K,
                                       delta=round(float(r.ad), 3), iv=float(r.iv), me=int(r.m), ep=float(r.vw), S_e=float(r.S), v_e=int(r.v)))
    if not chosen:
        pd.DataFrame().to_parquet(f); return
    Ch = pd.DataFrame(chosen); cs = sorted(set(Ch.sym))
    # 3. exits: ~15:55 on trading days 0..4 and ~09:40 on day 1
    X = {}
    for k, day in enumerate(exd):
        Bx = L.option_bars(cs, day, "14:30", "16:00")
        if len(Bx):
            Bx = Bx[(Bx.m >= 300) & (Bx.m <= 389)].copy(); Bx["dist"] = (Bx.m - 385).abs()
            X[k] = Bx.sort_values("dist").drop_duplicates("sym").set_index("sym")
        else:
            X[k] = pd.DataFrame()
    Bo = L.option_bars(cs, exd[1], "09:31", "09:51")
    if len(Bo):
        Bo = Bo[(Bo.m >= 1) & (Bo.m <= 20)].copy(); Bo["dist"] = (Bo.m - 10).abs()
        Bo = Bo.sort_values("dist").drop_duplicates("sym").set_index("sym")
    rows = []
    for r in Ch.itertuples(index=False):
        row = r._asdict(); row.update(name=n, date=d, atrp=atrp, wd=dd.weekday())
        for k, day in enumerate(exd):
            row[f"day{k}"] = day
            if day > r.expiry:
                row[f"xp{k}"] = np.nan; row[f"fb{k}"] = -1; row[f"Sx{k}"] = float(UU[day][385]); continue
            xk = X[k]
            if len(xk) and r.sym in xk.index:
                b = xk.loc[r.sym]; row[f"xp{k}"] = float(b.vw); row[f"fb{k}"] = 0; row[f"mx{k}"] = int(b.m); row[f"Sx{k}"] = float(UU[day][int(b.m)])
            else:
                S_ = float(UU[day][385]); row[f"Sx{k}"] = S_; row[f"fb{k}"] = 1
                row[f"xp{k}"] = float(L.bs(S_, r.K, L.t_years(day, 386, r.expiry), r.iv, r.call))
        if r.expiry >= exd[1]:
            if len(Bo) and r.sym in Bo.index:
                b = Bo.loc[r.sym]; row["xo"] = float(b.vw); row["fbo"] = 0; row["So"] = float(UU[exd[1]][int(b.m)])
            else:
                S_ = float(UU[exd[1]][10]); row["So"] = S_; row["fbo"] = 1
                row["xo"] = float(L.bs(S_, r.K, L.t_years(exd[1], 11, r.expiry), r.iv, r.call))
        row["Sc0"] = float(UU[d][385])
        for k, day in enumerate(exd):
            row[f"Sc{k}"] = float(UU[day][385])
        rows.append(row)
    pd.DataFrame(rows).to_parquet(f)


keys = [(n, d) for d in ENTRY for n in C.NAMES]
print("entry days", len(ENTRY), "name-days", len(keys), flush=True)
if "SHARD" in __import__("os").environ:
    si, sn = map(int, __import__("os").environ["SHARD"].split("/"))
    keys = keys[si::sn]
if len(sys.argv) > 3:
    keys = keys[:int(sys.argv[3])]
done = [0]
def wrap(k):
    try:
        one(k)
    except Exception as e:
        print("fail", k, repr(e)[:200], flush=True)
    done[0] += 1
    if done[0] % 200 == 0:
        print("done", done[0], L.STATS, flush=True)
L.pmap(wrap, keys, int(__import__("os").environ.get("WORKERS", "20")))
print("finished", L.STATS, flush=True)
