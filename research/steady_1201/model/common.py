"""STEADY_1201/model shared helpers: LIVE-L net R (vectorised calib_live.predict_R), the frozen trade rule, random
control, pass-bar statistics. Educational only - not financial advice."""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CELLS = json.load(open(ROOT / "research/primshorts_1126/cells_live.json"))
PB = [5, 10, 20, 50, 100, 1e12]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]
KIND = {1: "stop", 2: "target", 0: "market"}
BR = ["BA", "BB"]; TYPES = ["HGB", "LR"]; QS = [0.005, 0.001]
MAX_SLOT, MAX_DAY = 2, 20
LOCK = ("2024-11-01", "2025-02-28")
# NYSE 13:00 early closes. The caches carry post-13:00 prints on these days, so the "< 350 minutes" half-day rule in
# build.py did not drop them; they are dropped at scoring (data fix found and applied before any CHECK/T2 score was read).
HALF = {"2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}


def no_locked(dates):
    d = pd.Series(list(dates)).astype(str)
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def livel_cost(price, risk, kind):
    """same as calib_live.predict_R (cell = price bucket x kind, fallback *|kind), vectorised."""
    price = np.asarray(price, float); risk = np.asarray(risk, float); kind = np.asarray(kind)
    pbi = np.clip(np.searchsorted(PB, price, side="right") - 1, 0, 4)
    a = np.full(len(price), np.nan); b = np.full(len(price), np.nan)
    for kc, kn in KIND.items():
        for i, pl in enumerate(PBL):
            ab = CELLS.get(f"{pl}|{kn}", CELLS[f"*|{kn}"])
            m = (kind == kc) & (pbi == i)
            a[m], b[m] = ab[0], ab[1]
    w = risk / price * 1e4
    return a / w + b


def add_net(df):
    for b in BR:
        for d in ("L", "S"):
            g = df[f"g_{b}_{d}"].to_numpy(float)
            c = livel_cost(df.price.to_numpy(float), df[f"risk_{b}"].to_numpy(float), df[f"k_{b}_{d}"].to_numpy())
            df[f"n_{b}_{d}"] = (g - c).astype(np.float32)
            df[f"c_{b}_{d}"] = c.astype(np.float32)
    return df


def select(df, b, sL, sS, thr):
    """frozen trade rule. df must hold date, slot, sym, n_/g_/c_/x_ columns of bracket b; sL/sS are score arrays."""
    sL = np.asarray(sL); sS = np.asarray(sS)
    valid = np.isfinite(df[f"n_{b}_L"].to_numpy())
    best = np.maximum(sL, sS)
    m = valid & (best >= thr)
    c = df.loc[m, ["date", "slot", "sym"]].copy()
    c["score"] = best[m]; c["dir"] = np.where(sL[m] >= sS[m], "L", "S")
    for col in ("n", "g", "c", "x", "k"):
        c[col] = np.where(c.dir == "L", df.loc[m, f"{col}_{b}_L"].to_numpy(), df.loc[m, f"{col}_{b}_S"].to_numpy())
    c = c.sort_values(["date", "slot", "score"], ascending=[True, True, False])
    keep = np.zeros(len(c), bool)
    dates = c.date.to_numpy(); slots = c.slot.to_numpy(); syms = c.sym.astype(str).to_numpy(); xs = c.x.to_numpy()
    cur_d, busy, nday, cur_s, nslot = None, {}, 0, None, 0
    for i in range(len(c)):
        if dates[i] != cur_d:
            cur_d, busy, nday, cur_s, nslot = dates[i], {}, 0, None, 0
        if slots[i] != cur_s:
            cur_s, nslot = slots[i], 0
        if nday >= MAX_DAY or nslot >= MAX_SLOT:
            continue
        dm = 5 * int(slots[i]) + 4
        if busy.get(syms[i], -1) >= dm:
            continue
        keep[i] = True; busy[syms[i]] = int(xs[i]); nday += 1; nslot += 1
    return c[keep].reset_index(drop=True)


def control(df, b, trades, reps=200, seed=0, random_dir=False):
    """random-entry books: same decision bar (and direction) as each model trade, random valid symbol."""
    rng = np.random.default_rng(seed)
    v = df[np.isfinite(df[f"n_{b}_L"].to_numpy())][["date", "slot", f"n_{b}_L", f"n_{b}_S"]]
    v = v.sort_values(["date", "slot"]).reset_index(drop=True)
    key = v.date.astype(str) + "|" + v.slot.astype(str)
    first = pd.Series(np.arange(len(v))).groupby(key.to_numpy()).agg(["min", "size"])
    tk = trades.date.astype(str) + "|" + trades.slot.astype(str)
    st = first.loc[tk.to_numpy(), "min"].to_numpy(); sz = first.loc[tk.to_numpy(), "size"].to_numpy()
    nL = v[f"n_{b}_L"].to_numpy(); nS = v[f"n_{b}_S"].to_numpy()
    isL = (trades.dir == "L").to_numpy()
    means, books = [], []
    for _ in range(reps):
        idx = st + (rng.random(len(st)) * sz).astype(int)
        dl = rng.random(len(st)) < 0.5 if random_dir else isL
        r = np.where(dl, nL[idx], nS[idx])
        means.append(r.mean()); books.append(r)
    return np.array(means), books


def stats(t, daytype, all_days):
    """pass-bar statistics for a trade list t (date, n=net R, g, c, dir)."""
    out = {"n": int(len(t)), "split_days": int(len(all_days))}
    if len(t) < 2:
        return out
    r = t.n.to_numpy(float); m = r.mean()
    g = t.groupby("date").n.agg(["sum", "size"])
    se = math.sqrt(((g["sum"] - g["size"] * m) ** 2).sum()) / len(r)
    tot = r.sum(); bd = g["sum"].idxmax()
    d = pd.to_datetime(g.index)
    wk = g["sum"].groupby(d.isocalendar().year.astype(str).values + "-" + d.isocalendar().week.astype(str).values).sum()
    mo = g["sum"].groupby(d.strftime("%Y-%m")).sum()
    dt = pd.Series(daytype).reindex(t.date).to_numpy()
    out.update(mean=float(m), t=float(m / se) if se > 0 else float("nan"), gross=float(t.g.mean()), cost=float(t.c.mean()),
               trade_days=int(len(g)), trades_per_day=float(len(r) / len(all_days)), trades_per_trade_day=float(len(r) / len(g)),
               win_rate=float((r > 0).mean()), green_days=float((g["sum"] > 0).mean()), green_weeks=float((wk > 0).mean()),
               weeks=int(len(wk)), months_pos=float((mo > 0).mean()), months=int(len(mo)),
               best_share=float(g["sum"].max() / tot) if tot > 0 else None,
               wo_best=float((tot - g.loc[bd, "sum"]) / max(1, len(r) - g.loc[bd, "size"])),
               long_share=float((t.dir == "L").mean()),
               mean_L=float(r[(t.dir == "L").to_numpy()].mean()) if (t.dir == "L").any() else None,
               mean_S=float(r[(t.dir == "S").to_numpy()].mean()) if (t.dir == "S").any() else None,
               r_per_day=float(tot / len(all_days)))
    for k in ("up", "down", "flat"):
        mm = dt == k
        out[f"{k}_n"] = int(mm.sum()); out[f"{k}_mean"] = float(r[mm].mean()) if mm.any() else None
    out["by_month"] = {k: round(float(v), 2) for k, v in mo.items()}
    return out


def passes(s, ctrl95):
    bars = {
        "mean>0 & t>=2.5": s.get("mean", -1) > 0 and (s.get("t") or 0) >= 2.5,
        "green days>=60%": (s.get("green_days") or 0) >= 0.60,
        "green weeks>=70%": (s.get("green_weeks") or 0) >= 0.70,
        "months>=75%": (s.get("months_pos") or 0) >= 0.75,
        "up/down/flat>0": all((s.get(f"{k}_mean") or -1) > 0 for k in ("up", "down", "flat")),
        "best day<20%": s.get("best_share") is not None and s["best_share"] < 0.20,
        "beats random": s.get("mean", -9) > ctrl95,
    }
    return bars, all(bars.values())


def spy_daytype(split):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build
    b = build.load("SPY", split)
    d = b.index.date.astype(str)
    g = pd.DataFrame({"d": d, "o": b.open.to_numpy(), "c": b.close.to_numpy()}).groupby("d").agg(o=("o", "first"), c=("c", "last"))
    r = (g.c / g.o - 1) * 100
    return pd.Series(np.where(r > 0.3, "up", np.where(r < -0.3, "down", "flat")), index=g.index)
