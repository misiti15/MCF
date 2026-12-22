"""earnings_cal_1222 step 5 (PREREG.md): re-score round 1's H3 NEWS-DRIFT short (research/bdi/upshort_1222/score.py,
imported UNCHANGED: its month() / dstat()) on frames rebuilt for 2026-03..12 (rebuild_frames.py), sessions
2026-05-01..2026-12-21, split by the drop session's news: EARN / OTHER-NEWS / NO-NEWS.
Label: 2-year screen engine, rebuilt frames (lab exits, prod_r + 1.2 bp borrow). Locked block never in range.
    python research/earnings_cal_1222/score_split.py <scratch>    -> split_results.csv, split_results.json
Educational only - not financial advice."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
S = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from mcf.execution.market_calendar import next_trading_day  # noqa: E402
from research.history2y import lib  # noqa: E402

lib.DATA = S / "hist"                                   # rebuilt frames + daily.parquet (scratch)
sys.argv = [sys.argv[0], str(S / "r1_scratch")]         # round-1 score.py reads its scratch dir from argv[1]
spec = importlib.util.spec_from_file_location("r1", ROOT / "research" / "bdi" / "upshort_1222" / "score.py")
r1 = importlib.util.module_from_spec(spec); sys.modules["r1"] = r1; spec.loader.exec_module(r1)

FIRST_SCORED, LAST_SCORED = "2026-05-01", "2026-12-21"
PRIMARY = "H3 NEWS-DRIFT prior<=-4.0 t05s1"


def boot_diff(x: pd.DataFrame, col: str, n=2000, seed=1222):
    """Day-block bootstrap of mean(col | EARN) - mean(col | not EARN); returns (diff, lo5, hi95)."""
    rng = np.random.default_rng(seed)
    g = x.groupby("date")
    days = list(g.groups)
    agg = pd.DataFrame({"se": g.apply(lambda y: y.loc[y.earn, col].sum()), "ne": g.apply(lambda y: int(y.earn.sum())),
                        "so": g.apply(lambda y: y.loc[~y.earn, col].sum()), "no": g.apply(lambda y: int((~y.earn).sum()))})
    a = agg.to_numpy(float)
    d0 = a[:, 0].sum() / max(a[:, 1].sum(), 1) - a[:, 2].sum() / max(a[:, 3].sum(), 1)
    out = []
    for _ in range(n):
        b = a[rng.integers(0, len(days), len(days))].sum(0)
        if b[1] and b[3]:
            out.append(b[0] / b[1] - b[2] / b[3])
    if not out:
        return np.nan, np.nan, np.nan
    return round(float(d0), 4), round(float(np.percentile(out, 5)), 4), round(float(np.percentile(out, 95)), 4)


def main():
    ms = [m for m in lib.months() if "2026-05" <= m <= "2026-12"]
    from multiprocessing import Pool
    with Pool(3) as p:
        res = p.map(r1.month, ms)
    T = pd.concat([a for a, _ in res], ignore_index=True)
    T = T[T.cfg.str.startswith("H3") & (T.date.astype(str) >= FIRST_SCORED) & (T.date.astype(str) <= LAST_SCORED)].copy()
    T["day"] = np.select([T.spy950c > 0.3, T.spy950c < -0.3], ["up", "down"], "flat")
    T["P"] = T.date.map(lambda d: next_trading_day(d, -1).isoformat())
    T["P1"] = T.P.map(lambda d: next_trading_day(d, -1).isoformat())
    C = pd.read_csv(HERE / "earnings_calendar.csv")
    ek = set(zip(C.symbol, C.reaction_date))
    N = pd.read_csv(HERE / "news_daily.csv.gz")
    nk = set(zip(N.loc[N.n_news > 0, "symbol"], N.loc[N.n_news > 0, "session"]))
    T["earn"] = np.array([(s, p) in ek for s, p in zip(T.symbol, T.P)], bool)
    T["earn_wide"] = T.earn.to_numpy() | np.array([(s, p) in ek for s, p in zip(T.symbol, T.P1)], bool)
    T["news"] = np.array([(s, p) in nk for s, p in zip(T.symbol, T.P)], bool)
    T["grp"] = np.where(T.earn, "EARN", np.where(T.news, "OTHER-NEWS", "NO-NEWS"))
    T["ex"] = T.r - T.base
    T.to_parquet(S / "split_trades.parquet")
    rows = []
    for c, x in T.groupby("cfg", sort=False):
        for grp, y in [("ALL", x), ("EARN", x[x.earn]), ("NOT-EARN", x[~x.earn]), ("OTHER-NEWS", x[x.grp == "OTHER-NEWS"]),
                       ("NO-NEWS", x[x.grp == "NO-NEWS"]), ("EARN-WIDE", x[x.earn_wide]), ("NOT-EARN-WIDE", x[~x.earn_wide])]:
            row = {"cfg": c, "group": grp}
            row.update(r1.dstat(y) if len(y) else {"n": 0})
            if len(y) > 2:
                day = y.groupby("date").r.sum().sort_values()
                row["wo_top2"] = round(float(y[~y.date.isin(day.index[-2:])].r.mean()), 4)
                up = y[y.day == "up"]
                row["up_n"], row["up_avg"] = len(up), round(float(up.r.mean()), 4) if len(up) else None
            rows.append(row)
        dr, lo, hi = boot_diff(x, "r")
        de, elo, ehi = boot_diff(x, "ex")
        rows.append({"cfg": c, "group": "EARN minus NOT-EARN", "avg": dr, "boot90_lo": lo, "boot90_hi": hi,
                     "excess": de, "excess_boot90_lo": elo, "excess_boot90_hi": ehi})
    R = pd.DataFrame(rows)
    R.to_csv(HERE / "split_results.csv", index=False)
    p = R[(R.cfg == PRIMARY)]
    d = p[p.group == "EARN minus NOT-EARN"].iloc[0]
    ne = int(p[p.group == "EARN"].n.iloc[0])
    verdict = ("NOT SCORABLE" if not np.isfinite(d.excess_boot90_lo) else "EARNINGS CARRIES THE EDGE" if d.excess >= 0.05 and d.excess_boot90_lo > 0 and ne >= 100 else
               "NO DIFFERENCE" if d.excess_boot90_lo <= 0 <= d.excess_boot90_hi else "DIFFERENT BUT BELOW THE BAR")
    (HERE / "split_results.json").write_text(json.dumps({
        "note": "Educational only - not financial advice. 2-year screen engine on rebuilt frames (lab exits, prod_r + 1.2 bp "
                "borrow), sessions 2026-05-01..2026-12-21; locked block never in range.",
        "primary": PRIMARY, "verdict_primary": verdict, "sessions": int(T.date.nunique()),
        "trades_by_cfg": T.cfg.value_counts().to_dict()}, indent=1))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(R[[c for c in ["cfg", "group", "n", "sess", "avg", "wo_best", "wo_top2", "t", "excess", "excess_t", "up_n", "up_avg",
                         "best_share", "boot90_lo", "boot90_hi", "excess_boot90_lo", "excess_boot90_hi"] if c in R]].to_string(index=False))
    print("primary verdict:", verdict)


if __name__ == "__main__":
    main()
