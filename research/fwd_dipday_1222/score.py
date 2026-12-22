"""FWD-1221 scoring step for the dip-day forward log (rule frozen 2026-11-16, research/forward/dip_day/RULE.md).

    python research/fwd_dipday_1222/score.py --journals DIR

DIR holds <data-branch>.db copies of the ten intraday journals (git show origin/<branch>:journal.db). Re-pulls the
family trades for every logged date (run_id 1), checks them against forward.csv and the LR8 cost basis, then scores the
frozen pass bar ONCE and writes out/score.json + out/*.csv. Research only. Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
LOG = ROOT / "research/forward/dip_day"
FAMILY = r"^(IDX\d|LD\d|NM-ETF-late-dip)"
BRANCHES = {"primary": "mcf-data", "ondeck": "mcf-data-testing", "testing_a": "mcf-data-testing2",
            "graveyard": "mcf-data-graveyard", "gen": "mcf-data-gen", "testing_b": "mcf-data-explore1",
            "testing_c": "mcf-data-livelab", "testing_d": "mcf-data-testingd", "testing_e": "mcf-data-testinge",
            "testing_f": "mcf-data-testingf"}


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))


def tstat(x):
    x = np.asarray(x, float)
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 1 and x.std(ddof=1) > 0 else float("nan")


def family(s: str) -> str:
    return "IDX" if s.startswith("IDX") else "LD" if s.startswith("LD") else "NM-ETF-late-dip"


def repull(jdir: Path, days: pd.DataFrame) -> pd.DataFrame:
    dates = list(days.date)
    rows = []
    for acct, br in BRANCHES.items():
        c = sqlite3.connect(jdir / f"{br}.db")
        q = ("select date, strategy, symbol, side, entry_time, entry, stop, target, exit, shares, pnl, pnl_adj, "
             f"exit_reason from trades where run_id = 1 and date in ({','.join('?' * len(dates))})")
        df = pd.read_sql(q, c, params=dates)
        c.close()
        df = df[df.strategy.str.match(FAMILY)].assign(account=acct)
        rows.append(df)
    t = pd.concat(rows, ignore_index=True)
    t["date"] = t.date.astype(str).str[:10]
    t = t.merge(days[["date", "day_type"]], on="date", how="left")
    risk = (t.entry - t.stop).abs() * t.shares.abs()
    t["R"] = np.where(risk > 0, t.pnl_adj / risk, np.nan)
    return t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--journals", required=True)
    a = ap.parse_args()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    days = pd.read_csv(LOG / "days.csv")
    days = days[days.day_type.isin(["DIP", "OTHER"])]
    t = repull(Path(a.journals), days)

    # --- check 1: re-pull vs forward.csv (the log)
    f = pd.read_csv(LOG / "forward.csv")
    f = f[pd.to_numeric(f.R, errors="coerce").notna()]
    key = ["date", "account", "strategy", "symbol", "entry_time"]
    m = t.merge(f[key + ["R"]].rename(columns={"R": "R_log"}), on=key, how="outer", indicator=True)
    chk = dict(log_rows=int(len(f)), repull_rows=int(t.R.notna().sum()),
               only_in_log=int((m._merge == "right_only").sum()), only_in_journal=int((m._merge == "left_only").sum()),
               max_abs_R_diff=float((m.R - m.R_log).abs().max()) if (m._merge == "both").any() else None)
    m[m._merge != "both"].to_csv(out / "log_vs_journal_diff.csv", index=False)

    # --- check 2: LR8 basis = booked pnl_adj on every row (all dates >= 2026-11-12)
    from mcf.costs import cost_r_lr8
    from mcf.config import load_config
    tt = t.copy()
    tt["r_multiple"] = tt.R
    try:
        lr8 = cost_r_lr8(tt, load_config())
        chk["lr8_max_abs_diff_R"] = float((lr8 - tt.R).abs().max())
    except Exception as e:  # report, do not hide
        chk["lr8_check_error"] = repr(e)
    t = t[t.R.notna()].copy()
    t["family"] = t.strategy.map(family)
    t.to_csv(out / "trades_scored.csv", index=False)

    D, O = t[t.day_type == "DIP"], t[t.day_type == "OTHER"]
    n_dip_days = int((days.day_type == "DIP").sum())
    diff = D.R.mean() - O.R.mean()
    wt = welch(D.R, O.R)
    dday = D.groupby("date").R.sum().sort_values(ascending=False)
    best = dday.index[0]
    D_wo = D[D.date != best]
    D_wo2 = D[~D.date.isin(dday.index[:2])]
    c1, c2, c3 = diff > 0, wt >= 1.5, D_wo.R.mean() > O.R.mean()
    verdict = "PASS" if (c1 and c2 and c3) else "FAIL"

    # day-clustered: per-session mean R (sessions with >= 1 family trade)
    sm = t.groupby(["date", "day_type"]).R.mean().reset_index()
    sD, sO = sm[sm.day_type == "DIP"].R, sm[sm.day_type == "OTHER"].R
    fam = []
    for g, x in t.groupby("family"):
        xd, xo = x[x.day_type == "DIP"].R, x[x.day_type == "OTHER"].R
        fam.append(dict(family=g, dip_n=len(xd), dip_avgR=round(xd.mean(), 4) if len(xd) else None,
                        other_n=len(xo), other_avgR=round(xo.mean(), 4) if len(xo) else None,
                        diff=round(xd.mean() - xo.mean(), 4) if len(xd) and len(xo) else None,
                        welch_t=round(welch(xd, xo), 2),
                        dip_days_traded=int(xd.groupby(x.date).size().shape[0]),
                        other_days_traded=int(xo.groupby(x.date).size().shape[0])))
    pd.DataFrame(fam).to_csv(out / "by_family.csv", index=False)
    by_strat = t.groupby(["strategy", "day_type"]).R.agg(["count", "mean", "sum"]).round(4)
    by_strat.to_csv(out / "by_setup.csv")
    sm.round(4).to_csv(out / "by_session.csv", index=False)
    r4 = lambda v: None if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), 4)
    res = dict(
        source="Live (run_id 1, ten intraday journals), journal pnl_adj = LR8 basis; sessions 2026-11-13..2026-12-21",
        sessions=int(len(days)), dip_days=n_dip_days, other_days=int((days.day_type == "OTHER").sum()),
        dip_trades=int(len(D)), other_trades=int(len(O)),
        dip_avgR=r4(D.R.mean()), other_avgR=r4(O.R.mean()), diff=r4(diff), welch_t=r4(wt),
        best_dip_day=best, best_dip_day_R=r4(dday.iloc[0]), best_dip_day_share=r4(dday.iloc[0] / D.R.sum()),
        dip_total_R=r4(D.R.sum()), other_total_R=r4(O.R.sum()),
        dip_avgR_wo_best_day=r4(D_wo.R.mean()), dip_avgR_wo_top2_days=r4(D_wo2.R.mean()),
        other_avgR_wo_best_day=r4(O[O.date != O.groupby("date").R.sum().idxmax()].R.mean()),
        day_t_dip_sessions=r4(tstat(sD)), day_t_other_sessions=r4(tstat(sO)),
        day_clustered_welch_t_diff=r4(welch(sD, sO)), dip_sessions_traded=int(len(sD)),
        other_sessions_traded=int(len(sO)),
        bar=dict(diff_gt_0=bool(c1), welch_t_ge_1_5=bool(c2), dip_wo_best_gt_other=bool(c3)), verdict=verdict,
        checks=chk, configurations_tried=1)
    (out / "score.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))
    print(pd.DataFrame(fam).to_string(index=False))
    print("Educational only - not financial advice.")


if __name__ == "__main__":
    main()
