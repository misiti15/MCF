"""TAGS2 (owner MCF Board 2026-12-01 "TAGS2 = go"): journal-only would-skip tags, frozen in RULES.md / rules.json
(sha256 in RULES.sha256) on 2026-12-01, before any 12-02 data. No order, slot, latch or halt is touched: this reads the
journals after the close and writes tags/<date>.csv.gz. Scored ONCE on 2026-12-29 (score.py refuses earlier).

    python research/forward/tags2/tags2.py --date YYYY-MM-DD      # after 16:15 ET; idempotent per date

Point in time: account / side state uses lots CLOSED before the lot's entry; daily priors use prior sessions only.
Educational only - not financial advice.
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

RULES = json.loads((HERE / "rules.json").read_text())
TAGS = HERE / "tags"
GAPDN = re.compile(r"^(L3|RW1|RW3|RW5|RW7|RW3S|CWT09-gapdn)")
HIST_FROM = "2026-10-23"          # account daily-R history for PLOCK25's expanding sd (live run-1 journals)


def _compass():
    import importlib.util
    spec = importlib.util.spec_from_file_location("compass_gate_shadow", HERE.parent / "compass_gate" / "shadow.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inst_class(sym: str) -> str:
    """frozen instrument classes of research/forward/compass_gate/shadow.py (long_beta / inverse / long_vol / neutral)"""
    global _CG
    if "_CG" not in globals():
        _CG = _compass()
    return _CG.inst_class(sym)


def daily_priors(day: str, syms: list[str]) -> tuple[pd.DataFrame, float]:
    """symbol -> pday (prior session's close-to-close return, %) and the SPY open gap of `day` (%, SIP daily open vs
    the prior SIP daily close)."""
    start = (pd.Timestamp(day) - pd.Timedelta(days=10)).strftime("%Y-%m-%d")
    d = F.alpaca_bars(sorted(set(syms) | {"SPY"}), start, day, "1Day", adjustment="split")
    d = d.sort_values(["symbol", "date"])
    prev = d[d.date < day]
    last2 = prev.groupby("symbol").tail(2)
    pday = last2.groupby("symbol").close.agg(lambda s: (s.iloc[-1] / s.iloc[0] - 1) * 100 if len(s) == 2 else np.nan)
    spy = d[d.symbol == "SPY"].set_index("date")
    p = spy[spy.index < day]
    gap = float((spy.open.get(day, np.nan) / p.close.iloc[-1] - 1) * 100) if len(p) and day in spy.index else np.nan
    return pd.DataFrame({"pday": pday}), gap


def account_sd(day: str, accts: list[str]) -> dict[str, float]:
    """PLOCK25: each account's expanding sd of daily closed R over its sessions before `day` (>= 5 needed)."""
    h = F.live_lots(None, accts, since=HIST_FROM)
    h = h[(h.date < day) & h.R.notna()]
    out = {}
    for a, g in h.groupby("acct"):
        s = g.groupby("date").R.sum()
        out[a] = float(s.std(ddof=1)) if len(s) >= 5 else np.nan
    return out


def tag(day: str, t: pd.DataFrame, pri: pd.DataFrame, spy_gap: float, sd: dict) -> pd.DataFrame:
    t = t.sort_values(["acct", "em", "id"]).copy()
    strat = t.strategy.astype(str)
    # BASKET5X: a setup's 6th and later lots of the session (entry order, per account)
    t["lot_no"] = t.groupby(["acct", "strategy"]).cumcount() + 1
    t["BASKET5X"] = (t.lot_no >= 6) & t.acct.ne("graveyard")
    # GAPU: gap-down-family short on a day SPY opened >= +0.25 / +0.50% above the prior close
    fam = strat.str.match(GAPDN) & t.side.eq(-1)
    t["spy_gap"] = spy_gap
    t["GAPU_GD25"] = fam & (spy_gap >= 0.25)
    t["GAPU_GD50"] = fam & (spy_gap >= 0.50)
    # PLOCK25: lots entered after the account's closed day R >= +0.25 x its expanding daily sd (shifted one day)
    closed_r = []
    for a, g in t.groupby("acct", sort=False):
        em, xm, R = g.em.to_numpy(), g.xm.fillna(1e9).to_numpy(), g.R.fillna(0).to_numpy()
        closed_r += [float(R[xm <= em[i]].sum()) for i in range(len(g))]
    # tagged: the first lot whose entry sees closed day R >= the threshold, and every later lot of that account-day
    t["closed_day_R_at_entry"] = np.round(closed_r, 3)
    t["plock_thr"] = t.acct.map(lambda a: round(0.25 * sd.get(a, np.nan), 3))
    t["PLOCK25"] = t.closed_day_R_at_entry >= t.plock_thr
    t["PLOCK25"] = t.groupby("acct").PLOCK25.cummax().astype(bool) & t.plock_thr.notna()
    # LONGF1: long lot, prior-day close > +1% and stop >= 12 spreads; F5 = stop >= 12 spreads only
    t = t.join(pri, on="symbol")
    lng = t.side.eq(1)
    t["F5"] = lng & (t.stop_spreads >= 12)
    t["LONGF1"] = t.F5 & (t.pday > 1.0)
    t["inst_class"] = t.symbol.map(inst_class)
    t["half_day"] = int(F.is_half_day(day))
    return t


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", default=str(TAGS))
    ap.add_argument("--force-early", action="store_true", help="tag a session before first_session (sanity only)")
    a = ap.parse_args(argv)
    day = a.date
    F.assert_open(day)
    F.after_close_guard(day)
    if day < RULES["first_session"] and not a.force_early:
        raise SystemExit("TAGS2 tags fresh sessions only (from %s)" % RULES["first_session"])
    F.fetch_branches()
    t = F.live_lots(day)
    if t.empty:
        print(f"TAGS2 {day}: no trades")
        return
    pri, gap = daily_priors(day, sorted(t.symbol.unique()))
    sd = account_sd(day, sorted(t.acct.unique()))
    out = tag(day, t, pri, gap, sd)
    keep = ["date", "acct", "id", "strategy", "symbol", "side", "entry_time", "exit_time", "entry", "stop", "shares",
            "pnl", "pnl_adj", "R", "em", "xm", "exit_reason", "stop_bps", "stop_spreads", "lot_no", "spy_gap",
            "closed_day_R_at_entry", "plock_thr", "pday", "inst_class", "F5", "half_day", *RULES["rules"]]
    Path(a.out).mkdir(parents=True, exist_ok=True)
    f = Path(a.out) / f"{day}.csv.gz"
    out[[c for c in keep if c in out]].to_csv(f, index=False)
    print(f"TAGS2 {day}: {len(out)} lots tagged -> {f}; tag counts " +
          ", ".join(f"{c} {int(out[c].sum())}" for c in RULES["rules"]))


if __name__ == "__main__":
    main()
