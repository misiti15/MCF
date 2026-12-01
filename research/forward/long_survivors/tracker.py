"""LONG-SURVIVORS tracker (owner MCF Board 2026-12-01 "REPORTS = go", item 5b; exploration findings/long_edge.md P1).
Pre-registered in RULE.md (frozen 2026-12-01). Scores the two long setups on their own live lots, 2026-11-30 .. 2026-12-28.

    python research/forward/long_survivors/tracker.py --date YYYY-MM-DD    # nightly after the close (idempotent)
    python research/forward/long_survivors/tracker.py --score              # ONCE, after the 12-28 close

Read-only (journals via git show). No setup, exit, size or assignment change. Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]))
import fwdlib as F  # noqa: E402

OUT, POOL = HERE / "forward.csv", HERE / "longs"
WINDOW = ("2026-11-30", "2026-12-28")
SETUPS = {"GEN-261020-09": "GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long",
          "CWT14-orl-p10-long-WB5": "CWT14-failbrk-orl-p10-long-WB5"}
COLS = ["date", "key", "acct", "setup", "trade_id", "symbol", "entry_et", "R", "status"]


def run(day: str, fetch: bool = True) -> int:
    F.assert_open(day)
    if fetch:
        F.fetch_branches()
    t = F.live_lots(day)
    if t.empty:
        F.upsert(OUT, COLS, [dict(date=day, key="", status="no trades")], day)
        return 0
    nongy = t[(t.acct != "graveyard") & (t.side == 1) & t.R.notna()]
    POOL.mkdir(exist_ok=True)
    nongy[["date", "acct", "strategy", "symbol", "R"]].to_csv(POOL / f"{day}.csv.gz", index=False)
    rows = []
    for key, name in SETUPS.items():
        # the scoreboard follows the setup wherever it trades (ODB3-G102009 may move it); copies with a suffix are not it
        g = t[t.strategy.astype(str) == name]
        for r in g.itertuples():
            m = int(r.em) if np.isfinite(r.em) else 0
            rows.append(dict(date=day, key=key, acct=r.acct, setup=r.strategy, trade_id=int(r.id), symbol=r.symbol,
                             entry_et=f"{m // 60:02d}:{m % 60:02d}", R=round(r.R, 4) if np.isfinite(r.R) else "",
                             status="done" if np.isfinite(r.R) else "open"))
        if g.empty:
            rows.append(dict(date=day, key=key, status="no lots"))
    F.upsert(OUT, COLS, rows, day)
    return len(rows)


def score(draws: int = 2000, seed: int = 1201) -> dict:
    now = pd.Timestamp.now(tz=F.TZ)
    if (str(now.date()), now.hour) < (WINDOW[1], 17):
        raise SystemExit(f"LONG-SURVIVORS is scored once, after the close on {WINDOW[1]}")
    f = pd.read_csv(OUT, dtype={"date": str})
    f = f[(f.date >= WINDOW[0]) & (f.date <= WINDOW[1])]
    ses = sorted(f.date.unique())
    pool = pd.concat([pd.read_csv(p, dtype={"date": str}) for p in sorted(POOL.glob("*.csv.gz"))], ignore_index=True)
    pool = pool[(pool.date >= WINDOW[0]) & (pool.date <= WINDOW[1])]
    rng = np.random.default_rng(seed)
    out = {"window": f"{WINDOW[0]}..{WINDOW[1]}", "sessions": len(ses)}
    for key in SETUPS:
        g = f[(f.key == key) & pd.to_numeric(f.R, errors="coerce").notna()].copy()
        g["R"] = g.R.astype(float)
        per = g.groupby("date").R.sum()
        n_day = g.groupby("date").size()
        best = per.idxmax() if len(per) else None
        wo = g[g.date != best].R.mean() if best and len(g[g.date != best]) else float("nan")
        sims = []
        for _ in range(draws):
            s = []
            for d, n in n_day.items():
                p = pool[pool.date == d].R.to_numpy()
                if len(p):
                    s.append(rng.choice(p, min(n, len(p)), replace=False))
            sims.append(np.concatenate(s).mean() if s else np.nan)
        sims = np.array(sims, float)
        avg = float(g.R.mean()) if len(g) else float("nan")
        tday = F.tstat(per)
        share = float(per.max() / per.sum()) if len(per) and per.sum() > 0 else None
        res = dict(lots=int(len(g)), sessions_traded=int(per.size), total_R=round(float(g.R.sum()), 2),
                   avg_R=round(avg, 3), avg_R_wo_best_day=round(float(wo), 3), best_day=best,
                   best_day_share=round(share, 2) if share is not None else None, t_day=round(tday, 2),
                   random_p95=round(float(np.nanpercentile(sims, 95)), 3) if np.isfinite(sims).any() else None,
                   accounts=sorted(g.acct.unique()))
        bars = dict(wo_best=bool(wo > 0.05), best_share=bool(share is not None and share < 0.35),
                    t_day=bool(tday == tday and tday >= 2.0),
                    above_random_p95=bool(res["random_p95"] is not None and avg > res["random_p95"]),
                    sessions=bool(per.size >= 11))
        res["bars"] = bars
        res["verdict"] = "PASS" if all(bars.values()) else ("FAIL (follows the normal low-rep rotation)"
                                                            if not wo > 0 else "no pass (not failed: avg R w/o best day > 0)")
        out[key] = res
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    for i, d in enumerate(a.date):
        print(d, run(d, fetch=(i == 0)), "rows")
    if a.score:
        print(json.dumps(score(), indent=1, default=str))
    print("Educational only - not financial advice.")
