"""TOP30 missed-signal log (owner decision 2026-12-01: "log the missed signals... but not record ghost data or simulated
data as live looks"). Report only, SIMULATED, kept apart from every live figure.

Nightly: every SKIPPED live signal (journal run 1, status 'skipped') of the top-30 setups by C20 (docs/live/c20.json
top_c20, research rule), with its skip reason and a what-if R after LIVE-L costs where the runner's what-if run (journal run
kind 'whatif': PaperRunner.what_if replays each signal not taken on the day's 1-minute bars with backtest costs) has it.
LIVE-L = the backtest costs (1c + 1 bp a side, +2c on stops, none on target exits) plus what the research basis adds
(research/ultimate_1119/top10/bench10.py add_r): the time-of-day entry multiplier (mcf.research.gates.tod_cost_mult), x3
on names under $5 and 1.2 bp borrow on shorts. A signal without a what-if row (no 1-minute path) is logged without R.

Files (never read by the leaderboard, the live stats or the daily post):
  research/missed_top30/<day>.csv   one row per skipped signal
  docs/live/missed_whatif.json      the "Missed (what-if)" figure on the dashboard (last session + since start)
Educational only - not financial advice."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ..research.gates import tod_cost_mult
from .playing_time import classify

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "research" / "missed_top30"
OUT = ROOT / "docs" / "live" / "missed_whatif.json"
START = "2026-12-01"
TOP = 30
BORROW = 1.2e-4
LABEL = "Missed (what-if)"
DISCLAIMER = "Educational only — not financial advice."
COLS = ["day", "account", "setup", "c20_rank", "symbol", "side", "ts", "bucket", "reason", "whatif_r", "whatif_r_backtest",
        "exit_reason"]


def livel_r(w: pd.DataFrame) -> pd.Series:
    """What-if R after LIVE-L costs: the what-if row's R (backtest costs) less the LIVE-L extras, per 1R of risk."""
    if not len(w):
        return pd.Series(dtype=float)
    side = w["side"].astype(float)
    entry, ex, stop = w["entry"].astype(float), w["exit"].astype(float), w["stop"].astype(float)
    risk = (entry - stop).abs()
    et = pd.to_datetime(w["entry_time"], utc=True, errors="coerce").dt.tz_convert("America/New_York")
    tod = (et.dt.hour * 100 + et.dt.minute).fillna(1200).to_numpy()
    why = w["exit_reason"].astype(str).str.replace(r"^scaled\+", "", regex=True)
    base_e = 0.01 + entry * 1e-4
    base_x = np.where(why == "target", 0.0, 0.01 + ex * 1e-4) + np.where(why == "stop", 0.02, 0.0)
    tier = np.where(entry < 5.0, 3.0, 1.0)
    mult = tod_cost_mult(tod)
    extra = base_e * (tier * mult - 1.0) + base_x * (tier - 1.0) + np.where(side < 0, BORROW * entry, 0.0)
    r = w["r_multiple"].astype(float) - extra / risk.where(risk > 0)
    return r


def _meta(meta: pd.Series) -> tuple[pd.Series, pd.Series]:
    m = meta.fillna("").astype(str)
    return m.str.extract(r"status=([^;]*)")[0].fillna(""), m.str.extract(r"why=(.*)$")[0].fillna("")


def log_rows(skipped: pd.DataFrame, whatif: pd.DataFrame, top: list[str], day: str) -> pd.DataFrame:
    """One row per skipped signal of a top-30 setup on `day`, matched in time order to the what-if run's rows of the same
    account / setup / symbol / reason (status 'skipped')."""
    rank = {s: i + 1 for i, s in enumerate(top[:TOP])}
    s = skipped[(skipped["day"].astype(str).str[:10] == day) & skipped["strategy"].isin(rank)].copy() if len(skipped) else skipped
    if s is None or not len(s):
        return pd.DataFrame(columns=COLS)
    s["reason"] = s["reason"].fillna("").astype(str)
    s = s.sort_values(["account", "strategy", "symbol", "ts"], kind="mergesort")
    s["k"] = s["account"] + "|" + s["strategy"] + "|" + s["symbol"] + "|" + s["reason"]
    s["i"] = s.groupby("k").cumcount()
    w = whatif[whatif["date"].astype(str).str[:10] == day].copy() if len(whatif) else pd.DataFrame()
    if len(w):
        st, why = _meta(w["meta"])
        w = w[(st == "skipped").values].copy()
        w["reason"] = why[(st == "skipped").values].values
    if len(w):
        w["whatif_r"] = livel_r(w).values
        w = w.sort_values(["account", "strategy", "symbol", "signal_time"], kind="mergesort")
        w["k"] = w["account"] + "|" + w["strategy"] + "|" + w["symbol"] + "|" + w["reason"]
        w["i"] = w.groupby("k").cumcount()
        s = s.merge(w[["k", "i", "whatif_r", "r_multiple", "exit_reason"]], on=["k", "i"], how="left")
    else:
        s["whatif_r"], s["r_multiple"], s["exit_reason"] = np.nan, np.nan, None
    out = pd.DataFrame({"day": day, "account": s["account"], "setup": s["strategy"], "c20_rank": s["strategy"].map(rank),
                        "symbol": s["symbol"], "side": s["side"], "ts": s["ts"],
                        "bucket": [classify("skipped", r) for r in s["reason"]], "reason": s["reason"],
                        "whatif_r": s["whatif_r"].round(3), "whatif_r_backtest": s["r_multiple"].round(3),
                        "exit_reason": s["exit_reason"]})
    return out.sort_values(["c20_rank", "ts"], kind="mergesort").reset_index(drop=True)[COLS]


def _sum(x: pd.DataFrame) -> dict:
    r = x["whatif_r"].astype(float) if len(x) else pd.Series(dtype=float)
    priced = r.dropna()
    by = []
    if len(x):
        for b, g in x.groupby("bucket"):
            gr = g["whatif_r"].astype(float).dropna()
            by.append({"bucket": b, "signals": int(len(g)), "priced": int(len(gr)), "whatif_r": round(float(gr.sum()), 2),
                       "avg_r": round(float(gr.mean()), 3) if len(gr) else None})
        by.sort(key=lambda v: -v["signals"])
    return {"signals": int(len(x)), "priced": int(len(priced)), "whatif_r": round(float(priced.sum()), 2),
            "avg_r": round(float(priced.mean()), 3) if len(priced) else None, "by_bucket": by}


def summary(day: str, log_dir: Path = LOG) -> dict:
    files = sorted(p for p in log_dir.glob("*.csv") if START <= p.stem <= day) if log_dir.exists() else []
    parts = [pd.read_csv(p, comment="#") for p in files]
    allx = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLS)
    last = allx[allx["day"].astype(str) == day] if len(allx) else allx
    return {"label": LABEL, "note": "SIMULATED what-if, not live: skipped signals of the top-30 setups by C20, replayed on "
                                    "1-minute bars where available, R after LIVE-L costs. Never part of live trades, R, "
                                    "P/L, rank or stats. " + DISCLAIMER,
            "asof": day, "start": START, "sessions": len(files), "last_session": _sum(last), "since_start": _sum(allx),
            "generated": pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET")}


def write(rows: pd.DataFrame, day: str, log_dir: Path = LOG, out: Path = OUT) -> dict:
    log_dir.mkdir(parents=True, exist_ok=True)
    p = log_dir / f"{day}.csv"
    p.write_text("# " + LABEL + ": SIMULATED, not live. " + DISCLAIMER + "\n" + rows.to_csv(index=False))
    doc = summary(day, log_dir)
    out.write_text(json.dumps(doc, indent=1) + "\n")
    return doc


def main_from(skipped: pd.DataFrame, whatif: pd.DataFrame, c20: dict, day: str) -> str:
    if day < START:
        return f"{LABEL}: log starts {START}."
    rows = log_rows(skipped, whatif, c20.get("top_c20") or [], day)
    doc = write(rows, day)
    ls = doc["last_session"]
    return (f"{LABEL} {day} (SIMULATED): {ls['signals']} skipped signals of the top-30 C20 setups, {ls['priced']} priced, "
            f"{ls['whatif_r']}R after LIVE-L costs -> research/missed_top30/{day}.csv, {OUT.relative_to(ROOT)}")
