"""OV-02 "Does form persist?" (PREREG.md): does a setup's recent R predict its next 1 / 5 sessions?
Live = all 10 journals (run_id=1, LR8 R after costs, identical signals once; mcf.report.c20.read_journals via
OV-01/common.py). 2-year backtest = WB-TOP30-1204 parent run (bench10 engine), 58 setups, locked block absent.
    python research/overnight_1207/OV-02/form.py -> research/overnight_1207/OV-02/results_raw.json
Educational only - not financial advice."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "OV-01"))
import common as CM  # noqa: E402

LOOKS = ["L1", "L3", "L5", "L10", "WEEK", "ALL"]
HS = (1, 5)
MIN_FEAT, MIN_TGT, MIN_SETUPS = 3, 1, 8


def tstat(x) -> tuple[float, float, int]:
    x = np.asarray([v for v in x if v is not None and np.isfinite(v)], float)
    n = len(x)
    if n < 3 or x.std(ddof=1) == 0:
        return (float(x.mean()) if n else float("nan")), 0.0, n
    return float(x.mean()), float(x.mean() / (x.std(ddof=1) / math.sqrt(n))), n


def mats(df: pd.DataFrame):
    g = df.groupby(["setup", "date"])["r"].agg(["size", "sum"])
    cal = sorted(df["date"].unique())
    R = g["sum"].unstack("date").reindex(columns=cal).fillna(0.0)
    N = g["size"].unstack("date").reindex(columns=cal).fillna(0).astype(float)
    return cal, R, N


def window(cR, cN, lo, hi):
    """sum over sessions lo..hi inclusive (column indices) from cumulative matrices (cR[:, k] = sum of 0..k)."""
    r = cR[:, hi] - (cR[:, lo - 1] if lo > 0 else 0.0)
    n = cN[:, hi] - (cN[:, lo - 1] if lo > 0 else 0.0)
    return r, n


def spearman(a, b):
    ra, rb = pd.Series(a).rank().values, pd.Series(b).rank().values
    if ra.std() == 0 or rb.std() == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def persistence(df: pd.DataFrame, seed: int = 11) -> dict:
    cal, R, N = mats(df)
    cR, cN = R.values.cumsum(1), N.values.cumsum(1)
    wk = pd.to_datetime(pd.Series(cal))
    wk = (wk - pd.to_timedelta(wk.dt.weekday, unit="D")).dt.strftime("%Y-%m-%d").values
    T = len(cal)
    rng = np.random.default_rng(seed)
    out, ic_store = {}, {}
    for H in HS:
        dates = range(0, T - H) if H == 1 else range(0, T - H, H)
        for L in LOOKS:
            ics, sprd, shuf, used = [], [], [], []
            for i in dates:
                if L == "ALL":
                    lo = 0
                elif L == "WEEK":
                    lo = int(np.argmax(wk == wk[i]))
                else:
                    lo = max(0, i - int(L[1:]) + 1)
                if L not in ("ALL", "WEEK") and i - int(L[1:]) + 1 < 0:
                    ics.append(None); sprd.append(None); continue
                fr, fn = window(cR, cN, lo, i)
                tr, tn = window(cR, cN, i + 1, i + H)
                ok = (fn >= MIN_FEAT) & (tn >= MIN_TGT)
                if ok.sum() < MIN_SETUPS:
                    ics.append(None); sprd.append(None); continue
                f, y, yr, yn = fr[ok] / fn[ok], tr[ok] / tn[ok], tr[ok], tn[ok]
                ics.append(spearman(f, y))
                shuf.append(spearman(rng.permutation(f), y))
                q = max(1, int(round(ok.sum() * 0.2)))
                o = np.argsort(f)
                top, bot = o[-q:], o[:q]
                sprd.append(float(yr[top].sum() / yn[top].sum() - yr[bot].sum() / yn[bot].sum()))
                used.append(int(ok.sum()))
            ic_store[(L, H)] = ics
            m, t, n = tstat(ics)
            sm, st, _ = tstat(sprd)
            shm, sht, _ = tstat(shuf)
            out[f"{L}|H{H}"] = {"mean_ic": round(m, 4), "ic_t": round(t, 2), "dates": n,
                                "pos_ic_share": round(float(np.mean([v > 0 for v in ics if v is not None and np.isfinite(v)])), 3) if n else None,
                                "q_spread_r": round(sm, 4), "q_spread_t": round(st, 2),
                                "shuffled_ic": round(shm, 4), "shuffled_ic_t": round(sht, 2),
                                "median_setups_per_date": int(np.median(used)) if used else 0}
        for L in LOOKS[:-1]:
            a, b = ic_store[(L, H)], ic_store[("ALL", H)]
            d = [x - y for x, y in zip(a, b) if x is not None and y is not None and np.isfinite(x) and np.isfinite(y)]
            m, t, n = tstat(d)
            out[f"{L}|H{H}"]["ic_minus_ALL"] = {"mean": round(m, 4), "t": round(t, 2), "dates": n}
    return {"sessions": T, "setups": int(R.shape[0]), "first": cal[0], "last": cal[-1], "configs": out}


def events(df: pd.DataFrame) -> dict:
    d = df.groupby(["setup", "date"])["r"].agg(["size", "sum"]).reset_index().sort_values(["setup", "date"])
    res = {}
    for name, cond in (("after_minus2R_day", lambda s: s <= -2.0), ("after_plus5R_day", lambda s: s >= 5.0)):
        rows = []
        for s, g in d.groupby("setup"):
            g = g.reset_index(drop=True)
            totR, totN = g["sum"].sum(), g["size"].sum()
            for i in range(len(g) - 1):
                if cond(g.at[i, "sum"]):
                    nx = g.iloc[i + 1]
                    rest_n = totN - nx["size"]
                    if rest_n <= 0:
                        continue
                    own = (totR - nx["sum"]) / rest_n
                    rows.append({"date": g.at[i, "date"], "setup": s, "next_avg": nx["sum"] / nx["size"],
                                 "own_avg": own, "diff": nx["sum"] / nx["size"] - own, "next_r": nx["sum"],
                                 "next_n": int(nx["size"])})
        e = pd.DataFrame(rows)
        if not len(e):
            res[name] = {"events": 0}
            continue
        per_date = e.groupby("date")["diff"].mean()
        m, t, n = tstat(per_date.values)
        res[name] = {"events": int(len(e)), "event_dates": n, "setups": int(e["setup"].nunique()),
                     "mean_next_avg_r": round(float(e["next_avg"].mean()), 4),
                     "mean_own_avg_r": round(float(e["own_avg"].mean()), 4),
                     "mean_diff_r_per_trade": round(float(e["diff"].mean()), 4),
                     "date_clustered_diff": round(m, 4), "date_clustered_t": round(t, 2),
                     "next_session_green_share": round(float((e["next_r"] > 0).mean()), 3),
                     "next_session_le_minus2R_share": round(float((e["next_r"] <= -2).mean()), 3)}
    return res


if __name__ == "__main__":
    live = CM.live_trades()
    L = pd.DataFrame({"setup": live["strategy"].astype(str), "date": live["date"].astype(str).str[:10],
                      "r": live["r"].astype(float)})
    b = pd.read_pickle(CM.CACHE / "bt2y.pkl")
    assert not b["date"].between(*CM.LOCK).any()
    B = b[["setup", "date", "r"]].copy()
    out = {"live": {"source": "Live (10 journals incl. Graveyard, run_id=1, LR8 R after costs, identical signals once)",
                    **persistence(L), "events": events(L)},
           "bt2y": {"source": "2-year backtest (WB-TOP30-1204 parent run, bench10 engine, LR8 + borrow; 58 setups)",
                    **persistence(B), "events": events(B)}}
    (HERE / "results_raw.json").write_text(json.dumps(out, indent=1, default=str))
    for s in ("live", "bt2y"):
        print("==", s, out[s]["sessions"], out[s]["setups"])
        for k, v in out[s]["configs"].items():
            print(k, v)
        for k, v in out[s]["events"].items():
            print(k, v)
