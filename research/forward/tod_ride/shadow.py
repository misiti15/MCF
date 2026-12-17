"""TOD-RIDE forward shadow (owner Board TOD-1216 = A, 2026-12-17). Rule frozen 2026-12-17 - see RULE.md.

    python research/forward/tod_ride/shadow.py --date YYYY-MM-DD [--date ...]   # idempotent per date (after 16:15 ET)
    python research/forward/tod_ride/shadow.py --date YYYY-MM-DD --dry-run      # print only, never writes (any date)
    python research/forward/tod_ride/shadow.py --score                          # tally vs the pass bar

RESEARCH ONLY - journal-only, never changes trading (owner: "purely for shadow only"). Reads the account journals
(git show origin/<data branch>:journal.db, live runs only: what-if / shadow / BASE1 rows excluded) and read-only Alpaca
1-minute SIP bars (split-adjusted, market-data GET only; keys come from the environment and are never written). No order,
no config, no runner input, no setup toggle.

For every closed live lot of the 2 leads (MF3-open-flowsell-rsi5hi, NM-MF3-qqqdn-gapdn-FD) and their Workbench copies,
in every account, it re-runs the live entry through the EXISTING Backtester exit engine (mcf.backtest.engine.simulate,
backtest costs Costs.from_cfg) twice, exactly as research/tod_1216/scripts/part3.py did:
  base = the actual exits (live target kept; a time / SPY exit or a pre-close latch flatten kept as a fixed exit time);
  ride = no target, no setup time exit, stop kept, exit at the 15:55 flatten (a latch flatten stays a fixed exit).
dR = ride - base (paired deltas only). Writes forward.csv (one row per lot) and days.csv (one row per session).
Engine label: "Session replay (Backtester exit engine), paired deltas only". Educational only - not financial advice.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
import fwdlib as F  # noqa: E402

OUT, DAYS = HERE / "forward.csv", HERE / "days.csv"
TZ = F.TZ
FROZEN = "2026-12-17"
FORWARD_FROM = "2026-12-17"                    # first counted session; nothing earlier is ever written
ENGINE = "Session replay (Backtester exit engine), paired deltas only"

# ---- frozen rule (RULE.md section 1)
LEADS = ("MF3-open-flowsell-rsi5hi", "NM-MF3-qqqdn-gapdn-FD")
COPY_RE = re.compile(r"^-WB\d+")              # Workbench copies: <lead>-WB<n>[...]; <lead>-FD (separate setup) excluded
BAR_DEV_MAX = 0.02                             # study: lots whose entry vs the entry-minute bar open > 2% dropped (split)
FLAT = time(15, 55)
LATCH_LEAD_MIN = 5                             # a 'flatten' before flatten - 5 min (15:50) = latch / halt flatten

# ---- pass bar (RULE.md section 3)
SESSIONS, MIN_LOTS, DR_BAR, T_BAR, BEST_MAX = 20, 30, 0.02, 1.5, 0.50

COLS = ["date", "account", "setup", "lead", "trade_id", "symbol", "side", "entry_et", "entry", "stop", "target",
        "live_exit_et", "live_exit", "live_reason", "R_live", "bar_dev", "fixed_exit", "base_reason", "R_base",
        "ride_exit_et", "ride_reason", "R_ride", "dR", "dup", "status", "frozen"]
DCOLS = ["date", "lots", "lots_scored", "dR_sum", "R_base_sum", "R_ride_sum", "flatten", "status", "frozen"]


def lead_of(setup: str) -> str | None:
    s = str(setup)
    for p in LEADS:
        if s == p or (s.startswith(p) and COPY_RE.match(s[len(p):])):
            return p
    return None


def flat_time(day: str) -> time:
    """Live flatten: min(15:55, exchange close - 5 min) (12:55 on a 13:00 half day)."""
    m = min(15 * 60 + 55, F.close_min(day) - 5)
    return time(m // 60, m % 60)


def bars_of(day: str, syms: list[str]) -> dict[str, pd.DataFrame]:
    """symbol -> RTH 1-minute SIP bars, split-adjusted (as the study's fetch2.py), tz-naive ET index, up to the close."""
    if not syms:
        return {}
    x = F.alpaca_bars(syms, f"{day}T13:30:00Z", f"{day}T21:00:00Z", "1Min", adjustment="split")
    if not len(x):
        return {}
    x["ts"] = x.ts.dt.tz_convert(TZ).dt.tz_localize(None)
    mm = x.ts.dt.hour * 60 + x.ts.dt.minute
    x = x[(mm >= 570) & (mm < F.close_min(day))]
    return {str(s): g.set_index("ts").sort_index()[["open", "high", "low", "close"]].astype(float)
            for s, g in x.groupby("symbol")}


def _et(v) -> pd.Timestamp | None:
    if v is None or (isinstance(v, float) and np.isnan(v)) or v == "":
        return None
    t = pd.to_datetime(v, utc=True, format="mixed", errors="coerce")
    return None if pd.isna(t) else t.tz_convert(TZ).tz_localize(None)


def replay(x, g: pd.DataFrame | None, flat: time, costs) -> dict:
    """The study's part-3 pairing for one lot (research/tod_1216/scripts/part3.py, variants base and ride)."""
    from mcf.backtest.engine import simulate
    from mcf.strategies.base import Signal
    ent, ex = _et(x.entry_time), _et(x.exit_time)
    row = dict(entry_et=f"{ent:%H:%M:%S}" if ent is not None else "", live_exit_et=f"{ex:%H:%M:%S}" if ex is not None else "",
               live_exit=x.exit if pd.notna(x.exit) else "", live_reason=x.exit_reason or "",
               R_live=round(float(x.R), 4) if pd.notna(x.R) else "")
    if ent is None or ex is None or pd.isna(x.exit) or not abs(float(x.entry) - float(x.stop)) > 0:
        row["status"] = "open or no risk (not scored)"
        return row
    if g is None or len(g) < 10:
        row["status"] = "skipped: no bars for the symbol"
        return row
    k0 = min(max(g.index.searchsorted(ent.floor("min")), 0), len(g) - 1)
    dev = abs(float(g.open.iloc[k0]) / float(x.entry) - 1)
    row["bar_dev"] = round(dev, 4)
    if dev > BAR_DEV_MAX:
        row["status"] = "skipped: bars split-adjusted after the trade (entry vs bar open > 2%)"
        return row
    em = ent.floor("min")
    j = g.index.searchsorted(em)
    if j < 1 or j >= len(g) or g.index[j] != em:
        row["status"] = "skipped: entry minute not in the bars"
        return row
    xt = ex.time()
    lm = flat.hour * 60 + flat.minute - LATCH_LEAD_MIN
    latch_cut = time(lm // 60, lm % 60)
    time_exit = x.exit_reason in ("timestop", "spy_exit")
    latch = x.exit_reason == "flatten" and xt < latch_cut
    tgt = None if pd.isna(x.target) else float(x.target)
    fixed = ex.ceil("min").time() if latch else None
    base_by = ex.ceil("min").time() if (time_exit or latch) else None
    row["fixed_exit"] = "latch" if latch else ("time" if time_exit else "")
    res = {}
    for k, (tg, by) in {"base": (tgt, base_by), "ride": (None, fixed)}.items():
        try:
            s = Signal(symbol=x.symbol, strategy=x.strategy, side=int(x.side), bar_index=j - 1, stop=float(x.stop),
                       target=tg, exit_by=by)
            res[k] = simulate(s, g, flat, costs)
        except Exception:
            res[k] = None
    if res["base"] is None or res["ride"] is None:
        row["status"] = "skipped: engine returned no trade"
        return row
    b, r = res["base"], res["ride"]
    row.update(base_reason=b.exit_reason, R_base=round(b.r_multiple, 4), ride_reason=r.exit_reason,
               ride_exit_et=f"{pd.Timestamp(r.exit_time):%H:%M}", R_ride=round(r.r_multiple, 4),
               dR=round(r.r_multiple - b.r_multiple, 4), status="done")
    return row


def run(day: str, dry: bool = False, fetch: bool = True) -> tuple[dict, list[dict]]:
    F.assert_open(day)
    if day < FORWARD_FROM and not dry:
        raise SystemExit(f"{day} is before the frozen start {FORWARD_FROM}: use --dry-run (never appended)")
    F.after_close_guard(day)
    if fetch:
        F.fetch_branches()
    from mcf.backtest.engine import Costs
    from mcf.config import load_config
    costs = Costs.from_cfg(load_config()["costs"])
    t = F.live_lots(day)
    t = t[t.strategy.map(lead_of).notna()].copy() if len(t) else t
    rows = []
    flat = flat_time(day)
    if len(t):
        # the study's de-duplication (load.py): one row per setup | symbol | date | entry minute, first account in order
        order = {a: i for i, a in enumerate(F.BRANCHES)}
        t["ak"] = t.acct.map(order)
        t = t.sort_values(["ak", "id"])
        t["key"] = t.strategy + "|" + t.symbol + "|" + t.date + "|" + t.entry_time.astype(str).str[:16]
        t["dup"] = t.duplicated("key").astype(int)
        need = t[t.exit_time.notna()].symbol.unique().tolist()
        bars = bars_of(day, sorted(set(need)))
        for _, x in t.iterrows():
            r = dict(date=day, account=x.acct, setup=x.strategy, lead=lead_of(x.strategy), trade_id=int(x.id),
                     symbol=x.symbol, side=int(x.side), entry=x.entry, stop=x.stop,
                     target=x.target if pd.notna(x.target) else "", dup=int(x.dup), frozen=FROZEN)
            r.update(replay(x, bars.get(x.symbol), flat, costs))
            rows.append(r)
    sc = [r for r in rows if r.get("status") == "done" and not r["dup"]]
    status = "done" if rows else "done (no lots of the 2 leads)"
    drow = dict(date=day, lots=len(rows), lots_scored=len(sc), dR_sum=round(sum(r["dR"] for r in sc), 4),
                R_base_sum=round(sum(r["R_base"] for r in sc), 4), R_ride_sum=round(sum(r["R_ride"] for r in sc), 4),
                flatten=f"{flat:%H:%M}", status=status, frozen=FROZEN)
    if not dry:
        F.upsert(OUT, COLS, rows, day)
        F.upsert(DAYS, DCOLS, [drow], day)
    return drow, rows


# ------------------------------------------------------------------------------------------------------- score
def _stats(f: pd.DataFrame) -> dict:
    from mcf.analytics.robust import day_t
    n = len(f)
    if not n:
        return dict(lots=0)
    d = f.groupby("date").dR.agg(["sum", "mean", "size"])
    tot = float(f.dR.sum())
    bd = d["sum"].idxmax()
    top2 = d["sum"].nlargest(2).index
    rest1, rest2 = f[f.date != bd], f[~f.date.isin(top2)]
    return dict(lots=n, days=int(len(d)), base_avg=round(f.R_base.mean(), 4), ride_avg=round(f.R_ride.mean(), 4),
                dR_per_lot=round(tot / n, 4), dR_total=round(tot, 3),
                day_t=round(day_t(d["mean"]), 2) if len(d) > 2 else None,
                dR_wo_best_day=round(rest1.dR.mean(), 4) if len(rest1) else None,
                dR_wo_top2_days=round(rest2.dR.mean(), 4) if len(rest2) else None,
                best_day=str(bd), best_day_share=round(float(d["sum"].max()) / tot, 3) if tot > 0 else None,
                shrunk=round(n / (n + 150) * tot / n, 4), better=int((f.dR > 1e-9).sum()),
                worse=int((f.dR < -1e-9).sum()), same=int((f.dR.abs() <= 1e-9).sum()))


def score() -> dict:
    if not DAYS.exists() or not OUT.exists():
        return dict(engine=ENGINE, sessions=0, verdict=f"not scored (0/{SESSIONS} sessions)")
    d = pd.read_csv(DAYS, dtype={"date": str})
    sess = sorted(d[(d.date >= FORWARD_FROM) & d.status.astype(str).str.startswith("done")].date.unique())[:SESSIONS]
    f = pd.read_csv(OUT, dtype={"date": str})
    f = f[f.date.isin(sess) & (f.status == "done") & (f.dup == 0)].copy()
    for c in ("R_base", "R_ride", "dR"):
        f[c] = f[c].astype(float)
    end = sess[-1] if sess else FORWARD_FROM
    out = dict(engine=ENGINE, window=f"{FORWARD_FROM}..{end}", sessions=len(sess), pooled=_stats(f),
               by_setup={p: _stats(f[f.lead == p]) for p in LEADS},
               by_account={a: int(n) for a, n in f.account.value_counts().items()},
               rule_changes=F.rule_changes(FORWARD_FROM, end))
    p = out["pooled"]
    checks = dict(dR_ge_0p02=bool(p.get("dR_per_lot") is not None and p["dR_per_lot"] >= DR_BAR),
                  day_t_ge_1p5=bool(p.get("day_t") is not None and p["day_t"] >= T_BAR),
                  best_day_lt_half=bool(p.get("best_day_share") is not None and p["best_day_share"] < BEST_MAX),
                  lots_ge_30=bool(p.get("lots", 0) >= MIN_LOTS))
    out["pass_checks"] = checks
    if len(sess) < SESSIONS:
        out["verdict"] = f"not scored ({len(sess)}/{SESSIONS} sessions) - tally only, no verdict before session 20"
    elif all(checks.values()):
        out["verdict"] = ("PASS - the ride lead clears TOD-1216 bar point 5 (forward shadow). Shadow only: no toggle, "
                          "no exit change; any rule needs a separate owner decision")
    else:
        out["verdict"] = "FAIL - TOD-RIDE closed (no re-tune on the same forward data)"
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true", help="print only; never writes forward.csv / days.csv")
    ap.add_argument("--no-fetch", action="store_true", help="skip git fetch of the data branches")
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    for day in a.date:
        drow, rows = run(day, dry=a.dry_run, fetch=not a.no_fetch)
        print(("DRY RUN (not written) " if a.dry_run else "") + json.dumps(drow))
        if a.dry_run:
            for r in rows:
                print(f"  {r['account']:<9} {r['setup']:<26} {r['symbol']:<6} {r['side']:+d} {r.get('entry_et', '')} "
                      f"live {r.get('live_reason', ''):<8} R_live {r.get('R_live', '')!s:>7} | base "
                      f"{r.get('base_reason', '')!s:<7} {r.get('R_base', '')!s:>7} | ride {r.get('ride_reason', '')!s:<5} "
                      f"{r.get('ride_exit_et', '')} {r.get('R_ride', '')!s:>7} | dR {r.get('dR', '')!s:>7} dup {r['dup']} "
                      f"{r.get('status', '')}")
    if a.score:
        print(json.dumps(score(), indent=1))
    print("Educational only - not financial advice.")
