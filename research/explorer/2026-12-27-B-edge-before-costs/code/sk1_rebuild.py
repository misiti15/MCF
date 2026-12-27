"""B16 skeptic 1: independent rebuild of E01 E05 E09 E10 E15 from the raw 5-minute parquet files, written from PREREG.md.
Walks each session bar by bar (numba), so nothing later than the decision bar is ever in reach.
python sk1_rebuild.py old|new start stop  -> <TMP>/sk1/{rg}_{start}.pkl .  Educational only - not financial advice."""
import os, pickle, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
DATA = Path(os.environ["B16_DATA"]); TMP = Path(os.environ["B16_TMP"]) / "sk1"; TMP.mkdir(exist_ok=True)
REPO = Path(__file__).resolve().parents[4]
SHORT_DAYS = ["2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]
DROPPED = ["2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"]
HOR = (3, 6, 12, 24)
MINP = 60                                         # my own rule in the first pass: a session counts for beta only with 60+ paired bars; sk1_thin.py lowers it to 1

def read(sym, rg):
    p = DATA / f"5Min_{rg}" / f"{sym.replace('/', '_')}.parquet"
    if not p.exists(): return None
    d = pd.read_parquet(p); ny = d["ts"].dt.tz_convert("America/New_York")
    d["date"] = ny.dt.strftime("%Y-%m-%d"); d["m"] = ny.dt.hour * 60 + ny.dt.minute
    assert not d["date"].between("2024-11-01", "2025-02-28").any()
    d = d[(d.m >= 570) & (d.m < 960) & (d.date <= "2026-12-23")]
    d = d[~(d.date.isin(SHORT_DAYS) & (d.m >= 780))]
    return d.drop_duplicates(["date", "m"])

def grid(d, sessions):
    """day x 78 tables of real prints (nan where no bar)"""
    out = {}
    for c in ("open", "high", "low", "close", "volume"):
        out[c] = d.pivot(index="date", columns="m", values=c).reindex(index=sessions, columns=range(570, 960, 5)).to_numpy(np.float64)
    return out

def dailies(d, sessions):
    g = d.sort_values(["date", "m"]).assign(dol=lambda x: x.close.astype(float) * x.volume).groupby("date")
    z = pd.DataFrame(dict(hi=g.high.max(), lo=g.low.min(), cl=g.close.last(), dol=g.dol.sum()), dtype=float).reindex(sessions)
    z["op"] = d[d.m == 570].set_index("date").open.astype(float).reindex(sessions)
    z["yc"] = z.cl.ffill().shift(1)
    z["jump"] = (z.op / z.yc - 1).abs()
    tr = np.maximum(z.hi, z.yc) - np.minimum(z.lo, z.yc)
    tr[z.jump > .40] = np.nan                       # corporate-action sized jumps are not true ranges
    z["atr"] = tr.rolling(20).mean().shift(1); z["adv"] = z.dol.rolling(20).mean().shift(1)
    return z

def past_mean(M, w=60, need=50):
    return pd.DataFrame(M).rolling(w, min_periods=need).mean().shift(1).to_numpy()

@njit(cache=True)
def walk(O, H, L, C, V, okday, yc, atr, size15, resid, out):
    """out[event, dir, day] = decision bar of the first time (counted from 09:30), -1 if never. events 0..4 = E01 E05 E09 E10 E15"""
    for t in range(O.shape[0]):
        if not okday[t]: continue
        orh = -1e18; orl = 1e18; pv = 0.; vol = 0.; nb = 0; na = 0
        for b in range(78):
            if np.isnan(C[t, b]): 
                continue
            c = C[t, b]
            if b < 4: orh = max(orh, H[t, b]); orl = min(orl, L[t, b])
            pv += (H[t, b] + L[t, b] + c) / 3 * V[t, b]; vol += V[t, b]; vw = pv / vol if vol > 0 else c
            hit = [False] * 10
            if b >= 4: hit[0] = c > orh; hit[1] = c < orl
            hit[2] = c >= yc[t] + atr[t]; hit[3] = c <= yc[t] - atr[t]
            hit[4] = c > vw and nb >= 12; hit[5] = c < vw and na >= 12
            hit[6] = c - vw >= .75 * atr[t]; hit[7] = vw - c >= .75 * atr[t]
            if b >= 4 and size15[t, b] > 0: hit[8] = resid[t, b] >= 2 * size15[t, b]; hit[9] = resid[t, b] <= -2 * size15[t, b]
            for j in range(10):
                if hit[j] and out[j // 2, j % 2, t] < 0: out[j // 2, j % 2, t] = b
            nb = nb + 1 if c < vw else 0; na = na + 1 if c > vw else 0

def facts(d, sessions, spyg, fac, usable):
    z = dailies(d, sessions); G = grid(d, sessions); O, C = G["open"], G["close"]
    z["raw"] = z.yc * fac.reindex(sessions).shift(1).to_numpy()
    # beta: slope of 5-minute returns on SPY's, bars both printed (first bar = open to close), usable sessions only
    def ret(o, c): return c / np.concatenate([o[:, :1], c[:, :-1]], 1) - 1
    u = usable
    O, C, z = O[u], C[u], z[u]; G = {k: x[u] for k, x in G.items()}; S = {k: x[u] for k, x in spyg.items()}
    x, y = ret(S["open"], S["close"]), ret(O, C); good = np.isfinite(O[:, 0]) & (z.jump.to_numpy() <= .40); y[~good] = np.nan
    both = np.isfinite(x) & np.isfinite(y); has = both.sum(1) >= MINP
    q = lambda M: pd.Series(np.where(has, np.where(both, M, 0).sum(1), np.nan)).rolling(60, min_periods=50).sum().shift(1).to_numpy()
    n, sx, sy, sxy, sxx = q(np.ones_like(x)), q(x), q(y), q(x * y), q(x * x)
    beta = np.clip((sxy - sx * sy / n) / (sxx - sx * sx / n), .2, 2.5)
    own = C / O[:, 4:5] - 1; mk = S["close"] / S["open"][:, 4:5] - 1; resid = own - beta[:, None] * mk; resid[:, :4] = np.nan
    r2 = resid ** 2; r2[~good] = np.nan
    size = np.sqrt(past_mean(r2))
    # sessions before beta exists have no residual; use today's beta there would need 120 sessions of history, so fall back to today's beta for the sizes
    ra2, ram, rm2 = past_mean(np.where(good[:, None], own ** 2, np.nan)), past_mean(np.where(good[:, None], own * mk, np.nan)), past_mean(np.where(good[:, None] & np.isfinite(own), mk ** 2, np.nan))
    alt = np.sqrt(ra2 - 2 * beta[:, None] * ram + beta[:, None] ** 2 * rm2); size = np.where(np.isfinite(size), size, alt)
    pct = z.atr / z.yc
    ok = ((z.raw >= 5) & (z.adv >= 50e6) & pct.between(.015, .12) & z.op.notna() & (z.jump <= .40)).to_numpy() & np.isfinite(O[:, 4]) & np.isfinite(beta)
    return G, S, z, beta, resid, size, ok, pct.to_numpy()

def fwd(O, M, beta, late=0):
    """hedged forward move (bp) from the open of bar k+1; exact bars only, no print = nan"""
    H = np.full((4, len(beta), 78), np.nan)
    for j, h in enumerate(HOR):
        e = np.arange(1 + late, 78 - h); H[j][:, e - 1 - late] = 1e4 * ((O[:, e + h] / O[:, e] - 1) - beta[:, None] * (M[:, e + h] / M[:, e] - 1))
    return H

def context(rg):
    spy = read("SPY", rg); sessions = sorted(spy.date.unique()); usable = np.array([s not in SHORT_DAYS + DROPPED for s in sessions])
    f = pd.read_parquet(DATA / "factor.parquet"); return sessions, usable, grid(spy, sessions), f

def stock_list():
    k = pd.read_csv(REPO / "research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv", keep_default_na=False)
    return sorted(k[(k.kind == "STOCK") & (k.etb.astype(str) == "True") & (k.symbol != "SPY")].symbol)

def one(sym, d, ctx):
    sessions, usable, spyg, f = ctx; fac = f[f.symbol == sym].set_index("date").f
    G, S, z, beta, resid, size, ok, pct = facts(d, sessions, spyg, fac, usable)
    first = np.full((5, 2, len(ok)), -1, np.int64); walk(G["open"], G["high"], G["low"], G["close"], np.nan_to_num(G["volume"]), ok, z.yc.to_numpy(), z.atr.to_numpy(), size, resid, first)
    e, dr, t = np.nonzero((first >= 4) & (first <= 51)); k = first[e, dr, t]
    ev = pd.DataFrame(dict(symbol=sym, ev=np.array([1, 5, 9, 10, 15])[e], dir=np.where(dr == 0, 1, -1), date=z.index.to_numpy()[t], k=k, beta=beta[t], atr=z.atr.to_numpy()[t], yc=z.yc.to_numpy()[t], close=G["close"][t, k]))
    raw_now = ev.close * (z.raw / z.yc).to_numpy()[t]; gap = z.jump.to_numpy()[t]
    ev["cost"] = np.where(gap >= .2, 3, 1) * ((np.where(k < 11, 1.4, 1) + 1) * (100 / raw_now + 1) + 1.4)
    A, B = fwd(G["open"], S["open"], beta), fwd(G["open"], S["open"], beta, 1)
    for j, h in enumerate(HOR): ev[f"h{h*5}"] = A[j, t, k]; ev[f"d{h*5}"] = B[j, t, k]
    return ev, ok, pct, A[:, :, 4:52], z.index.to_numpy()

if __name__ == "__main__":
    rg, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); ctx = context(rg); evs, oks = [], {}
    for s in stock_list()[a:b]:
        d = read(s, rg)
        if d is None or d.empty: continue
        ev, ok, pct, A, days = one(s, d, ctx); evs.append(ev); oks[s] = (np.flatnonzero(ok), pct[ok], A[:, ok].astype(np.float32))
    pickle.dump((pd.concat(evs), oks, days), open(TMP / f"{rg}_{a}.pkl", "wb")); print(rg, a, b, len(oks), "symbols", sum(map(len, evs)), "events", round(time.time() - t0), "s")
