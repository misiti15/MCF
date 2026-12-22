"""BLR-1222 scoring on the E2 2-year screen (lab frames research/history2y/data via lib.py; mcf.research.gates.lab_trades).
Signals: features.py output (SIGDIR/sig-*.parquet) + I30 (cross-sectional, built here). Universe: price >= $5,
adv20 >= $20M, shorts on ETB >= 0.9 names. Costs: lab_trades production + TOD costs, plus the LR8 stop surcharge
(max(2c, 4 bps) - 2c on stop fills) and 1.2 bp borrow on shorts ("LR8-basis"). Splits FIT / CHECK / FWD per PREREG.
Writes trades/<code>__<geom>.parquet (scratch), results/configs.csv. Educational only - not financial advice.
    python score.py SIGDIR WORK
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/user/MCF")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research" / "history2y"))
import lib  # noqa: E402
from mcf.research.gates import GEOMK, first_per_symbol_day, prod_r  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
LOCK = ("2024-11-01", "2025-02-28")
GEOMS = ["t1s1", "t05s1", "t1s05"]
ETB = pd.read_csv(ROOT / "research/movehunt_1209/pack/etb_rate.csv").set_index("symbol").etb_rate
BORROW = 1.2e-4
N_PREREG = 282
GAP_DAY = "2025-03-03"


def split(d: str) -> str:
    if d <= "2025-09-30":
        return "FIT"
    if d <= "2026-11-04":
        return "CHECK"
    return "FWD"


def lr8_trades(df, mask, side, geom):
    m = np.asarray(mask, bool) & np.isfinite(df[f"r_{side}_{geom}"].to_numpy(float)) & (df["atr_d"].to_numpy(float) > 0)
    idx = first_per_symbol_day(df["symbol"].to_numpy(), df["date"].to_numpy(), m)
    lab = df[f"r_{side}_{geom}"].to_numpy(float)[idx]
    win = df[f"win_{side}_{geom}"].to_numpy(float)[idx]
    px = df["close"].to_numpy(float)[idx]
    atr = df["atr_d"].to_numpy(float)[idx]
    tod = df["tod"].to_numpy(float)[idx]
    r = prod_r(lab, win, px, atr, geom, tod=tod)
    R = 0.25 * atr
    up, dn = GEOMK[geom]
    stop = (win != 1) & (lab + 2 * 0.01 / R <= -dn + 1e-6)
    r = r - np.where(stop, np.maximum(0.02, 4e-4 * px) - 0.02, 0.0) / R
    if side == "short":
        r = r - BORROW * px / R
    return pd.DataFrame({"date": df["date"].to_numpy()[idx].astype(str), "symbol": df["symbol"].to_numpy()[idx],
                         "tod": tod.astype(int), "r": r, "row": idx})


def stats(t: pd.DataFrame) -> dict:
    if t is None or len(t) == 0:
        return {"n": 0}
    r = t.r.to_numpy()
    g = t.groupby("date").r.agg(["sum", "size", "mean"])
    mu = r.mean()
    se = np.sqrt(((g["sum"] - g["size"] * mu) ** 2).sum()) / len(r) if len(g) > 1 else np.nan
    b = g["sum"].idxmax()
    tot = g["sum"].sum()
    wo = (tot - g.loc[b, "sum"]) / max(1, len(r) - g.loc[b, "size"])
    gm = g["mean"]
    tday = gm.mean() / (gm.std(ddof=1) / np.sqrt(len(gm))) if len(gm) > 2 and gm.std() > 0 else np.nan
    return {"n": int(len(r)), "days": int(len(g)), "avg": round(float(mu), 4), "t_clu": round(float(mu / se), 2) if se > 0 else None,
            "t_day": round(float(tday), 2) if np.isfinite(tday) else None, "wo_best": round(float(wo), 4),
            "best_share": round(float(g.loc[b, "sum"] / tot), 3) if tot > 0 else None, "total": round(float(tot), 2),
            "win": round(float((r > 0).mean()), 3)}


def i30_signals(df_all_months) -> pd.DataFrame:
    """I30: SPY fromOpen <= -0.30% at the 09:50 bar; long the lowest-quintile 60-day beta names (daily closes, lagged one
    session) whose fromOpen > SPY's, at 09:50."""
    d = lib.daily()
    d["date"] = d["date"].astype(str)
    px = d.pivot(index="date", columns="symbol", values="close").sort_index()
    ret = px.pct_change()
    ret.loc[GAP_DAY] = np.nan                         # ADDENDUM A2: no 2024-10-31 -> 2025-03-03 cross-gap return
    spy = ret["SPY"]
    cov = ret.rolling(60, min_periods=40).cov(spy)
    beta = (cov.div(spy.rolling(60, min_periods=40).var(), axis=0)).shift(1)
    q20 = beta.quantile(0.2, axis=1)
    low = beta.le(q20, axis=0)
    rows = []
    for dd, g in df_all_months.groupby("date"):
        s = g[g.symbol == "SPY"]
        if not len(s) or dd not in low.index:
            continue
        sfo = float(s.fromOpen.iloc[0])
        if sfo > -0.30:
            continue
        lowset = set(low.columns[low.loc[dd].fillna(False).to_numpy()])
        k = g[(g.fromOpen > sfo) & g.symbol.isin(lowset)]
        if dd != GAP_DAY:
            rows.append(k[["symbol", "date", "tod"]])
    out = pd.concat(rows) if rows else pd.DataFrame(columns=["symbol", "date", "tod"])
    out["code"] = "I30_L"
    return out


def main(sigdir: Path, work: Path):
    import pyarrow.dataset as pads
    sigds = pads.dataset(sorted(str(p) for p in sigdir.glob("sig-*.parquet")), format="parquet")
    (work / "trades").mkdir(parents=True, exist_ok=True)
    cols = ["symbol", "date", "tod", "close", "atr_d", "adv20", "fromOpen"] + \
           [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in GEOMS]
    acc: dict = {}
    i30_parts = []
    months = lib.months()
    for mth in months:
        df = lib.load_month(mth, columns=cols)
        df["date"] = df["date"].astype(str)
        assert not df.date.between(*LOCK).any()
        i30_parts.append(df.loc[df.tod == 950, ["symbol", "date", "tod", "fromOpen"]])
        nxt = (pd.Timestamp(mth + "-01") + pd.offsets.MonthBegin(1)).strftime("%Y-%m-%d")
        s = sigds.to_table(filter=(pads.field("date") >= mth + "-01") & (pads.field("date") < nxt)).to_pandas()
        s = s[s.date != GAP_DAY]   # ADDENDUM A1: first session after the locked gap has a stale prior session
        assert not s.date.between(*LOCK).any()
        key = df.symbol.astype(str) + "|" + df.date + "|" + df.tod.astype(int).astype(str)
        pos = pd.Series(np.arange(len(df)), index=key.to_numpy())
        pos = pos[~pos.index.duplicated()]
        uni_l = (df.close.to_numpy() >= 5) & (df.adv20.fillna(0).to_numpy() >= 20e6)
        uni_s = uni_l & df.symbol.map(ETB).fillna(0).ge(0.9).to_numpy()
        for code, g in s.groupby("code"):
            k = g.symbol + "|" + g.date + "|" + g.tod.astype(int).astype(str)
            rows = pos.reindex(k.to_numpy()).dropna().astype(int).to_numpy()
            side = "long" if code.endswith("_L") else "short"
            m = np.zeros(len(df), bool)
            m[rows] = True
            m &= uni_l if side == "long" else uni_s
            for geom in GEOMS:
                t = lr8_trades(df, m, side, geom)
                acc.setdefault((code, geom), []).append(t.drop(columns="row"))
        print("month", mth, "done", flush=True)
    # I30 (needs every month's 09:50 rows)
    allm = pd.concat(i30_parts, ignore_index=True)
    i30 = i30_signals(allm)
    for mth in months:
        df = lib.load_month(mth, columns=cols)
        df["date"] = df["date"].astype(str)
        g = i30[i30.date.str[:7] == mth]
        key = df.symbol.astype(str) + "|" + df.date + "|" + df.tod.astype(int).astype(str)
        pos = pd.Series(np.arange(len(df)), index=key.to_numpy())
        pos = pos[~pos.index.duplicated()]
        rows = pos.reindex((g.symbol + "|" + g.date + "|" + g.tod.astype(int).astype(str)).to_numpy()).dropna().astype(int)
        m = np.zeros(len(df), bool)
        m[rows.to_numpy()] = True
        m &= (df.close.to_numpy() >= 5) & (df.adv20.fillna(0).to_numpy() >= 20e6)
        for geom in GEOMS:
            acc.setdefault(("I30_L", geom), []).append(lr8_trades(df, m, "long", geom).drop(columns="row"))
    out = []
    for (code, geom), parts in sorted(acc.items()):
        t = pd.concat(parts, ignore_index=True)
        assert not t.date.between(*LOCK).any()
        t.to_parquet(work / "trades" / f"{code}__{geom}.parquet", index=False)
        t["split"] = t.date.map(split)
        row = {"code": code, "idea": code[:3], "geom": geom}
        for sp in ("FIT", "CHECK", "FWD"):
            for k, v in stats(t[t.split == sp]).items():
                row[f"{sp}_{k}"] = v
        for k, v in stats(t[t.split != "FWD"]).items():
            row[f"T1_{k}"] = v
        out.append(row)
    res = pd.DataFrame(out)
    print("configurations scored:", len(res), "(pre-registered", N_PREREG, ")", flush=True)
    (HERE / "results").mkdir(exist_ok=True)
    res.to_csv(HERE / "results" / "configs.csv", index=False)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
