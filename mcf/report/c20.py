"""PILEUP / C20 board (owner decision 2026-12-01, MCF Board PILEUP = c20). Report only: no setup, exit or account change.

The dashboard's setup leaderboard ranks by default on C20 (toggle back to the every-trade score):
  C20 score   = R of the first 20 lots per setup-day (by entry time) / (those lots + 20)
              = their avg R x n / (n + 20), the leaderboard shrink (research/pileup_1130/wf.py capk + scores, cap 20 as
                in research/boardq_1130/pileup_cap.py)
  pile-up day = a setup-day with lots > 20 AND > 3 x the setup's median lots per traded day
  piles up    = 2+ pile-up days, or pile-up lots >= 50% of its lots (tag on the board)
Basis: closed live lots (journal run 1) of every account, LR8 R after costs on every row (mcf.costs.cost_r_lr8, the
research basis), identical signals (setup|symbol|date|entry minute) counted once. The board's per-setup C20 uses every
account the leaderboard row merges (Graveyard included, so every ranked row has a C20); the top-N lists that pick the
Solo vs SPY candidates and the TOP30 missed-signal log use the research rule: non-Graveyard lots, >= 20 lots, setup live
now outside the Graveyard.

    python -m mcf.report.c20 [--day YYYY-MM-DD] [--remote origin] [--no-spy]
      -> docs/live/c20.json, docs/live/solo_spy.json (mcf.report.solo_spy), docs/live/missed_whatif.json +
         research/missed_top30/<day>.csv (mcf.report.missed_whatif), docs/live/primary_candidates.json
         (mcf.report.primary_candidates)
Run nightly after the close with the mcf-data* branches fetched (research/reps2/nightly.py step 6).
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "c20.json"
ASSIGN = ROOT / "docs" / "live" / "assignments.json"
DISCLAIMER = "Educational only — not financial advice."
CAP, SHRINK = 20, 20                       # first 20 lots per setup-day; n / (n + 20) shrink (scorecard.SHRINK_N)
PILE_MIN, PILE_MULT = 20, 3.0              # pile-up day: lots > 20 and > 3 x median lots per traded day
TAG_DAYS, TAG_SHARE = 2, 0.5               # "piles up": 2+ pile-up days or lot share >= 50%
MIN_RANK_LOTS = 20                         # research ranking: setups with >= 20 lots
GRAVEYARD = "graveyard"


# ------------------------------------------------------------------------------------------------------ the board
def lots_frame(trades: pd.DataFrame) -> pd.DataFrame:
    """Lots sorted per setup-day by entry time: setup, date, ord, r, account."""
    if trades is None or not len(trades):
        return pd.DataFrame(columns=["setup", "date", "ord", "r", "account"])
    x = pd.DataFrame({"setup": trades["strategy"].astype(str), "date": trades["date"].astype(str).str[:10],
                      "ord": trades["entry_time"].astype(str), "r": trades["r"].astype(float),
                      "account": trades["account"].astype(str) if "account" in trades else ""})
    return x.sort_values(["setup", "date", "ord"], kind="mergesort").reset_index(drop=True)


def board(lots: pd.DataFrame) -> pd.DataFrame:
    """Per setup: n, days, total_r, avg_r, score_all, c20_n, c20_r, c20, med_lots, pile_days, pile_lots,
    pile_lot_share, pile_r, r_ex_pile, piles_up. `lots` from lots_frame (sorted)."""
    cols = ["n", "days", "total_r", "avg_r", "score_all", "c20_n", "c20_r", "c20", "med_lots", "pile_days", "pile_lots",
            "pile_lot_share", "pile_r", "r_ex_pile", "piles_up"]
    if lots is None or not len(lots):
        return pd.DataFrame(columns=cols)
    g = lots.groupby("setup")
    n, tot = g.size(), g["r"].sum()
    cap = lots[lots.groupby(["setup", "date"]).cumcount() < CAP]
    cn = cap.groupby("setup").size().reindex(n.index, fill_value=0)
    cr = cap.groupby("setup")["r"].sum().reindex(n.index, fill_value=0.0)
    dt = lots.groupby(["setup", "date"])["r"].agg(["size", "sum"]).reset_index()
    med = dt.groupby("setup")["size"].median()
    thr = np.maximum(float(PILE_MIN), PILE_MULT * dt["setup"].map(med).astype(float))
    dt["pile"] = (dt["size"] > PILE_MIN) & (dt["size"] > thr)
    p = dt[dt["pile"]].groupby("setup")
    pd_ = p.size().reindex(n.index, fill_value=0)
    pl = p["size"].sum().reindex(n.index, fill_value=0)
    pr = p["sum"].sum().reindex(n.index, fill_value=0.0)
    out = pd.DataFrame({"n": n, "days": dt.groupby("setup").size(), "total_r": tot, "avg_r": tot / n,
                        "score_all": tot / (n + SHRINK), "c20_n": cn, "c20_r": cr, "c20": cr / (cn + SHRINK),
                        "med_lots": med, "pile_days": pd_, "pile_lots": pl, "pile_lot_share": pl / n, "pile_r": pr,
                        "r_ex_pile": tot - pr})
    out["piles_up"] = (out["pile_days"] >= TAG_DAYS) | (out["pile_lot_share"] >= TAG_SHARE)
    return out[cols]


def live_now(assign: dict | None, exclude=(GRAVEYARD,)) -> set[str]:
    """Setups enabled now in any account outside `exclude` (docs/live/assignments.json accounts)."""
    acc = (assign or {}).get("accounts") or {}
    return {s for a, v in acc.items() if a not in exclude for s in (v or [])}


def ranking(b: pd.DataFrame, live: set[str] | None = None, min_n: int = MIN_RANK_LOTS) -> list[str]:
    """Setups ordered by C20 (best first): >= min_n lots, and live now when `live` is given."""
    if b is None or not len(b):
        return []
    x = b[b["n"] >= min_n]
    if live is not None:
        x = x[x.index.isin(live)]
    return list(x.sort_values(["c20", "n"], ascending=[False, False]).index)


def _r(v, nd=3):
    return None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), nd)


def build(trades: pd.DataFrame, assign: dict | None, asof: str) -> dict:
    """docs/live/c20.json: per-setup board (all accounts) + the research-rule C20 ranking (non-Graveyard)."""
    lots = lots_frame(trades)
    b = board(lots)
    ngy = board(lots[lots["account"] != GRAVEYARD]) if len(lots) else board(lots)
    order = ranking(ngy, live_now(assign) if assign else None)
    setups = {s: {"n": int(r.n), "days": int(r.days), "total_r": _r(r.total_r, 2), "avg_r": _r(r.avg_r),
                  "score_all": _r(r.score_all), "c20_n": int(r.c20_n), "c20_r": _r(r.c20_r, 2), "c20": _r(r.c20),
                  "med_lots": _r(r.med_lots, 1), "pile_days": int(r.pile_days), "pile_lots": int(r.pile_lots),
                  "pile_lot_share": _r(r.pile_lot_share), "pile_r": _r(r.pile_r, 2), "r_ex_pile": _r(r.r_ex_pile, 2),
                  "piles_up": bool(r.piles_up)} for s, r in b.iterrows()}
    return {"note": "PILEUP = C20 (owner 2026-12-01). C20 = R of the first 20 lots per setup-day by entry time / (those "
                    "lots + 20). Pile-up day = lots > 20 and > 3x the setup's median lots per traded day; 'piles up' = 2+ "
                    "pile-up days or pile-up lots >= 50%. Closed live lots, LR8 R after costs, identical signals once; "
                    "`setups` = every account (the leaderboard row's record), `top_c20` = research rule (non-Graveyard, "
                    ">= 20 lots, live now outside the Graveyard). " + DISCLAIMER,
            "asof": asof, "generated": pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET"),
            "lots": int(len(lots)), "setups": setups, "top_c20": order[:30],
            "top_c20_scores": {s: _r(ngy.at[s, "c20"]) for s in order[:30]}}


# ------------------------------------------------------------------------------------------------------ data (read-only)
def read_journals(remote: str = "origin", since: str | None = None) -> dict[str, pd.DataFrame]:
    """Every account journal on the mcf-data* branches (read-only `git show`): closed live lots (run 1) with LR8 R, the
    what-if run's trades (kind 'whatif') and the skipped live signals (status 'skipped'); `since` limits the last two."""
    from ..config import load_config
    from ..costs import cost_r_lr8
    from ..research.shadow_calib import BRANCHES

    cfg = load_config()
    tr, wi, sg = [], [], []
    for acct, br in BRANCHES.items():
        raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{remote}/{br}:journal.db"], capture_output=True).stdout
        if not raw:
            continue
        with tempfile.NamedTemporaryFile(suffix=".db") as f:
            f.write(raw)
            f.flush()
            con = sqlite3.connect(f.name)
            x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, "
                            "shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
            d0 = since or "0000"
            w = pd.read_sql("SELECT t.strategy, t.symbol, t.side, t.date, t.signal_time, t.entry_time, t.entry, t.stop, "
                            "t.target, t.exit, t.exit_reason, t.r_multiple, t.meta FROM trades t JOIN runs r ON "
                            "t.run_id = r.id WHERE r.kind = 'whatif' AND substr(t.date, 1, 10) >= ?", con, params=(d0,))
            s = pd.read_sql("SELECT day, ts, symbol, strategy, side, reason, status FROM signals WHERE run_id=1 AND "
                            "status='skipped' AND day >= ?", con, params=(d0,))
            con.close()
        for df in (x, w, s):
            df["account"] = acct
        tr.append(x)
        wi.append(w)
        sg.append(s)
    t = pd.concat(tr, ignore_index=True) if tr else pd.DataFrame()
    if len(t):
        t["date"] = t["date"].astype(str).str[:10]
        t["r"] = cost_r_lr8(t, cfg).astype(float)
        t = t[t["r"].notna()]
        t["entry_time"] = t["entry_time"].astype(str).str[:16]
        t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"]
        t = t.drop_duplicates("k").drop(columns="k").reset_index(drop=True)
    return {"trades": t, "whatif": pd.concat(wi, ignore_index=True) if wi else pd.DataFrame(),
            "skipped": pd.concat(sg, ignore_index=True) if sg else pd.DataFrame()}


def _load_assign() -> dict | None:
    try:
        return json.loads(ASSIGN.read_text())
    except (OSError, ValueError):
        return None


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description="C20 board + Solo vs SPY + TOP30 missed (what-if) log, nightly")
    ap.add_argument("--day", help="last completed session (default: latest lot date in the journals)")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--no-spy", action="store_true", help="skip the SPY fetch (Solo vs SPY card left as it is)")
    a = ap.parse_args(argv)
    from . import missed_whatif as MW
    from . import solo_spy as SS

    J = read_journals(a.remote, since=MW.START)
    t = J["trades"]
    day = a.day or (str(t["date"].max()) if len(t) else pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"))
    t = t[t["date"] <= day] if len(t) else t
    asg = _load_assign()
    doc = build(t, asg, day)
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    msg = [f"C20 board {day}: {len(doc['setups'])} setups, {doc['lots']} lots; top C20: "
           + ", ".join(doc["top_c20"][:5]) + f" -> {OUT.relative_to(ROOT)}"]
    if not a.no_spy:
        msg.append(SS.main_from(t, doc, day))
    msg.append(MW.main_from(J["skipped"], J["whatif"], doc, day))
    try:   # Primary candidates card (owner 2026-12-02), same journals; report only, never fatal here
        from . import primary_candidates as PC
        msg.append(PC.main_from(t, day, asg))
    except Exception as e:
        msg.append(f"Primary candidates not refreshed ({type(e).__name__}: {e})")
    print("\n".join(msg))
    print(DISCLAIMER)
    return doc


if __name__ == "__main__":
    main()
