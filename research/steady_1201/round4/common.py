"""STEADY_1201 ROUND 4 shared helpers: costs (LIVE-L, LIVE-P = LIVE-L with the passive-entry adjustment, LR8 + quoted
spread), the balanced daily-rank book, the random control and the pass-bar statistics.

LIVE-P (passive-entry adjustment, documented): LIVE-L's cost includes the live entry slippage, measured as
side x (fill - decision-bar close) + the LR8 1 bp cushion (research/primshorts_1126/calib_live.py, ent_ps). A passive
limit placed AT the decision-bar close and counted as filled only when a later bar trades through it by >= 1 tick
fills at the limit, i.e. with zero slippage versus that reference. LIVE-P therefore removes the measured entry
slippage (live validation, by stop-width bucket: 2.83 / 5.22 / 8.06 / 9.06 bps at median widths 39 / 73 / 137 / 280
bps; linear interpolation, flat outside) minus the 1 bp cushion, which stays, and only 75 % of that (a 25 % haircut for
queue position, partial fills and the limit sitting at the last trade rather than the bid/offer). Exit costs and the
volatility-scaled b term are unchanged. Adverse selection is not in the cost: it is in the simulated fills (only
bars that trade through the limit fill; the rest are no-trades).
Educational only - not financial advice."""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CELLS = json.load(open(ROOT / "research/primshorts_1126/cells_live.json"))
PB = [5, 10, 20, 50, 100, 1e12]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]
SPR = pd.read_csv(ROOT / "research/steady_1201/mechanism/spreads_by_symbol.csv").set_index("symbol").med_bps
ENT_W = np.array([39.2, 72.9, 136.5, 279.6]); ENT_BPS = np.array([2.83, 5.22, 8.06, 9.06])
LOCK = ("2024-11-01", "2025-02-28")


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def livel(price, w_bps, kind):
    """LIVE-L cost in R; kind 1 = stop, 0 = market."""
    price = np.asarray(price, float); w = np.asarray(w_bps, float); kind = np.asarray(kind)
    pbi = np.clip(np.searchsorted(PB, price, side="right") - 1, 0, 4)
    a = np.zeros(len(price)); b = np.zeros(len(price))
    for kc, kn in ((1, "stop"), (0, "market")):
        for i, pl in enumerate(PBL):
            ab = CELLS.get(f"{pl}|{kn}", CELLS[f"*|{kn}"])
            m = (kind == kc) & (pbi == i)
            a[m], b[m] = ab[0], ab[1]
    return a / w + b


def passive_credit(w_bps):
    e = np.interp(np.asarray(w_bps, float), ENT_W, ENT_BPS)
    return 0.75 * np.maximum(e - 1.0, 0.0) / np.asarray(w_bps, float)


def livep(price, w_bps, kind):
    return livel(price, w_bps, kind) - passive_credit(w_bps)


def lr8s(sym, price, w_bps, kind, side, passive):
    """LR8 (2026 fee rates) + half the median quoted spread at each market-taking side (none at a passive entry), in R.
    Shorts carry the 1.2 bp research borrow."""
    p = np.asarray(price, float); w = np.asarray(w_bps, float); kind = np.asarray(kind); side = np.asarray(side)
    spr = pd.Series(np.asarray(sym)).map(SPR).fillna(10.0).to_numpy()
    ent = 1.0 + (0.0 if passive else 0.5) * spr
    ex = np.where(kind == 1, np.maximum(0.02 / p * 1e4, 4.0), np.maximum(0.01 / p * 1e4, 1.0)) + 0.5 * spr
    fees = 0.206 + (0.000195 + 0.0001) / p * 1e4
    borrow = np.where(side < 0, 1.2, 0.0)
    return (ent + ex + fees + borrow) / w


def trade_table(df, mode, stop, side):
    """per-row gross / kind / net for one side ('L' or 'S'), stop tag ('05','10'), entry mode ('P' or 'M')."""
    tag = f"{side}{stop}"
    g = df[f"g{mode}_{tag}"].to_numpy(float); k = df[f"k{mode}_{tag}"].to_numpy()
    w = float(stop) / 10 * df.atr_pct.to_numpy(float) * 100        # stop width in bps
    sgn = 1 if side == "L" else -1
    cL = (livep if mode == "P" else livel)(df.price.to_numpy(float), w, k)
    cS = lr8s(df.sym.astype(str).to_numpy(), df.price.to_numpy(float), w, k, np.full(len(df), sgn), mode == "P")
    pc = livep(df.price.to_numpy(float), w, np.zeros(len(df))) if mode == "P" else livel(df.price.to_numpy(float), w, np.zeros(len(df)))
    return g, k, cL, cS, pc, w


def book(df, score, K, mode="P", stop="10", gate=0.05, times=None, rank_net=True, score_s=None):
    """Balanced daily-rank book. At each decision time in `times`, among rows with a finite score whose predicted
    LIVE cost (market-exit cost of that width) is <= gate: K/2 longs with the highest (score - cost) and K/2 shorts
    with the lowest (score + cost) [rank_net], separately. K is per day, split evenly over the times (rounded up per
    side). One position per symbol per day (hold to close). Passive orders that do not fill are no-trades.
    Returns the trade list."""
    times = list(range(5)) if times is None else list(times)
    nt = len(times); per = max(1, int(math.ceil(K / 2 / nt)))
    sc = np.asarray(score, float)
    parts = []
    for side in ("L", "S"):
        g, k, cL, cS, pc, w = trade_table(df, mode, stop, side)
        x = pd.DataFrame({"date": df.date.to_numpy(), "t": df.t.to_numpy(), "sym": df.sym.astype(str).to_numpy(),
                          "score": sc if side == "L" else (-sc if score_s is None else np.asarray(score_s, float)), "pc": pc, "g": g, "kind": k, "cL": cL, "cS": cS, "w": w,
                          "daytype": df.daytype.to_numpy(), "dir": side})
        if mode == "P":
            x["filled"] = df[f"fP_{side}"].to_numpy() >= 0
        else:
            x["filled"] = True
        x["key"] = x.score - (x.pc if rank_net else 0.0)
        x = x[np.isfinite(x.score) & (x.pc <= gate) & x.t.isin(times)]
        parts.append(x)
    X = pd.concat(parts)
    X = X.sort_values(["date", "t", "dir", "key"], ascending=[True, True, True, False])
    X["rk"] = X.groupby(["date", "t", "dir"]).cumcount()
    X = X[X.rk < per + 60]                     # candidates (allow skipping busy symbols)
    # X is sorted by date, t, dir, key desc: walk it once (times ascending, longs before shorts at each time)
    tord = {t: i for i, t in enumerate(times)}
    X = X.assign(_to=X.t.map(tord)).sort_values(["date", "_to", "dir", "key"], ascending=[True, True, True, False])
    dd = X.date.to_numpy(); tt = X._to.to_numpy(); ss = X.dir.to_numpy(); sy = X.sym.to_numpy()
    keep = np.zeros(len(X), bool)
    cur_d = None; busy = set(); cur_g = None; n = 0
    for i in range(len(X)):
        if dd[i] != cur_d:
            cur_d = dd[i]; busy = set(); cur_g = None
        gk = (tt[i], ss[i])
        if gk != cur_g:
            cur_g = gk; n = 0
        if n >= per or sy[i] in busy:
            continue
        busy.add(sy[i]); n += 1; keep[i] = True
    T = X[keep].drop(columns="_to")
    T = T[T.filled & np.isfinite(T.g)].copy()
    T["n"] = T.g - T.cL; T["nS"] = T.g - T.cS; T["c"] = T.cL
    return T.reset_index(drop=True)


def dstats(T, all_days, col="n"):
    """pass-bar statistics; days with no trade count as 0 (flat)."""
    out = {"n": int(len(T)), "days": int(len(all_days))}
    if len(T) < 5:
        return out
    r = T[col].to_numpy(float)
    ds = T.groupby("date")[col].sum().reindex(sorted(all_days)).fillna(0.0)
    di = pd.to_datetime(ds.index)
    wk = ds.groupby(di.to_period("W")).sum(); mo = ds.groupby(di.to_period("M")).sum()
    tot = ds.sum(); bd = ds.idxmax()
    sd = ds.std(ddof=1)
    out.update(r=float(r.mean()), t=float(ds.mean() / (sd / math.sqrt(len(ds)))) if sd > 0 else float("nan"),
               gross=float(T.g.mean()), cost=float(T.c.mean()) if col == "n" else float((T.g - T[col]).mean()),
               tpd=float(len(T) / len(ds)), green_days=float((ds > 0).mean()), green_weeks=float((wk > 0).mean()),
               pos_months=float((mo > 0).mean()), sharpe=float(ds.mean() / sd * math.sqrt(252)) if sd > 0 else float("nan"),
               best_share=float(ds.max() / tot) if tot > 0 else None,
               r_wo_best=float((r.sum() - ds[bd]) / max(1, len(r) - int((T.date == bd).sum()))),
               long_share=float((T.dir == "L").mean()),
               r_L=float(T.loc[T.dir == "L", col].mean()) if (T.dir == "L").any() else None,
               r_S=float(T.loc[T.dir == "S", col].mean()) if (T.dir == "S").any() else None,
               win=float((r > 0).mean()), months=int(len(mo)), weeks=int(len(wk)))
    for k in ("up", "down", "flat"):
        m = (T.daytype == k).to_numpy()
        out[f"{k}_n"] = int(m.sum()); out[f"{k}"] = float(r[m].mean()) if m.any() else None
    return out


def strict(s, ctrl95):
    b = {"t>=2.5 (R>0)": s.get("r", -1) > 0 and (s.get("t") or -9) >= 2.5,
         "green days>=60%": (s.get("green_days") or 0) >= 0.60,
         "green weeks>=70%": (s.get("green_weeks") or 0) >= 0.70,
         "months>=75%": (s.get("pos_months") or 0) >= 0.75,
         "up/down/flat>0": all((s.get(k) if s.get(k) is not None else -1) > 0 for k in ("up", "down", "flat")),
         "best day<20%": s.get("best_share") is not None and s["best_share"] < 0.20,
         "beats random p95": s.get("r", -9) > ctrl95}
    return b, all(b.values())


def solid(s):
    b = {"R>0": s.get("r", -1) > 0, "t>=2": (s.get("t") or -9) >= 2.0, "green days>=55%": (s.get("green_days") or 0) >= 0.55,
         "green weeks>=60%": (s.get("green_weeks") or 0) >= 0.60, "Sharpe>=1.5": (s.get("sharpe") or -9) >= 1.5}
    return b, all(b.values())


def control(df, K, mode, stop, gate, times, reps=200, seed=0):
    """random balanced books: same days, times, K, gate and fill rule; random symbols. Returns the per-trade net means."""
    rng = np.random.default_rng(seed)
    means = []
    for i in range(reps):
        s = rng.random(len(df))
        T = book(df, s, K, mode, stop, gate, times, rank_net=False)
        means.append(T.n.mean())
    return np.array(means)
