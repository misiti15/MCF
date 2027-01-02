"""GW1 green-day anatomy: per-session table for CAND10 / AH / AHG / LONG / SHORT (Live, LR8 R after costs).

    PYTHONPATH=<witis4 checkout> python build.py <journal_dir> <spy_dec.parquet> <primary_candidates.json> <out_dir>

journal_dir holds j.db (Testing H), j-testing.db (G), j-testing2.db (A), j-explore1.db (B), j-livelab.db (C),
j-testingd.db (D), j-testinge.db (E), j-testingf.db (F), j-gen.db (Gen): `git show origin/mcf-data<suffix>:journal.db`.
Educational only - not financial advice.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.report import c20 as C20
from mcf.report import primary_candidates as PC

ACCTS = {"": "primary", "-testing": "testing", "-testing2": "testing2", "-explore1": "explore1",
         "-livelab": "livelab", "-testingd": "testingd", "-testinge": "testinge", "-testingf": "testingf",
         "-gen": "gen"}
LAB = PC.LABELS
START, END = "2026-12-02", "2026-12-31"
WINDOWS = [("0930-1000", 570, 600), ("1000-1100", 600, 660), ("1100-1200", 660, 720), ("1200-1300", 720, 780),
           ("1300-1400", 780, 840), ("1400-1600", 840, 961)]


def load(jdir: Path) -> pd.DataFrame:
    cfg = load_config()
    out = []
    for suf, acct in ACCTS.items():
        con = sqlite3.connect(jdir / f"j{suf}.db")
        x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, "
                        "exit_reason, meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND "
                        "exit_time IS NOT NULL", con)
        con.close()
        x["account"] = acct
        out.append(x)
    t = pd.concat(out, ignore_index=True)
    t["date"] = t["date"].astype(str).str[:10]
    t["r"] = cost_r_lr8(t, cfg).astype(float)
    t = t[t["r"].notna()].copy()
    et = pd.to_datetime(t["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
    t["emin"] = et.dt.hour * 60 + et.dt.minute
    t["stopx"] = t["exit_reason"].astype(str).str.contains("stop|breakeven", regex=True) & \
        ~t["exit_reason"].astype(str).str.contains("timestop")
    return t


def dedupe(t: pd.DataFrame) -> pd.DataFrame:
    k = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"].astype(str).str[:16]
    return t.loc[~k.duplicated()].copy()


def spy_feats(spy: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for d, g in spy.groupby(spy.index.date):
        g = g.between_time("09:30", "15:59")
        if len(g) < 100:
            continue
        o = g["open"].iloc[0]
        first = g.between_time("09:30", "09:49")
        c950 = g.loc[:g.index[0].replace(hour=9, minute=49)]["close"].iloc[-1]
        c1300 = g.loc[:g.index[0].replace(hour=12, minute=59)]["close"].iloc[-1]
        cl = g["close"].iloc[-1]
        rows.append({"date": str(d), "spy_950_state": 100 * (c950 / o - 1),
                     "spy_rng_0930_0950": 100 * (first["high"].max() - first["low"].min()) / o,
                     "spy_950_1300": 100 * (c1300 / c950 - 1), "spy_1300_close": 100 * (cl / c1300 - 1),
                     "spy_day": 100 * (cl / o - 1), "spy_last_bar": str(g.index[-1].time())})
    return pd.DataFrame(rows).set_index("date")


def session_table(t: pd.DataFrame, days: list[str], name: str) -> pd.DataFrame:
    rows = []
    for d in days:
        g = t[t["date"] == d]
        r = {"book": name, "date": d, "R": g["r"].sum(), "lots": len(g), "stops": int(g["stopx"].sum()),
             "net_side": ((g["side"] > 0).sum() - (g["side"] < 0).sum()) / len(g) if len(g) else np.nan,
             "long_R": g.loc[g["side"] > 0, "r"].sum(), "short_R": g.loc[g["side"] < 0, "r"].sum(),
             "n_setups": g["strategy"].nunique()}
        r["stop_share"] = r["stops"] / len(g) if len(g) else np.nan
        for w, a, b in WINDOWS:
            r["R_" + w] = g.loc[(g["emin"] >= a) & (g["emin"] < b), "r"].sum()
        by = g.groupby("strategy")["r"].sum().sort_values(ascending=r["R"] < 0)
        r["top3"] = "; ".join(f"{s[:48]} {v:+.1f}" for s, v in by.head(3).items())
        rows.append(r)
    return pd.DataFrame(rows)


def main(jdir, spyp, pcp, outd):
    jdir, outd = Path(jdir), Path(outd)
    outd.mkdir(parents=True, exist_ok=True)
    t = load(jdir)
    days = sorted(d for d in t["date"].unique() if START <= d <= END)
    spy = pd.read_parquet(spyp)
    sf = spy_feats(spy)
    # CAND: card rule - non-Graveyard lots (all history for the rebuilt nights), identical signals once
    pcd = json.load(open(pcp))
    lots_all = C20.lots_frame(dedupe(t))
    books = {}
    memb_how = {}
    for n in (5, 8, 10, 12):
        mem, how = PC.pit_members(lots_all, n, assign=None, log=pcd["membership_log"], start=START)
        dd = dedupe(t)
        sel = dd[[s in set(mem.get(d, [])) for s, d in zip(dd["strategy"], dd["date"])]]
        books[f"CAND{n}"] = sel
        memb_how[n] = {d: (how.get(d), mem.get(d)) for d in days}
    ah = t[t["account"] != "gen"]
    books.update({"AH": ah, "AHG": t, "LONG": ah[ah["side"] > 0], "SHORT": ah[ah["side"] < 0]})
    tabs = []
    for nm, b in books.items():
        st = session_table(b, days, nm).set_index("date").join(sf).reset_index()
        st["cand_membership"] = [memb_how[10][d][0] if nm.startswith("CAND") else "" for d in st["date"]]
        tabs.append(st)
    allt = pd.concat(tabs, ignore_index=True)
    allt.to_csv(outd / "sessions.csv", index=False, float_format="%.4f")
    # setup-day panel for F2 / concentration
    panel = []
    for nm in ("CAND10", "AH", "LONG", "SHORT", "AHG"):
        b = books[nm]
        b = b[(b["date"] >= START) & (b["date"] <= END)]
        p = b.groupby(["date", "strategy"]).agg(R=("r", "sum"), lots=("r", "size"),
                                                side=("side", "mean")).reset_index()
        p["book"] = nm
        panel.append(p)
    pd.concat(panel).to_csv(outd / "setup_day.csv", index=False, float_format="%.4f")
    json.dump({str(k): {d: v[0] for d, v in m.items()} for k, m in memb_how.items()},
              open(outd / "membership_how.json", "w"), indent=1)
    print(len(days), "sessions", days[0], days[-1])


if __name__ == "__main__":
    main(*sys.argv[1:5])
