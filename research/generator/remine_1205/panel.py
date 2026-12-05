"""GEN re-mine 1205: compact panel of one window's lab frames (history2y layout) for the frame-label screen.
Rows: universe adv20 >= $20M, bar close 09:50..15:00, price > 0, ATR > 0. Columns: the generator indicators (spec.IND,
mcf.research.arena.indicators.compute), the 4 context columns, and per side x geometry (t05s1 / t1s1 / t1s05) the
LIVE-L net R, LR8 net R and gross R from r4lib.outcomes (frame labels; no new simulator, ENG1-A).
Locked block 2024-11-01..2025-02-28 is never read (months in it are refused; dates asserted).
    python panel.py DATA_DIR OUT.npz FIRST LAST [workers]
Educational only - not financial advice."""
from __future__ import annotations
import os, sys, time
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/history2y"))
sys.path.insert(0, str(ROOT / "research/pyramid_1124/round4_1204"))
LOCKED_M = {"2024-11", "2024-12", "2025-01", "2025-02"}
GE = ("t05s1", "t1s1", "t1s05")
SIDES = ("long", "short")


def no_locked(dates):
    d = pd.Series(np.asarray(dates).astype(str))
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any(), "locked block row"


def build_month(args):
    data, month, first, last = args
    assert month not in LOCKED_M
    import lib as HL
    import r4lib as L4
    from mcf.research.arena.indicators import compute
    from mcf.research.generator.spec import IND, CONTEXT
    HL.DATA = Path(data)
    df = HL.load_month(month, context=True)
    df["date"] = df["date"].astype(str)
    df = df[(df.date >= first) & (df.date <= last)]
    df = df[(df["adv20"].to_numpy(float) >= 20e6)].reset_index(drop=True)
    no_locked(df.date.unique())
    if not len(df):
        return month, None
    df["symbol"] = df["symbol"].astype(str)
    names = list(IND)
    x = compute(df, names=names, context=False)
    tod = df["tod"].to_numpy()
    c = df["close"].to_numpy(float); atr = df["atr_d"].to_numpy(float)
    uni = (tod >= 950) & (tod <= 1500) & (atr > 0) & (c >= 5)
    res = {"sym": df["symbol"].to_numpy()[uni].astype("U8"), "date": df["date"].to_numpy()[uni].astype("U10"),
           "tod": tod[uni].astype(np.int16), "adv20": df["adv20"].to_numpy(np.float32)[uni],
           "close": c[uni].astype(np.float32), "atr_d": atr[uni].astype(np.float32)}
    for k in names:
        res[k] = x[k].to_numpy(np.float32)[uni].astype(np.float16)
    for k in CONTEXT:
        res[k] = (df[k].to_numpy(np.float32) if k in df.columns else np.full(len(df), np.nan, np.float32))[uni].astype(np.float16)
    sub = df[uni].reset_index(drop=True)
    for s, sd in (("long", 1), ("short", -1)):
        for g in GE:
            gross, kind, net, net8 = L4.outcomes(sub, g, sd)
            res[f"rl_{s}_{g}"] = net.astype(np.float32)
            res[f"r8_{s}_{g}"] = net8.astype(np.float32)
            res[f"rg_{s}_{g}"] = gross.astype(np.float32)
    head = os.environ.get("PANEL_HOLD")
    if head:
        hold_cols(res, sub, head, month)
    return month, res


def hold_cols(res, sub, head, month):
    """hold / holdtr gross R (generator data.sim, zero cost) on frame rows + 15:05-15:55 tail rows, LIVE-L by exit kind."""
    import r4lib as L4
    from mcf.research.generator.data import sim
    a = pd.Timestamp(month + "-01")
    ht = pd.read_parquet(head, columns=["symbol", "date", "tod", "h", "l", "c"])
    ht["date"] = pd.to_datetime(ht["date"]).dt.strftime("%Y-%m-%d")
    ht = ht[(ht.date >= a.strftime("%Y-%m-%d")) & (ht.date < (a + pd.offsets.MonthBegin(1)).strftime("%Y-%m-%d")) & (ht.tod > 1500)]
    ht["symbol"] = ht["symbol"].astype(str)
    no_locked(ht.date.unique())
    sd = sub[["symbol", "date"]].drop_duplicates()
    ht = ht.merge(sd, on=["symbol", "date"], how="inner")
    Pp = pd.concat([pd.DataFrame({"symbol": sub["symbol"], "date": sub["date"], "tod": sub["tod"].astype(np.int64),
                                  "h": sub["high"].astype(float), "l": sub["low"].astype(float), "c": sub["close"].astype(float),
                                  "_fi": np.arange(len(sub))}),
                    pd.DataFrame({"symbol": ht["symbol"], "date": ht["date"], "tod": ht["tod"].astype(np.int64),
                                  "h": ht["h"].astype(float), "l": ht["l"].astype(float), "c": ht["c"].astype(float), "_fi": -1})],
                   ignore_index=True).sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    seg = pd.MultiIndex.from_arrays([Pp["symbol"].to_numpy(), Pp["date"].to_numpy()]).factorize()[0]
    new = np.r_[True, seg[1:] != seg[:-1]]
    last = np.r_[np.flatnonzero(new)[1:] - 1, len(Pp) - 1]
    dend = last[np.cumsum(new) - 1].astype(np.int64)
    fi = Pp["_fi"].to_numpy(); f2P = np.full(len(sub), -1, np.int64); f2P[fi[fi >= 0]] = np.flatnonzero(fi >= 0)
    ph, pl, pc = Pp["h"].to_numpy(float), Pp["l"].to_numpy(float), Pp["c"].to_numpy(float)
    pt = Pp["tod"].to_numpy(np.int64)
    c = sub["close"].to_numpy(float); R = 0.25 * sub["atr_d"].to_numpy(float)
    cm = np.zeros(len(sub))
    endc = np.where(f2P >= 0, pc[dend[np.maximum(f2P, 0)]], np.nan)
    for s, sd_ in (("long", 1), ("short", -1)):
        for g, (up, dn, trr, tra) in {"hold": (0.0, 1.0, 0.0, 0.0), "holdtr": (0.0, 1.0, 1.0, 1.0)}.items():
            gross = sim(ph, pl, pc, pt, dend, f2P, R, cm, sd_, up, dn, trr, tra).astype(float)
            closeg = sd_ * (endc - c) / R
            kind = np.where(np.isclose(gross, closeg, atol=1e-4), "market", "stop")
            wbps = R / c * 1e4
            bor = 1.2e-4 * c / R if sd_ == -1 else 0.0
            res[f"rl_{s}_{g}"] = (gross - L4.livel_cost(c, wbps, kind) - bor).astype(np.float32)
            res[f"r8_{s}_{g}"] = (gross - L4.lr8_cost(c, wbps, kind, sd_) - bor).astype(np.float32)
            res[f"rg_{s}_{g}"] = gross.astype(np.float32)


def build(data, first, last, workers=2, log=print):
    import lib as HL
    HL.DATA = Path(data)
    ms = [m for m in HL.months() if first[:7] <= m <= last[:7] and m not in LOCKED_M]
    parts = {}
    from multiprocessing import get_context
    with get_context("spawn").Pool(workers) as p:
        for m, r in p.imap_unordered(build_month, [(str(data), m, first, last) for m in ms]):
            if r is not None:
                parts[m] = r
            log(f"panel {m} {0 if r is None else len(r['tod'])}", flush=True)
    keys = list(next(iter(parts.values())).keys())
    out = {k: np.concatenate([parts[m][k] for m in sorted(parts)]) for k in keys}
    return out


if __name__ == "__main__":
    data, outp, first, last = sys.argv[1:5]
    nw = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    t0 = time.time()
    P = build(data, first, last, nw)
    no_locked(np.unique(P["date"]))
    np.savez(outp, **P)
    print("done", len(P["tod"]), f"{time.time()-t0:.0f}s", flush=True)
