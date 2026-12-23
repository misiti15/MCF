"""FASTSIG post-process: stage-1 lone trades -> LR8 lots (P0) -> pricing variants (P1 constant, P2 NBBO touch) ->
live-tape transplant (T) -> frozen live book overlay (O). Educational only - not financial advice."""
import glob
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
FV = HERE.parents[1]
B = FV / "baseline"
sys.path.insert(0, str(B))
sys.path.insert(0, str(B / "_code"))
_cwd = os.getcwd()
os.chdir(B / "_code")
import mcf.costs as C  # noqa: E402
from mcf.costs import _report_cfg, live_model  # noqa: E402
MODEL = live_model(_report_cfg())
os.chdir(_cwd)
import score_method as SM  # noqa: E402

NY = "America/New_York"
CONST = 0.036            # r1/pairlearn A1 (0.031 fitted on calibration + 0.005 margin), frozen
D_E, K_E, D_X, K_X = 30, 0.0, 57, 0.5   # r1/vendors Q2_fit, frozen


def lots_from_runs(runs=HERE / "runs") -> pd.DataFrame:
    rows = []
    for f in sorted(glob.glob(str(runs / "*" / "20*" / "*.trades.csv.gz"))):
        acc, day = f.split("/")[-3], f.split("/")[-2]
        try:
            tr = pd.read_csv(f)
        except pd.errors.EmptyDataError:
            continue
        if not len(tr):
            continue
        tr = tr[tr["broker_order_id"].notna()]
        key = tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)
        for oid, g in tr.groupby(key):
            f0 = g.iloc[0]
            e, s = float(f0["entry"]), float(f0["stop"])
            q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum())
            risk = abs(e - s) * q
            parts = [p for _, row in g.iterrows() for p in C.parts_from_row(row)]
            pnl = float(pd.to_numeric(g["pnl"], errors="coerce").sum())
            tgt = f0.get("target")
            tgt = None if pd.isna(tgt) else float(tgt)
            cost = C.lot_costs(int(f0["side"]), e, q, parts, tgt, day, MODEL)["total"]
            rows.append(dict(setup=f0["strategy"], symbol=f0["symbol"], side=int(f0["side"]), signal_time=f0["signal_time"],
                             entry_time=f0["entry_time"], exit_time=str(g["exit_time"].astype(str).max()),
                             exit_reason=str(f0["exit_reason"]), entry=e, stop=s, exit=float(f0["exit"]),
                             shares=q, r=(pnl - cost) / risk if risk > 0 else np.nan, cost_r=cost / risk if risk > 0 else np.nan, account=acc, date=day))
    P = pd.DataFrame(rows)
    P["entry_utc"] = SM._utc(P.entry_time)
    P["exit_utc"] = SM._utc(P.exit_time)
    return P


# ---------------------------------------------------------------------------------------------------- NBBO touch
QPATH = [FV / "r1/vendors/quotes.parquet", FV / "r2/fastsig/data/quotes_more.parquet", FV / "r2/polltape/data/quotes_new.parquet", HERE / "data/quotes_tm.parquet"]


def quote_table():
    qs = [pd.read_parquet(p) for p in QPATH if p.exists()]
    Q = pd.concat(qs, ignore_index=True)
    Q["t"] = pd.to_datetime(Q["t"], utc=True).dt.floor("ms")
    return {(s, t): (b, a) for s, t, b, a in zip(Q.symbol, Q.t, Q.bid, Q.ask)}


def need_quotes(P):
    e = [(s, (t + pd.Timedelta(seconds=D_E)).floor("ms")) for s, t in zip(P.symbol, P.entry_utc)]
    fl = P.exit_reason.str.contains("flatten")
    x = [(s, (pd.Timestamp(f"{d} 15:55", tz=NY) + pd.Timedelta(seconds=D_X)).tz_convert("UTC").floor("ms"))
         for s, d in zip(P.symbol[fl], P.date[fl])]
    return e, x


def nbbo(P, QD):
    P = P.copy()
    risk = (P.entry - P.stop).abs()
    e_keys, _ = need_quotes(P)
    e = np.array([QD.get(k, (np.nan, np.nan))[1 if sd > 0 else 0] for k, sd in zip(e_keys, P.side)], dtype=float)
    e = e * (1 + P.side.values * K_E / 1e4)
    ok_e = np.isfinite(e)
    P["r"] = np.where(ok_e, P.r - P.side * (e - P.entry) / risk, P.r - CONST)
    P["entry_q"] = ok_e
    fl = P.exit_reason.str.contains("flatten").values
    xk = [(s, (pd.Timestamp(f"{d} 15:55", tz=NY) + pd.Timedelta(seconds=D_X)).tz_convert("UTC").floor("ms"))
          for s, d in zip(P.symbol, P.date)]
    x = np.array([QD.get(k, (np.nan, np.nan))[0 if sd > 0 else 1] for k, sd in zip(xk, P.side)], dtype=float)
    x = x * (1 - P.side.values * K_X / 1e4)
    okx = fl & np.isfinite(x)
    P.loc[okx, "r"] = P.r[okx] + P.side[okx] * (x[okx] - P.exit[okx]) / risk[okx]
    P["entry"] = np.where(ok_e, e, P.entry)
    return P


# ---------------------------------------------------------------------------------------------- live-tape transplant
def parent(n: str) -> str:
    n = re.sub(r"-WB\d+$", "", n)
    n = re.sub(r"-FD$", "", n)
    return n


def transplant(P, pool=None):
    """Entry fill from a live lot of ANY other setup (own setup and own -FD/-WB family hidden): same symbol + side,
    entry within 120 s (nearest). Returns P with r / entry replaced where covered and a `tape` flag."""
    if pool is None:
        pool = pd.read_parquet(B / "_all_live.parquet")
    pool = pool.copy()
    pool["entry_utc"] = SM._utc(pool.entry_time)
    pool["par"] = pool.setup.map(parent)
    P = P.copy()
    P["tape"] = False
    P["tape_setup"] = None
    risk = (P.entry - P.stop).abs()
    g = {k: v for k, v in pool.groupby(["symbol", "side"])}
    newe = P.entry.values.copy()
    for i, (s, sd, t, n) in enumerate(zip(P.symbol, P.side, P.entry_utc, P.setup)):
        c = g.get((s, sd))
        if c is None:
            continue
        c = c[(c.par != parent(n))]
        if not len(c):
            continue
        dt = (c.entry_utc - t).abs().dt.total_seconds()
        j = dt.idxmin()
        if dt[j] <= 120:
            newe[i] = float(c.loc[j, "entry"])
            P.iat[i, P.columns.get_loc("tape")] = True
            P.iat[i, P.columns.get_loc("tape_setup")] = c.loc[j, "setup"]
    P["r"] = P.r - P.side * (newe - P.entry) / risk
    P["entry"] = newe
    return P


# ------------------------------------------------------------------------------------------------- live book overlay
def overlay(P, allsig=None, pool=None):
    """Drop lone entries the live account book would have blocked at that time: account halted, opposite side held
    by another setup's live lot, or >= max_lots (3) other-setup live lots open on the symbol."""
    if allsig is None:
        allsig = pd.read_parquet(HERE / "data/live_signals_allsetups.parquet")
    if pool is None:
        pool = pd.read_parquet(B / "_all_live.parquet")
    a = allsig[allsig.reason.fillna("").str.contains("halted|scaled loss limit|shock-v|^daily loss limit", regex=True)].copy()
    a["t"] = pd.to_datetime(a.ts, utc=True, format="ISO8601")
    halt = a.groupby(["account", "day"]).t.min().to_dict()
    pool = pool.copy()
    pool["eu"] = SM._utc(pool.entry_time)
    pool["xu"] = SM._utc(pool.exit_time)
    pg = {k: v for k, v in pool.groupby(["account", "date", "symbol"])}
    keep, why = [], []
    for acc, d, s, sd, t, n in zip(P.account, P.date, P.symbol, P.side, P.entry_utc, P.setup):
        h = halt.get((acc, d))
        if h is not None and t >= h:
            keep.append(False); why.append("halted"); continue
        c = pg.get((acc, d, s))
        if c is not None:
            c = c[(c.setup != n) & (c.eu <= t) & (c.xu > t)]
            if (c.side != sd).any():
                keep.append(False); why.append("opposite side held"); continue
            if len(c) >= 3:
                keep.append(False); why.append("lot cap"); continue
        keep.append(True); why.append("")
    P = P.copy()
    P["book_drop"] = why
    return P[np.array(keep)].copy(), P
