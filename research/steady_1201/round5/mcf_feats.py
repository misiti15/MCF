"""Round 5 add-on features (owner direction relayed 2026-12-02, before the PREREG commit): MCF's own built signals,
point-in-time at the signal bar. Joined onto all.parquet -> all_x.parquet.

  cmp_lvl   Market Compass W60 level (-2..+2) at the latest 15-minute mark T < entry bar close, x trade exposure.
            Re-implementation of mcf/report/compass_live.py base_votes / level on the 5-minute lab frames:
            votes = sign(SPY from open) + sign(SPY vs VWAP) + breadth_open vs 0.5 + SPY/QQQ/IWM from-open agreement
            + 60-minute persistence (SPY from-open sign equal on the marks in (T-60, T]); confirmed = |votes| >= 4 with
            persistence and >= 2 marks. Differences vs live: breadth over the lab universe (live: 200 names), 5-minute
            bars (live: 1-minute snapshots at T). Exposure = side x beta sign (research/forward/compass_gate/shadow.py).
  cmp_gate  Compass Gate side (RULE.md section 3: first confirmed reading sets it, only a confirmed opposite reading
            flips it; marks act on entries at or after T + 2 min) x exposure: +1 with the gate, -1 against, 0 unset.
  agree_s   number of OTHER active setups emitting a signal on the same symbol, same side, same bar (bench signals)
  agree_o   the same for the opposite side
  c20_rank  the setup's C20 score (ledger TOP30: first 20 lots per setup-day, R / (lots + 20)) over the prior 20
            sessions, as a percentile among active setups with trades in that window; prior days only
  bm_speed  turns_1130 big-move inputs: |own 30-minute return| / daily ATR%
  bm_stretch |own VWAP distance| / daily ATR%;  bm_range = session range so far / daily ATR;  bm_rvol = volumeRatio
  heat_s    side x (MCF heat score - 50)  (mcf.research.heat, the BDI heat engine)
Not computable point-in-time over the history and therefore NOT included (stated in REPORT): Hunch (an online learner
on 3-minute bars, never run on the 2023-26 history); BDI daily outputs other than the heat score (written per live
session since 10-2026 only); the live C20 / TOP30 leaderboard itself (exists from 2026-12-02; c20_rank is the
same formula on the bench trades).
Educational only - not financial advice."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "research" / "forward" / "compass_gate"))
import bench  # noqa: E402
from shadow import beta_sign  # noqa: E402

XFEATS = ["cmp_lvl", "cmp_gate", "agree_s", "agree_o", "c20_rank", "bm_speed", "bm_stretch", "bm_range", "bm_rvol", "heat_s"]
MARKS = [h * 100 + m for h in range(10, 16) for m in (0, 15, 30, 45)]  # 10:00..15:45 (09:45 can never confirm)


def compass_table(idx: pd.DataFrame, ctx: pd.DataFrame) -> pd.DataFrame:
    """idx: symbol(SPY/QQQ/IWM), date, tod, fromOpen, vwapDistPct; ctx: date, tod, breadth_open.
    -> date, tod(mark), lvl, gate (gate after this mark)."""
    p = idx.pivot_table(index=["date", "tod"], columns="symbol", values=["fromOpen", "vwapDistPct"])
    p.columns = [f"{a}_{b}" for a, b in p.columns]
    p = p.reset_index().merge(ctx[["date", "tod", "breadth_open"]], on=["date", "tod"], how="left")
    p = p[p.tod.isin(MARKS)].sort_values(["date", "tod"]).reset_index(drop=True)
    s = np.sign(p.fromOpen_SPY.fillna(0))
    agree = np.where((np.sign(p.fromOpen_QQQ.fillna(0)) == s) & (np.sign(p.fromOpen_IWM.fillna(0)) == s), s, 0)
    bo = p.breadth_open
    bside = np.where(bo > 0.5, 1, np.where(bo < 0.5, -1, 0))
    p["v"] = s + np.sign(p.vwapDistPct_SPY.fillna(0)) + bside + agree
    out = []
    for d, g in p.groupby("date", sort=True):
        sg = dict(zip(g.tod, np.sign(g.fromOpen_SPY.fillna(0))))
        side = 0
        for r in g.itertuples():
            mk = [t for t in MARKS if r.tod - 60 < t <= r.tod and t in sg]
            ss = [sg[t] for t in mk]
            pw = ss[-1] if ss and ss[-1] != 0 and all(x == ss[-1] for x in ss) else 0
            v = r.v + pw
            ok = len(mk) >= 2
            lvl = 2 if (v >= 4 and pw == 1 and ok) else 1 if v >= 2 else -2 if (v <= -4 and pw == -1 and ok) else -1 if v <= -2 else 0
            if abs(lvl) == 2:
                side = int(np.sign(lvl))
            out.append((d, r.tod, lvl, side))
    return pd.DataFrame(out, columns=["date", "mark", "lvl", "gate"])


def idx_open(months, hist):
    rows, ctx = [], []
    for m in months:
        t = ds.dataset(str(hist / "frames" / f"month={m}")).to_table(
            columns=["symbol", "date", "tod", "fromOpen", "vwapDistPct"], filter=ds.field("symbol").isin(["SPY", "QQQ", "IWM"])).to_pandas()
        rows.append(t)
        ctx.append(pd.read_parquet(hist / "context" / f"month={m}.parquet"))
    x = pd.concat(rows); x["date"] = pd.to_datetime(x.date).dt.date
    c = pd.concat(ctx); c["date"] = pd.to_datetime(c.date).dt.date
    return x, c


def own_open(months, hist):
    """heat and own 30-minute return for FIT / CHECK rows (the 2-year frames), keyed by symbol, date, tod."""
    out = []
    for m in months:
        t = ds.dataset(str(hist / "frames" / f"month={m}")).to_table(columns=["symbol", "date", "tod", "close", "fromOpen", "heat"]).to_pandas()
        t["symbol"] = t.symbol.astype(str); t["date"] = pd.to_datetime(t.date).dt.date
        t = t.sort_values(["symbol", "date", "tod"])
        t["r30_own"] = ((t.close / t.groupby(["symbol", "date"]).close.shift(6) - 1) * 100).fillna(t.fromOpen)
        out.append(t[["symbol", "date", "tod", "heat", "r30_own"]])
    return pd.concat(out)


def c20(A: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for sp, g in A[A.active].groupby("split"):
        cal = pd.Index(sorted(g.date.unique()))
        first = g.sort_values(["date", "tod"]).groupby(["setup", "date"]).head(20)
        d = first.groupby(["setup", "date"]).net.agg(["sum", "size"]).reset_index()
        P_s = d.pivot(index="date", columns="setup", values="sum").reindex(cal).fillna(0)
        P_n = d.pivot(index="date", columns="setup", values="size").reindex(cal).fillna(0)
        S = P_s.rolling(20, min_periods=1).sum().shift(1); N = P_n.rolling(20, min_periods=1).sum().shift(1)
        sc = (S / (N + 20)).where(N > 0)
        rk = sc.rank(axis=1, pct=True)
        rows.append(rk.stack().rename("c20_rank").reset_index().rename(columns={"level_0": "date"}).assign(split=sp))
    return pd.concat(rows)


def main(S: Path):
    import t2build
    global t2build_mod
    A = pd.read_parquet(S / "all.parquet")
    hist = bench.HIST
    months = sorted({str(d)[:7] for d in A.loc[A.split != "T2", "date"]})
    # heat / own r30 for FIT/CHECK rows (T2 rows carry them from the patched bench run)
    if "heat" not in A or A.loc[A.split != "T2", "heat"].isna().all():
        o = own_open(months, hist)
        A = A.drop(columns=[c for c in ("heat", "r30_own") if c in A]).merge(o, on=["symbol", "date", "tod"], how="left") \
            if not (A.split == "T2").any() else _merge_part(A, o)
    # T2 rows from a bench run without heat / r30_own: rebuild the symbols' frames from the T2 bars (same builder)
    t2 = (A.split == "T2").to_numpy()
    if t2.any() and A.loc[t2, "heat"].isna().all():
        from multiprocessing import Pool
        with Pool(3, initializer=t2build._init, initargs=("/dev/shm/r5t2bars",)) as pool:
            o2 = pd.concat([x for x in pool.map(_t2own, sorted(A.loc[t2, "symbol"].unique()), chunksize=8) if x is not None])
        a2 = A[t2].drop(columns=["heat", "r30_own"]).merge(o2, on=["symbol", "date", "tod"], how="left")
        A = pd.concat([A[~t2], a2], ignore_index=True)
    # compass
    x, c = idx_open(months, hist)
    parts = [compass_table(x, c)]
    if (A.split == "T2").any():
        t2build._init("/dev/shm/r5t2bars")
        fr = []
        for s in ("SPY", "QQQ", "IWM"):
            (f, _), _ = t2build.frame_of(s)
            fr.append(f[t2build.in_t2(f.date)][["symbol", "date", "tod", "fromOpen", "vwapDistPct"]])
        c2 = pd.read_parquet(S / "t2" / "t2_context.parquet"); c2["date"] = pd.to_datetime(c2.date).dt.date
        x2 = pd.concat(fr); x2["date"] = pd.to_datetime(x2.date).dt.date
        parts.append(compass_table(x2, c2))
    C = pd.concat(parts).sort_values(["date", "mark"])
    # latest mark T < entry bar close
    A = A.sort_values("tod")
    A["_m"] = A.tod.astype("int64") - 1
    C2 = C.rename(columns={"mark": "_m"}).astype({"_m": "int64"}).sort_values("_m")
    A = pd.merge_asof(A.sort_values("_m"), C2.sort_values("_m"), on="_m", by="date", direction="backward")
    expo = A.side * A.symbol.map(beta_sign)
    A["cmp_lvl"] = (A.lvl.fillna(0) * expo).astype(float)
    A["cmp_gate"] = (A.gate.fillna(0) * expo).astype(float)
    A = A.drop(columns=["_m", "lvl", "gate"])
    # agreement among active setups
    act = A[A.active]
    cnt = act.groupby(["date", "tod", "symbol", "side"]).size().rename("k").reset_index()
    A = A.merge(cnt, on=["date", "tod", "symbol", "side"], how="left")
    opp = cnt.assign(side=-cnt.side).rename(columns={"k": "ko"})
    A = A.merge(opp, on=["date", "tod", "symbol", "side"], how="left")
    A["agree_s"] = A.k.fillna(0) - A.active.astype(int)
    A["agree_o"] = A.ko.fillna(0)
    A = A.drop(columns=["k", "ko"])
    A = A.merge(c20(A), on=["split", "setup", "date"], how="left")
    atrp = A.atrp.replace(0, np.nan)
    A["bm_speed"] = A.r30_own.abs() / atrp
    A["bm_stretch"] = A.vwapDistPct.abs() / atrp
    A["bm_range"] = A.rng_atr
    A["bm_rvol"] = A.volumeRatio
    A["heat_s"] = A.side * (A.heat - 50)
    A = A.sort_values(["date", "tod", "setup", "symbol"], kind="mergesort").reset_index(drop=True)
    A.to_parquet(S / "all_x.parquet")
    print(A[XFEATS].describe().T[["count", "mean", "std"]])
    print(A[XFEATS].isna().mean().round(3).to_dict())


def _t2own(sym):
    import t2build
    r, _ = t2build.frame_of(sym)
    if r is None:
        return None
    f = r[0][t2build.in_t2(r[0].date)].sort_values(["date", "tod"])
    f["r30_own"] = ((f.close / f.groupby("date").close.shift(6) - 1) * 100).fillna(f.fromOpen)
    f["date"] = pd.to_datetime(f.date).dt.date
    return f[["symbol", "date", "tod", "heat", "r30_own"]].astype({"symbol": str})


def _merge_part(A, o):
    a1 = A[A.split != "T2"].drop(columns=["heat", "r30_own"], errors="ignore").merge(o, on=["symbol", "date", "tod"], how="left")
    return pd.concat([a1, A[A.split == "T2"]], ignore_index=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
