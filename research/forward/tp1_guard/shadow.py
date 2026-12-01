"""TP1 thin-opening-print guard: journal-only forward shadow (owner MCF Board 2026-12-01 "TP1 = shadow": "good for gap
downs but shadow test it over a few or more sessions"). Rule frozen 2026-12-01 - see RULE.md (sha256 in RULE.sha256).

    python research/forward/tp1_guard/shadow.py --date YYYY-MM-DD [--date ...]   # after 16:15 ET; idempotent per date
    python research/forward/tp1_guard/shadow.py --score                          # status; verdict only once >= 20 sessions

Per gap-down-family short lot of every account (the research/tp1_rework_1130 live engine: run-kind paper/live lots,
identical signals counted once) it logs the opening-print numbers and whether TP1 and TP1-T WOULD skip it. Nothing is
skipped: no order, no config, no runner input. Opening data = Alpaca SIP 09:30 1-minute bar (open = first print, VWAP,
volume) and raw SIP daily bars (prior close), read-only GETs after the close. Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]))
import fwdlib as F  # noqa: E402

OUT, DAYS = HERE / "forward.csv", HERE / "days.csv"
CACHE = HERE / ".cache"
FROZEN = "2026-12-01"
FIRST = "2026-12-02"                 # first counted session (RULE.md section 4)
SESSIONS = 20
FAM = re.compile(r"^(RW1-gapdn|RW3-gapdn|RW5-heat30-flowsell-rsi5pop-gapdn|RW7-gapdn|RW3S-gapdn|NM-MF3-qqqdn-gapdn|"
                 r"L3-gap-slope-)")
ORDER = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
COLS = ["date", "acct", "setup", "symbol", "trade_id", "entry_et", "R", "pc", "o930", "vw930", "v930", "vmed20", "gP",
        "gV", "d", "TP1", "TP1T", "dup", "frozen"]
DCOLS = ["date", "lots", "scored", "tp1_skips", "tp1t_skips", "tp1_dR", "tp1t_dR", "gap_missing", "half_day", "status",
         "frozen"]


# ------------------------------------------------------------------------------------------------ frozen masks
def masks(x: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """TP1 and TP1-T exactly as research/tp1_rework_1130/gaps.py skip_masks. Missing gP / gV -> kept."""
    miss = x.gP.isna() | x.gV.isna()
    tp1 = ((x.gP < 0) != (x.gV < 0)) | (x.d.abs() > 1.0)
    thin = x.vmed20.isna() | (x.v930 < 0.5 * x.vmed20)
    return (tp1 & ~miss).to_numpy(bool), (tp1 & thin & ~miss).to_numpy(bool)


def gap_rows(day: str, syms: list[str]) -> pd.DataFrame:
    """symbol -> pc (raw prior close), o930, vw930 (VWAP, (H+L+C)/3 when 0), v930 and vmed20 (median v930 of the 20
    prior sessions, >= 10 needed). Prior 09:30 bars are cached in .cache/m930.csv (refetched only when missing)."""
    prior = F.sessions_before(day, 20)
    CACHE.mkdir(exist_ok=True)
    cp = CACHE / "m930.csv"
    have = pd.read_csv(cp, dtype={"date": str}) if cp.exists() else pd.DataFrame(
        columns=["symbol", "date", "o930", "h930", "l930", "c930", "v930", "vw930"])
    rows = [have]
    for d in prior + [day]:
        got = set(have.symbol[have.date == d])
        need = [s for s in syms if s not in got]
        if not need:
            continue
        a = pd.Timestamp(f"{d} 09:30", tz=F.TZ).tz_convert("UTC")
        b = F.alpaca_bars(need, a.strftime("%Y-%m-%dT%H:%M:%SZ"), (a + pd.Timedelta(seconds=59)).strftime(
            "%Y-%m-%dT%H:%M:%SZ"), "1Min")
        b = b[b.ts == a]
        rows.append(pd.DataFrame({"symbol": b.symbol, "date": d, "o930": b.open, "h930": b.high, "l930": b.low,
                                  "c930": b.close, "v930": b.volume, "vw930": b.vwap}))
    m = pd.concat(rows, ignore_index=True).drop_duplicates(["symbol", "date"], keep="last")
    m.to_csv(cp, index=False)
    m = m[m.symbol.isin(syms) & m.date.isin(prior + [day])]
    med = m[m.date.isin(prior)].groupby("symbol").v930.agg(lambda s: s.median() if s.notna().sum() >= 10 else np.nan)
    today = m[m.date == day].set_index("symbol")
    dd = F.alpaca_bars(syms, prior[-1], prior[-1], "1Day")
    pc = dd[dd.date == prior[-1]].set_index("symbol").close
    out = pd.DataFrame(index=pd.Index(sorted(syms), name="symbol"))
    out["pc"] = pc
    out["o930"] = today.o930
    vw = today.vw930.where(today.vw930 > 0, (today.h930 + today.l930 + today.c930) / 3)
    out["vw930"] = vw
    out["v930"] = today.v930
    out["vmed20"] = med
    out["gP"] = (out.o930 / out.pc - 1) * 100
    out["gV"] = (out.vw930 / out.pc - 1) * 100
    out["d"] = out.gP - out.gV
    return out.reset_index()


def run(day: str, fetch: bool = True) -> dict:
    F.assert_open(day)
    F.after_close_guard(day)
    if fetch:
        F.fetch_branches()
    t = F.live_lots(day)
    if t.empty:
        drow = dict(date=day, lots=0, status="no trades", frozen=FROZEN)
        F.upsert(DAYS, DCOLS, [drow], day)
        return drow
    t = t[(t.side == -1) & t.strategy.astype(str).str.match(FAM)].copy()
    t["ord"] = t.acct.map({a: i for i, a in enumerate(ORDER)})
    t["emin"] = np.floor(t.em)
    t = t.sort_values(["ord", "em"])
    t["dup"] = t.duplicated(["date", "symbol", "strategy", "emin"]).astype(int)   # tp_live: identical signals once
    if t.empty:
        drow = dict(date=day, lots=0, status="no gap-down family shorts", frozen=FROZEN)
        F.upsert(DAYS, DCOLS, [drow], day)
        return drow
    g = gap_rows(day, sorted(t.symbol.unique()))
    x = t.merge(g, on="symbol", how="left")
    tp1, tp1t = masks(x)
    x["TP1"], x["TP1T"] = tp1.astype(int), tp1t.astype(int)
    rows = []
    for r in x.itertuples():
        mm = int(r.em) if np.isfinite(r.em) else 0
        rows.append(dict(date=day, acct=r.acct, setup=r.strategy, symbol=r.symbol, trade_id=int(r.id),
                         entry_et=f"{mm // 60:02d}:{mm % 60:02d}", R=round(r.R, 4) if np.isfinite(r.R) else "",
                         pc=r.pc, o930=r.o930, vw930=round(r.vw930, 4) if r.vw930 == r.vw930 else "", v930=r.v930,
                         vmed20=r.vmed20, gP=round(r.gP, 3) if r.gP == r.gP else "",
                         gV=round(r.gV, 3) if r.gV == r.gV else "", d=round(r.d, 3) if r.d == r.d else "",
                         TP1=r.TP1, TP1T=r.TP1T, dup=r.dup, frozen=FROZEN))
    F.upsert(OUT, COLS, rows, day)
    s = x[(x.dup == 0) & x.R.notna()]
    drow = dict(date=day, lots=len(x), scored=len(s), tp1_skips=int(s.TP1.sum()), tp1t_skips=int(s.TP1T.sum()),
                tp1_dR=round(-float(s.R[s.TP1 == 1].sum()), 3), tp1t_dR=round(-float(s.R[s.TP1T == 1].sum()), 3),
                gap_missing=int((x.gP.isna() | x.gV.isna()).sum()), half_day=int(F.is_half_day(day)),
                status="done" if x.R.notna().all() else "partial: open lots (R blank)", frozen=FROZEN)
    F.upsert(DAYS, DCOLS, [drow], day)
    return drow


# ------------------------------------------------------------------------------------------------ score
def score(start: str = FIRST, draws: int = 2000) -> dict:
    f = pd.read_csv(OUT, dtype={"date": str})
    f = f[(f.date >= start) & (f.dup == 0) & f.R.notna()].copy().reset_index(drop=True)
    ses = F.sessions_in(DAYS, start, status_col="status")
    f = f[f.date.isin(ses)].reset_index(drop=True)
    f = f.rename(columns={"setup": "strategy"})
    out = {"window": f"{start}..", "sessions": len(ses), "lots": int(len(f)), "configs_this_shadow": 2,
           "lineage_configs": 9}
    for cfg, col in (("TP1", "TP1"), ("TP1-T", "TP1T")):
        k = f[col].astype(int).to_numpy(bool)
        dR = pd.Series(np.where(k, -f.R, 0.0), index=f.index)
        per_day = dR.groupby(f.date).sum().reindex(ses, fill_value=0.0)
        sims = F.random_skip(f, k, draws=draws) if k.any() else np.zeros(1)
        obd = F.one_big_day(per_day)
        ps = F.per_setup(f, dR)
        c = dict(removed=int(k.sum()), share=round(float(k.mean()), 4) if len(k) else 0, dR=round(float(dR.sum()), 2),
                 t_day=round(F.tstat(per_day), 2), removed_avgR=round(float(f.R[k].mean()), 3) if k.any() else None,
                 kept_avgR=round(float(f.R[~k].mean()), 3) if (~k).any() else None,
                 random_mean=round(float(sims.mean()), 2), random_p95=round(float(np.percentile(sims, 95)), 2),
                 random_pct=round(float((sims < dR.sum()).mean() * 100), 1),
                 constant_cut=round(F.constant_cut(f, k), 2), **obd, setups=ps,
                 primary_dR=round(float(dR[f.acct == "primary"].sum()), 2),
                 dR_gap_down_print=round(float(dR[pd.to_numeric(f.gP, errors="coerce") < 0].sum()), 2),
                 dR_other=round(float(dR[~(pd.to_numeric(f.gP, errors="coerce") < 0)].sum()), 2))
        bars = dict(dR_pos=c["dR"] > 0, t_day=bool(c["t_day"] >= 2.1), random_p95=c["dR"] > c["random_p95"],
                    beats_constant=c["dR"] > c["constant_cut"],
                    one_big_day=bool(obd["total_wo_best"] > 0 and (obd["best_share"] or 1) < 0.5),
                    setups=ps["better"] >= ps["worse"] and ps["worst_R"] >= -3.0)
        c["bars"] = bars
        ready = len(ses) >= SESSIONS
        c["verdict"] = ("PASS" if all(bars.values()) else "FAIL") if ready else f"not scored ({len(ses)}/{SESSIONS} sessions)"
        out[cfg] = c
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    for i, d in enumerate(a.date):
        print(json.dumps(run(d, fetch=(i == 0))))
    if a.score:
        print(json.dumps(score(), indent=1, default=str))
    print("Educational only - not financial advice.")
