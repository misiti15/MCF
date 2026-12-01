"""Shared read-only helpers for the 2026-12-01 forward shadows (tp1_guard, b8_netbeta, lockin, tags2, paired_card,
long_survivors, stage1). RESEARCH ONLY: reads the account journals and poll files from the origin/mcf-data* branches
(git show, nothing written there) and Alpaca market-data GETs (bars only; keys from the environment, never written or
logged). No order, no config, no runner input: nothing here can change a trade. Educational only - not financial advice.

R of a live lot = pnl_adj / (|entry - stop| x shares): the journal's own after-cost record (actual fills + LR8 fees).
A counterfactual exit leg (a flatten that did not happen) is priced with the LIVE-L cost cells
(research/primshorts_1126/cells_live.json, `livel_cost_r`).
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import os
import sqlite3
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GIT = os.environ.get("MCF_GIT_DIR", str(ROOT))
TZ = "America/New_York"
LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"
RULEBOOK_1202 = "2026-12-02"      # -2R closed per-setup stop and -20R halt in every account (owner 12-01)
BRANCHES = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2",
            "explore1": "mcf-data-explore1", "livelab": "mcf-data-livelab", "testingd": "mcf-data-testingd",
            "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf", "gen": "mcf-data-gen",
            "graveyard": "mcf-data-graveyard"}
NAMES = {"primary": "Testing H (was Primary)", "testing": "Testing G (was On Deck)", "testing2": "Testing A",
         "explore1": "Testing B", "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E",
         "testingf": "Testing F", "gen": "Gen", "graveyard": "Graveyard"}
ARENA8 = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf"]
LIVE_KINDS = ("paper", "live")
CELLS = json.loads((ROOT / "research" / "primshorts_1126" / "cells_live.json").read_text())


def assert_open(day: str) -> None:
    if LOCK_A <= str(day)[:10] <= LOCK_B:
        raise SystemExit("locked block 2024-11-01..2025-02-28 - never read")


def git_show(ref: str) -> bytes | None:
    r = subprocess.run(["git", "-C", GIT, "show", ref], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def fetch_branches(names=None) -> None:
    for b in (names or BRANCHES.values()):
        subprocess.run(["git", "-C", GIT, "fetch", "-q", "origin", f"+refs/heads/{b}:refs/remotes/origin/{b}"],
                       capture_output=True)


def _minutes(ts: pd.Series) -> pd.Series:
    t = pd.to_datetime(ts, utc=True, format="mixed", errors="coerce").dt.tz_convert(TZ)
    return t.dt.hour * 60 + t.dt.minute + t.dt.second / 60


def live_lots(day: str, accounts=None, since: str | None = None, sql_extra: str = "") -> pd.DataFrame:
    """Closed and open live lots (run kind paper/live; what-if, shadow and BASE1 rows excluded) of `day` (or every day
    >= `since` when since is given) for the accounts. Adds acct, R (after costs), risk_usd, em / xm (ET minutes),
    gross_r, stop_bps and stop_spreads (spreadfloor tag in meta, when present)."""
    assert_open(day or since)
    out = []
    for acct in (accounts or BRANCHES):
        raw = git_show(f"origin/{BRANCHES[acct]}:journal.db")
        if not raw:
            continue
        f = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        try:
            with f:
                f.write(raw)
            c = sqlite3.connect(f.name)
            where = "t.date >= ?" if since else "t.date = ?"
            t = pd.read_sql("SELECT t.id, t.symbol, t.strategy, t.side, t.date, t.signal_time, t.entry_time, "
                            "t.exit_time, t.entry, t.stop, t.target, t.exit, t.exit_reason, t.shares, t.pnl, t.pnl_adj, "
                            "t.r_multiple, t.meta FROM trades t JOIN runs r ON r.id = t.run_id "
                            f"WHERE r.kind IN {LIVE_KINDS} AND {where} {sql_extra}", c, params=(since or day,))
            c.close()
        finally:
            os.unlink(f.name)
        t = t[~t.strategy.astype(str).str.startswith("BASE1:")]
        t["acct"] = acct
        out.append(t)
    if not out:
        return pd.DataFrame()
    t = pd.concat(out, ignore_index=True)
    t["date"] = t.date.astype(str).str[:10]
    t = t[(t.date < LOCK_A) | (t.date > LOCK_B)].copy()
    t["risk_usd"] = (t.entry - t.stop).abs() * t.shares.abs()
    pnl = t.pnl_adj.where(t.pnl_adj.notna(), t.pnl)
    t["R"] = np.where(t.exit_time.notna() & (t.risk_usd > 0), pnl / t.risk_usd.replace(0, np.nan), np.nan)
    t["gross_r"] = np.where(t.exit_time.notna() & (t.risk_usd > 0), t.pnl / t.risk_usd.replace(0, np.nan), np.nan)
    t["em"] = _minutes(t.entry_time)
    t["xm"] = _minutes(t.exit_time)
    t["stop_bps"] = (t.entry - t.stop).abs() / t.entry * 1e4
    t["stop_spreads"] = t.meta.map(_meta_spreads)
    return t.drop(columns=["meta"]).sort_values(["acct", "date", "em", "id"]).reset_index(drop=True)


def _meta_spreads(m) -> float:
    try:
        j = json.loads(str(m).split(";")[0]) if m else {}
        v = (j.get("spreadfloor_shadow") or {}).get("stop_spreads")
        return float(v) if v is not None else np.nan
    except (ValueError, TypeError, AttributeError):
        return np.nan


def polls(acct: str, day: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The runner's ~1-minute marks of one account-day: P (tm, rr, ur = realised / open R after costs) and
    L (tm, symbol, strategy, side, entry, last, ur per open lot)."""
    assert_open(day)
    br = BRANCHES[acct]
    ls = subprocess.run(["git", "-C", GIT, "ls-tree", "--name-only", f"origin/{br}", f"polls/{day}/"],
                        capture_output=True, text=True).stdout.split()
    P, L = [], []
    for n in sorted(ls):
        raw = git_show(f"origin/{br}:{n}")
        try:
            txt = gzip.decompress(raw).decode() if raw else ""
        except OSError:
            continue
        for line in txt.splitlines():
            try:
                j = json.loads(line)
            except ValueError:
                continue
            m = j.get("mtm")
            if not m or "rr" not in m:
                continue
            t = j["t"]
            tm = int(t[:2]) * 60 + int(t[3:5]) + int(t[6:8]) / 60
            P.append((tm, float(m["rr"]), float(m["ur"])))
            for p in m.get("pos", []):
                L.append((tm, p[0], p[1], int(p[2]), float(p[3]), float(p[4]), float(p[5])))
    P = pd.DataFrame(P, columns=["tm", "rr", "ur"]).sort_values("tm").reset_index(drop=True)
    L = pd.DataFrame(L, columns=["tm", "symbol", "strategy", "side", "entry", "last", "ur"])
    return P, L


def lot_mark_series(lots: pd.DataFrame, L: pd.DataFrame) -> dict:
    """lot index -> (minutes, gross mark R) from the poll per-lot marks (matched on symbol, setup, side and the nearest
    entry price inside the lot's life)."""
    out = {}
    if L.empty or lots.empty:
        return out
    jj = lots.reset_index().rename(columns={"index": "lid"})
    m = L.reset_index().merge(jj[["lid", "symbol", "strategy", "side", "entry", "stop", "em", "xm"]],
                              on=["symbol", "strategy", "side"], suffixes=("", "_j"))
    m = m[(m.tm >= m.em - 1.5) & ((m.tm <= m.xm + 1.5) | m.xm.isna())].copy()
    m["de"] = (m.entry - m.entry_j).abs()
    m = m.sort_values("de").drop_duplicates("index").sort_values("tm")
    for lid, g in m.groupby("lid"):
        rps = (g.entry_j - g.stop).abs().replace(0, np.nan)
        out[lid] = (g.tm.to_numpy(), (g.side * (g["last"] - g.entry_j) / rps).to_numpy())
    return out


# ------------------------------------------------------------------------------------------------ costs
def _bucket(price: float) -> str:
    return ("5-10" if price < 10 else "10-20" if price < 20 else "20-50" if price < 50 else "50-100" if price < 100
            else "100+")


def livel_cost_r(price: float, stop_bps: float, kind: str = "market") -> float:
    """LIVE-L round-trip cost in R of a lot exiting by `kind` (market / stop / target): a / stop width in bps + b,
    per price bucket (research/primshorts_1126 cells_live.json)."""
    a, b, _ = CELLS.get(f"{_bucket(float(price))}|{kind}", CELLS[f"*|{kind}"])
    w = max(float(stop_bps), 1.0)
    return float(a / w + b)


def exit_kind(reason) -> str:
    r = str(reason or "").lower()
    return "stop" if "stop" in r else "target" if "target" in r else "market"


# ------------------------------------------------------------------------------------------------ calendar
def close_min(day: str) -> int:
    from mcf.data.bars import close_min as _cm
    return int(_cm(day))


def is_half_day(day: str) -> bool:
    return close_min(day) < 960


# ------------------------------------------------------------------------------------------------ stats
def tstat(x) -> float:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return float("nan")
    s = x.std(ddof=1)
    return float(x.mean() / (s / math.sqrt(len(x)))) if s > 0 else float("nan")


def one_big_day(per_day: pd.Series) -> dict:
    """per_day = Delta R per session. Best session, its share of the total and the total without it."""
    tot = float(per_day.sum())
    if not len(per_day):
        return {"best_day": None, "best_share": None, "total_wo_best": 0.0}
    b = per_day.idxmax() if tot >= 0 else per_day.idxmin()
    return {"best_day": str(b), "best_share": round(float(per_day[b] / tot), 3) if tot else None,
            "total_wo_best": round(tot - float(per_day[b]), 3)}


def random_skip(lots: pd.DataFrame, mask: np.ndarray, by=("acct", "date"), draws: int = 2000, seed: int = 1201) -> np.ndarray:
    """Same-day random cut: for each group (account-day by default) skip as many lots as the rule did, uniformly among
    that group's lots. Returns the Delta R (= -sum R of the skipped) of each draw."""
    rng = np.random.default_rng(seed)
    R = lots.R.to_numpy(float)
    grp = lots.groupby(list(by)).indices
    need = pd.Series(mask, index=lots.index).groupby([lots[c] for c in by]).sum()
    jobs = [(grp[k], int(n)) for k, n in need.items() if n > 0]
    out = np.empty(draws)
    for d in range(draws):
        out[d] = -sum(R[rng.choice(ix, n, replace=False)].sum() for ix, n in jobs)
    return out


def constant_cut(lots: pd.DataFrame, mask: np.ndarray) -> float:
    """Equal-size cut: every lot scaled by (1 - f), f = the rule's removed share. Delta R = -f x sum R."""
    f = float(np.mean(mask)) if len(mask) else 0.0
    return -f * float(lots.R.sum())


def per_setup(lots: pd.DataFrame, dR: pd.Series) -> dict:
    s = dR.groupby(lots.strategy).sum()
    s = s[s != 0]
    w = s[s < 0]
    return {"better": int((s > 0).sum()), "better_R": round(float(s[s > 0].sum()), 2), "worse": int((s < 0).sum()),
            "worse_R": round(float(w.sum()), 2),
            "worst": f"{w.idxmin()} {w.min():+.2f}" if len(w) else "none", "worst_R": round(float(w.min()), 2) if len(w) else 0.0}


# ------------------------------------------------------------------------------------------------ files
def upsert(path: Path, cols: list[str], rows: list[dict], day: str) -> None:
    """Replace every row of `day` in a CSV (idempotent per date)."""
    old = []
    if path.exists():
        with open(path, newline="") as f:
            old = [r for r in csv.DictReader(f) if r.get("date") != day]
    allr = old + [{k: r.get(k, "") for k in cols} for r in rows]
    allr.sort(key=lambda r: tuple(str(r.get(k, "")) for k in cols[:4]))
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(allr)


def sessions_in(path: Path, start: str, end: str = "9999", status_col: str | None = None) -> list[str]:
    if not path.exists():
        return []
    d = pd.read_csv(path, dtype=str)
    d = d[(d.date >= start) & (d.date <= end)]
    if status_col and status_col in d:
        d = d[d[status_col].fillna("").str.startswith("done")]
    return sorted(d.date.unique())


# ------------------------------------------------------------------------------------------------ market data
def alpaca_bars(syms, start: str, end: str, timeframe: str, adjustment: str = "raw", batch: int = 200) -> pd.DataFrame:
    """Read-only Alpaca market-data GET (SIP bars incl. VWAP and trade count), paged. Columns symbol, ts (UTC), open,
    high, low, close, volume, vwap. Keys come from the environment via mcf.replay.store (never written or logged)."""
    import sys
    sys.path.insert(0, str(ROOT))
    from mcf.replay.store import _get, _session      # read-only market data, no trading endpoint
    url = "https://data.alpaca.markets/v2/stocks/bars"
    sess = _session()
    rows = []
    syms = sorted(set(map(str, syms)))
    for i in range(0, len(syms), batch):
        params = {"symbols": ",".join(syms[i:i + batch]), "timeframe": timeframe, "start": start, "end": end,
                  "feed": "sip", "adjustment": adjustment, "limit": 10000}
        while True:
            j = _get(sess, url, params)
            for s, bars in (j.get("bars") or {}).items():
                rows += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw", 0.0)) for b in bars]
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
        params.pop("page_token", None)
    df = pd.DataFrame(rows, columns=["symbol", "ts", "open", "high", "low", "close", "volume", "vwap"])
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    df["date"] = df.ts.dt.tz_convert(TZ).dt.date.astype(str)
    lock = (df.date >= LOCK_A) & (df.date <= LOCK_B)
    return df[~lock].reset_index(drop=True)


def after_close_guard(day: str) -> None:
    """Market-data GETs for today's session only after 16:15 ET: the Alpaca quota belongs to the live job in-session."""
    now = pd.Timestamp.now(tz=TZ)
    if str(day) >= str(now.date()) and now.hour * 60 + now.minute < 16 * 60 + 15:
        raise SystemExit(f"{day}: run after 16:15 ET (the session's quota is the live job's)")


def sessions_before(day: str, n: int) -> list[str]:
    """The n regular sessions strictly before `day` (SPY daily bars; the locked block is never requested)."""
    start = (pd.Timestamp(day) - pd.Timedelta(days=int(n * 1.6) + 10)).strftime("%Y-%m-%d")
    if start <= LOCK_B and day >= LOCK_A:
        start = max(start, "2025-03-01")        # never request the locked block
    d = alpaca_bars(["SPY"], start, day, "1Day")
    return sorted(x for x in d.date.unique() if x < day)[-n:]


def rule_changes(start: str, end: str) -> list[str]:
    """Ledger entries (research/ledger.jsonl) effective inside [start, end]: 'MM-DD code/id: title' (rule-change context,
    owner 2026-11-02)."""
    out = []
    p = ROOT / "research" / "ledger.jsonl"
    for line in p.read_text().splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        d = str(e.get("effective") or e.get("date") or "")[:10]
        if start <= d <= end and e.get("kind") != "process":
            out.append(f"{d[5:]} {e.get('code') or e.get('id')}: {str(e.get('title', ''))[:90]}")
    return sorted(out)
