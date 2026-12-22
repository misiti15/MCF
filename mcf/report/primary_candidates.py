"""Primary candidates card (owner 2026-12-02: "I'm most curious about how our either top 5, 8, 10, 12 or whatever number
of setups we deem potentially viable for a primary account did for the day, week, etc."). Replaces the old "At a glance"
card. Report only: no setup, exit, account or trading-config change.

The group (one rule, stated on the card):
  ranked by the leaderboard's primary score, C20 (mcf/report/c20.py: R of the first 20 lots per setup-day / (those
  lots + 20)), on closed live lots of every non-Graveyard account (LR8 R after costs, identical signals once), and
  eligible when ALL of:
    - live now in a non-Graveyard account (docs/live/assignments.json),
    - not Graveyard-origin (moved out of the Graveyard; a Graveyard guest coming home is not Graveyard-origin),
    - >= 20 live trades (the low-rep threshold: < 20 live trades = low rep, CLAUDE.md / c20.MIN_RANK_LOTS),
    - avg R without its best session > 0 (one-big-day check, CLAUDE.md 2026-10-25).
  The top N eligible setups are the group; N = config report.primary_candidates_n (default 10); the page toggles 5 / 8 /
  10 / 12 (every choice is precomputed here).
Windows, all ending with the last closed session in the journals: that session ("Today" once it is today), this week
(Mon-Fri), this month, since ARENA (2026-12-02, the 7-account arena rules) and all-time live. Each window applies TODAY'S
membership to the whole window (what the current group did), sums its lots: combined R, trades, avg R per trade, R per
setup (combined / N), green sessions (group R > 0), and the same without the window's best session (`1 day` tag when that
session is >= 50% of the window's R). Rule changes (research/ledger.jsonl effective dates) inside each window are listed
with it. Membership changes are tracked run to run (`membership.<N>.changed`).

    python -m mcf.report.primary_candidates [--day YYYY-MM-DD] [--remote origin]
      -> docs/live/primary_candidates.json
Runs nightly in .github/workflows/primary-candidates.yml (after EOD) and with the C20 board (mcf.report.c20).
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import c20 as C20
from . import daytype as DTY
from . import winning_setups as WS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "live" / "primary_candidates.json"
LEDGER = ROOT / "research" / "ledger.jsonl"
DISCLAIMER = "Educational only — not financial advice."
ARENA = "2026-12-02"                     # ARENA: Primary -> Testing H, On Deck -> Testing G, one rulebook (ledger ARENA-*)
CHOICES = (5, 8, 10, 12)                 # the page toggle
N_DEFAULT = 10
MIN_TRADES = C20.MIN_RANK_LOTS           # 20: < 20 live trades = low rep
ONE_DAY = 0.5                            # `1 day` tag: best session >= 50% of the R
GRAVEYARD = C20.GRAVEYARD
# ledger kinds that are not rule / config changes for trading (reports, research notes, process, display renames)
NOT_RULES = ("report", "research", "process", "policy", "housekeeping", "decision")
LABELS = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B",
          "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F",
          "gen": "Setup Generator", "graveyard": "Graveyard"}
# names before ARENA, for any history shown before 2026-12-02 (owner 2026-12-02: times must not mislead)
FORMER = {"primary": "Primary until 12-01", "testing": "On Deck until 12-01"}


def config_n() -> int:
    try:
        from ..config import load_config

        n = int(((load_config() or {}).get("report") or {}).get("primary_candidates_n") or N_DEFAULT)
        return n if n > 0 else N_DEFAULT
    except Exception:
        return N_DEFAULT


# ------------------------------------------------------------------------------------------------------ the group
def graveyard_origin(entry: dict | None) -> bool:
    """Moved out of the Graveyard (assignments `from` has graveyard); a Graveyard GUEST coming home is not."""
    e = entry or {}
    if (e.get("guest") or {}).get("account") == GRAVEYARD:
        return False
    return GRAVEYARD in (e.get("from") or [])


def per_setup(lots: pd.DataFrame) -> pd.DataFrame:
    """Per setup over `lots` (lots_frame, non-Graveyard): C20 board columns + best_day_r, best_share, exbest_avg_r."""
    b = C20.board(lots)
    if not len(b):
        return b.assign(best_day_r=[], best_share=[], exbest_avg_r=[])
    day = lots.groupby(["setup", "date"])["r"].agg(["size", "sum"]).reset_index()
    best = day.sort_values(["setup", "sum"], ascending=[True, False]).groupby("setup").head(1).set_index("setup")
    b["best_day_r"] = best["sum"].reindex(b.index)
    n_ex = b["n"] - best["size"].reindex(b.index)
    b["exbest_avg_r"] = np.where(n_ex > 0, (b["total_r"] - b["best_day_r"]) / n_ex.where(n_ex > 0, 1), np.nan)
    b["best_share"] = np.where(b["total_r"] > 0, b["best_day_r"] / b["total_r"].where(b["total_r"] > 0, 1), np.nan)
    return b


def eligibility(b: pd.DataFrame, assign: dict | None) -> pd.DataFrame:
    """b (per_setup) + accounts, live, gy_origin, eligible, why_not; sorted by C20 (best first), eligible rank `rank`."""
    acc = (assign or {}).get("accounts") or {}
    ent = (assign or {}).get("setups") or {}
    where = {}
    for a, ss in acc.items():
        for s in ss or []:
            where.setdefault(s, []).append(a)
    x = b.copy()
    x["accounts"] = [[a for a in where.get(s, []) if a != GRAVEYARD] for s in x.index]
    x["live"] = x["accounts"].map(bool)
    x["gy_origin"] = [graveyard_origin(ent.get(s)) for s in x.index]
    why = []
    for s, r in x.iterrows():
        w = []
        if not r.live:
            w.append("not live outside the Graveyard")
        if r.gy_origin:
            w.append("Graveyard-origin")
        if r.n < MIN_TRADES:
            w.append(f"< {MIN_TRADES} live trades")
        if not (pd.notna(r.exbest_avg_r) and r.exbest_avg_r > 0):
            w.append("avg R w/o best day <= 0")
        why.append(w)
    x["why_not"] = why
    x["eligible"] = x["why_not"].map(lambda w: not w)
    x = x.sort_values(["c20", "n"], ascending=[False, False], kind="mergesort")
    rk, k = [], 0
    for e in x["eligible"]:
        k += bool(e)
        rk.append(k if e else None)
    x["rank"] = rk
    return x


def members(el: pd.DataFrame, n: int) -> list[str]:
    return list(el[el["eligible"]].index[:n])


# ------------------------------------------------------------------------------------------------------ windows
def windows(day: str, first: str | None) -> list[dict]:
    d = pd.Timestamp(day)
    wk = (d - pd.Timedelta(days=d.weekday())).strftime("%Y-%m-%d")
    mo = d.replace(day=1).strftime("%Y-%m-%d")
    out = [{"key": "today", "label": "Today", "start": day, "end": day},
           {"key": "week", "label": "This week", "start": wk, "end": day},
           {"key": "month", "label": "This month", "start": mo, "end": day},
           {"key": "arena", "label": "Since ARENA (12-02)", "start": ARENA, "end": day},
           {"key": "all", "label": "All-time live", "start": first or day, "end": day}]
    return out


def window_stats(lots: pd.DataFrame, setups: list[str], start: str, end: str,
                 pit: dict[str, list[str]] | None = None) -> dict:
    """The group's lots in [start, end]: combined R, trades, avg R per trade, R per setup, green sessions and the same
    without the best session. With `pit` (session date -> the members picked BEFORE that session, see pit_members)
    each session counts only the setups that were members going into it (no hindsight); `setups` then only sets N."""
    n_set = len(setups)
    if pit is not None and len(lots):
        x = lots[(lots["date"] >= start) & (lots["date"] <= end)]
        x = x[[s in pit.get(d, ()) for d, s in zip(x["date"], x["setup"])]] if len(x) else x
    else:
        x = lots[lots["setup"].isin(setups) & (lots["date"] >= start) & (lots["date"] <= end)] if len(lots) else lots
    out = {"r": 0.0, "trades": 0, "avg_r": None, "r_per_setup": None, "setups_traded": 0, "sessions": 0, "green": 0,
           "best_day": None, "best_day_r": None, "best_share": None, "r_wo_best": None, "avg_r_wo_best": None,
           "one_day": False}
    if not n_set or x is None or not len(x):
        return out
    by = x.groupby("date")["r"].agg(["size", "sum"])
    tot, n = float(x["r"].sum()), int(len(x))
    bd = by["sum"].idxmax()
    out.update(r=_r(tot, 2), trades=n, avg_r=_r(tot / n), r_per_setup=_r(tot / n_set, 2),
               setups_traded=int(x["setup"].nunique()), sessions=int(len(by)), green=int((by["sum"] > 0).sum()),
               best_day=str(bd), best_day_r=_r(by.at[bd, "sum"], 2))
    if len(by) > 1:
        rest, rn = tot - float(by.at[bd, "sum"]), n - int(by.at[bd, "size"])
        out.update(r_wo_best=_r(rest, 2), avg_r_wo_best=_r(rest / rn) if rn else None)
    if tot > 0:
        out["best_share"] = _r(float(by.at[bd, "sum"]) / tot)
        out["one_day"] = bool(len(by) > 1 and by.at[bd, "sum"] / tot >= ONE_DAY)
    return out


# ------------------------------------------------------------------------------------------------------ rule changes
def read_ledger(path: Path = LEDGER) -> list[dict]:
    out = []
    try:
        for line in path.read_text().splitlines():
            if line.strip():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        pass
    return out


def is_rule(e: dict) -> bool:
    k = str(e.get("kind") or "").lower()
    return bool(e.get("effective")) and not any(w in k for w in NOT_RULES)


def short(e: dict) -> str:
    if e.get("code"):
        return str(e["code"])
    t = str(e.get("title") or e.get("id") or "").split(":")[0]
    t = t.split(" (")[0].strip()
    return t if len(t) <= 40 else t[:39] + "…"


def rule_notes(ledger: list[dict], start: str, end: str, max_dates: int = 3) -> dict:
    """Rule / config changes effective inside [start, end]: per date the short codes; `text` = compact line
    (e.g. "12-02: ARENA-U2, TOP30"), newest dates first, older dates counted."""
    rows = [e for e in ledger if is_rule(e) and start <= str(e["effective"])[:10] <= end]
    by: dict[str, list] = {}
    for e in rows:
        by.setdefault(str(e["effective"])[:10], []).append(e)
    dates = sorted(by, reverse=True)
    items = [{"date": d, "codes": list(dict.fromkeys(short(e) for e in by[d])),
              "titles": [str(e.get("title") or "")[:200] for e in by[d]]} for d in dates]
    parts = [f"{i['date'][5:]}: {', '.join(i['codes'][:4])}{' +' + str(len(i['codes']) - 4) if len(i['codes']) > 4 else ''}"
             for i in items[:max_dates]]
    if len(items) > max_dates:
        parts.append(f"+{len(items) - max_dates} earlier dates ({sum(len(i['codes']) for i in items[max_dates:])} changes)")
    return {"count": len(rows), "dates": items, "text": "; ".join(parts)}


# ------------------------------------------------------------------------------------------------------ the file
def _r(v, nd=3):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(f, nd) if np.isfinite(f) else None


def _label(accts: list[str]) -> list[dict]:
    return [{"key": a, "label": LABELS.get(a, a), **({"former": FORMER[a]} if a in FORMER else {})} for a in accts]


def _wf_proven(lots: pd.DataFrame, wk: str) -> pd.DataFrame:
    """Walk-forward: setups proven from the lots BEFORE week `wk` only (>= MIN_TRADES lots, avg R without the best day
    > 0), ranked by C20 then lots - what a Monday-morning pick could have known."""
    prior = lots[lots["date"] < wk].reset_index(drop=True)
    b = per_setup(prior) if len(prior) else pd.DataFrame()
    return (b[(b["n"] >= MIN_TRADES) & (b["exbest_avg_r"] > 0)].sort_values(["c20", "n"], ascending=[False, False],
                                                                            kind="mergesort") if len(b) else b)


def pit_members(lots: pd.DataFrame, n: int, assign: dict | None = None, log: list[dict] | None = None,
                start: str | None = None, cache: dict | None = None) -> tuple[dict[str, list[str]], dict[str, str]]:
    """No-hindsight membership (owner 2026-12-08: "fix the card to lead with no-hindsight numbers"): for every session
    date (from `start`), the top `n` as they stood the night BEFORE that session.
      - "recorded": the group this report published after the previous session (`membership_log`, kept from 12-08 on;
        it used that night's live / Graveyard-origin filters), when the log has that night;
      - "rebuilt": otherwise the same rule applied to the lots before the session only (>= MIN_TRADES lots, avg R
        without the best day > 0, ranked by C20, not Graveyard-origin by today's assignments; the "live now" filter
        cannot be known for past nights and is not applied back in time).
    Returns ({date: members}, {date: "recorded" | "rebuilt"})."""
    if not len(lots):
        return {}, {}
    ent = (assign or {}).get("setups") or {}
    rec = {e["after"]: (e.get("members") or {}).get(str(n)) for e in (log or []) if e.get("after")}
    dates = sorted(d for d in lots["date"].unique() if start is None or d >= start)
    every = sorted(lots["date"].unique())
    out, how = {}, {}
    for d in dates:
        i = every.index(d)
        prev = every[i - 1] if i else None
        if prev is not None and rec.get(prev) is not None:
            out[d], how[d] = list(rec[prev]), "recorded"
            continue
        if cache is None or d not in cache:
            el = _wf_proven(lots, d)
            ids = [s for s in (el.index if len(el) else []) if not graveyard_origin(ent.get(s))]
            if cache is None:
                out[d], how[d] = ids[:n], "rebuilt"
                continue
            cache[d] = ids
        out[d], how[d] = cache[d][:n], "rebuilt"
    return out, how


LOG_KEEP = 120                           # nights of recorded membership kept in the JSON


def progress(lots: pd.DataFrame, min_lots: int = 5, n: int = N_DEFAULT) -> list[dict]:
    """Owner 2026-12-03 ("progress since the transition from MarcoFlow"): one row per week (Monday start) of every
    closed live lot outside the Graveyard, all setups that traded that week (no hindsight selection): sessions, trades,
    win rate, total / avg R after costs, green sessions (summed R > 0) and how many setups with >= `min_lots` lots that
    week finished positive, plus the walk-forward top N: the candidates picked from the lots BEFORE that week only (>= MIN_TRADES
    lots, avg R without the best day > 0, ranked by C20; the live / Graveyard-origin filters are today's and are not
    applied back in time) and their R that week. Paper results, R after costs."""
    if not len(lots):
        return []
    x = lots.assign(week=(pd.to_datetime(lots["date"]) - pd.to_timedelta(pd.to_datetime(lots["date"]).dt.weekday, unit="D"))
                    .dt.strftime("%Y-%m-%d"))
    out = []
    for wk, g in x.groupby("week", sort=True):
        day = g.groupby("date")["r"].sum()
        st = g.groupby("setup")["r"].agg(["size", "sum"])
        st = st[st["size"] >= min_lots]
        el = _wf_proven(lots, wk)
        top = list(el.index[:n]) if len(el) else []
        tw = g[g["setup"].isin(top)]
        tday = tw.groupby("date")["r"].sum()
        out.append({"week": wk, "sessions": int(len(day)), "trades": int(len(g)), "win_rate": _r((g["r"] > 0).mean()),
                    "r": _r(g["r"].sum(), 1), "avg_r": _r(g["r"].mean()), "green_sessions": int((day > 0).sum()),
                    "setups": int(len(st)), "setups_positive": int((st["sum"] > 0).sum()),
                    "proven_at_start": int(len(el)),
                    "top": {"size": len(top), "trades": int(len(tw)), "r": _r(tw["r"].sum(), 1) if len(tw) else 0.0,
                            "avg_r": _r(tw["r"].mean()) if len(tw) else None,
                            "win_rate": _r((tw["r"] > 0).mean()) if len(tw) else None,
                            "green_sessions": int((tday > 0).sum()), "sessions": int(len(tday))}})
    return out


# ------------------------------------------------------------------------------------------- $100k account test
SIM_EQUITY = 100_000.0
SIM_RISKS = (0.5, 1.0, 2.0)           # % of the account risked per trade (1R), owner 2026-12-04: "aggressive amounts"
SIM_BP = 4.0                           # intraday buying power = 4x the start-of-day balance (pattern-day-trader margin)


def _week(dates: pd.Series) -> pd.Series:
    d = pd.to_datetime(dates)
    return (d - pd.to_timedelta(d.dt.weekday, unit="D")).dt.strftime("%Y-%m-%d")


def _sim_book(tr: pd.DataFrame, risk_pct: float) -> dict:
    """One $100k account trading `tr` (entry/exit times, entry, stop, r after costs): each trade risks risk_pct of the
    start-of-day balance; trades enter in time order while the open positions fit in SIM_BP x that balance - a trade
    that only partly fits is shrunk, one that fits < 10% is skipped. Balance compounds day to day."""
    eq, days, taken, skipped = SIM_EQUITY, [], 0, 0
    for day, g in tr.groupby("date", sort=True):
        sod = eq
        bp, risk = SIM_BP * sod, risk_pct / 100.0 * sod
        rows = list(g[["et", "xt", "entry", "rps", "r"]].itertuples(index=False))
        ev = sorted([(r.et, 1, i) for i, r in enumerate(rows)] + [(r.xt, 0, i) for i, r in enumerate(rows)],
                    key=lambda e: (e[0], e[1]))
        held, used, pnl = {}, 0.0, 0.0
        for _, kind, i in ev:
            r = rows[i]
            if kind == 1:
                want = risk / r.rps * r.entry
                room = bp - used
                if room <= 0.1 * want:
                    skipped += 1
                    continue
                fr = min(1.0, room / want)
                held[i] = want * fr
                used += want * fr
                pnl += r.r * risk * fr
                taken += 1
            elif i in held:
                used -= held.pop(i)
        eq += pnl
        days.append((day, pnl, eq))
    if not days:
        return {}
    df = pd.DataFrame(days, columns=["date", "pnl", "eq"])
    peak = np.maximum(df["eq"].cummax(), SIM_EQUITY)
    wk = df.assign(week=_week(df["date"])).groupby("week")["eq"].last()
    return {"final": int(round(eq)), "ret_pct": _r((eq / SIM_EQUITY - 1) * 100, 1),
            "max_dd_pct": _r(((df["eq"] - peak) / peak).min() * 100, 1), "worst_day": int(round(df["pnl"].min())),
            "green_sessions": int((df["pnl"] > 0).sum()), "sessions": int(len(df)), "taken": taken, "skipped": skipped,
            "weekly": [{"week": k, "eq": int(round(v))} for k, v in wk.items()]}


HEADLINE_RISK = "1"                      # the plain "$100k in ours vs $100k in the S&P 500" line uses 1% risk per trade


def vs_spy(books: list[dict], spy: dict | None, start: str, day: str) -> dict:
    """Owner 2026-12-16 ("investing in our system vs 500 needs to be more easily read. 100k in our system vs sp ...
    think of it more in terms of comparable % increase between the two"): each tradeable book (1% risk per trade) next to
    SPY (S&P 500, bought and held) from the same start - % change since the start and week by week, the gap in
    percentage points, and the $100,000 balances. Paper results, costs in."""
    real = [b for b in books if b.get("tradeable")]
    rk = lambda b: b["by_risk"].get(HEADLINE_RISK) or {}
    s_ret = (spy or {}).get("ret_pct")
    rows = [{"key": b["key"], "label": b["label"], "final": rk(b).get("final"), "ret_pct": rk(b).get("ret_pct"),
             "max_dd_pct": rk(b).get("max_dd_pct"),
             "gap_pts": _r(rk(b)["ret_pct"] - s_ret, 1) if s_ret is not None and rk(b).get("ret_pct") is not None else None}
            for b in real]
    eq = {b["key"]: {w["week"]: w["eq"] for w in rk(b).get("weekly", [])} for b in real}
    eq["spy"] = {w["week"]: w["eq"] for w in ((spy or {}).get("weekly") or [])}
    weeks = sorted(set().union(*[set(v) for v in eq.values()]))
    weekly, prev = [], {k: SIM_EQUITY for k in eq}
    for w in weeks:
        row = {"week": w}
        for k, v in eq.items():
            if v.get(w) is None:
                row[k] = None
                continue
            row[k] = {"eq": v[w], "week_pct": _r((v[w] / prev[k] - 1) * 100, 1), "since_pct": _r((v[w] / SIM_EQUITY - 1) * 100, 1)}
            prev[k] = v[w]
        weekly.append(row)
    sp = lambda v: "n/a" if v is None else f"{v:+.1f}%"
    lines = [f"Since {start}: S&P 500 (SPY, bought and held) {sp(s_ret)}"
             + (f" (${spy['final']:,} from ${int(SIM_EQUITY):,})" if spy else " - no SPY prices")]
    for r in rows:
        if r["ret_pct"] is not None:
            lines.append(f"Since {start}: {r['label']} {sp(r['ret_pct'])} (${r['final']:,} from ${int(SIM_EQUITY):,})"
                         + (f", {abs(r['gap_pts']):.1f} pts {'ahead of' if r['gap_pts'] >= 0 else 'behind'} the S&P 500"
                            if r["gap_pts"] is not None else ""))
    return {"start": start, "end": day, "risk_pct": float(HEADLINE_RISK),
            "spy": ({k: spy[k] for k in ("final", "ret_pct", "max_dd_pct")} if spy else None),
            "books": rows, "weekly": weekly, "lines": lines}


def account_sim(trades: pd.DataFrame, lots: pd.DataFrame, day: str, hindsight: list[str],
                spy_close: pd.Series | None = None) -> dict | None:
    """Owner 2026-12-04: what a real $100,000 account would have done, at aggressive risk per trade, with books that
    could have been traded (every live setup; the top 10 / top 5 picked each Monday from earlier trades only) kept apart
    from the hindsight book (today's top 10 applied back - shown only to measure how much picking after the fact
    flatters the numbers). Live journals outside the Graveyard, R after costs. Paper results."""
    need = {"strategy", "date", "entry_time", "exit_time", "entry", "stop", "r", "account"}
    if trades is None or not len(trades) or not need <= set(trades.columns) or not len(lots):
        return None
    t = trades[(trades["account"].astype(str) != GRAVEYARD) & (trades["date"].astype(str).str[:10] <= day)].copy()
    t["date"] = t["date"].astype(str).str[:10]
    t["et"] = pd.to_datetime(t["entry_time"].astype(str).str[:19], errors="coerce")
    t["xt"] = pd.to_datetime(t["exit_time"].astype(str).str[:19], errors="coerce")
    t["rps"] = (t["entry"].astype(float) - t["stop"].astype(float)).abs()
    t = t[t["et"].notna() & t["xt"].notna() & (t["rps"] > 0) & t["r"].notna()]
    t["week"] = _week(t["date"])
    picks = {}
    for wk in sorted(t["week"].unique()):
        el = _wf_proven(lots, wk)
        if len(el):
            picks[wk] = list(el.index)
    if not picks:
        return None
    start = min(picks)
    t = t[t["week"] >= start]
    pick = lambda n: t[[s in picks.get(w, [])[:n] for s, w in zip(t["strategy"], t["week"])]]
    books = [("all", "Every live setup (A–H + Gen)", True, t),
             ("top10", "Top 10, picked each Monday", True, pick(10)),
             ("top5", "Top 5, picked each Monday", True, pick(5)),
             ("hindsight10", "Today's top 10 applied back (hindsight)", False, t[t["strategy"].isin(hindsight[:10])])]
    out = []
    for key, label, real, tr in books:
        out.append({"key": key, "label": label, "tradeable": real, "trades": int(len(tr)),
                    "r": _r(tr["r"].sum(), 1), "by_risk": {f"{k:g}": _sim_book(tr, k) for k in SIM_RISKS}})
    spy = None
    if spy_close is not None and len(spy_close):
        c = pd.Series(spy_close.values, index=[str(x)[:10] for x in spy_close.index], dtype=float).sort_index()
        before, upto = c[c.index < start], c[c.index <= day]
        if len(before) and len(upto):
            path = upto[upto.index >= start] / before.iloc[-1]
            peak = np.maximum(path.cummax(), 1.0)
            wk = _week(pd.Series(path.index))
            spy = {"final": int(round(SIM_EQUITY * path.iloc[-1])), "ret_pct": _r((path.iloc[-1] - 1) * 100, 1),
                   "max_dd_pct": _r(((path - peak) / peak).min() * 100, 1),
                   "weekly": [{"week": w, "eq": int(round(SIM_EQUITY * v))}
                              for w, v in path.groupby(wk.values).last().items()]}
    return {"start": start, "end": day, "equity": int(SIM_EQUITY), "risks": list(SIM_RISKS), "bp_mult": SIM_BP,
            "books": out, "spy": spy, "vs_spy": vs_spy(out, spy, start, day),
            "note": (f"${int(SIM_EQUITY):,} start; each trade risks the stated % of the start-of-day balance (1R) and "
                     f"the balance compounds; open positions capped at {SIM_BP:g}x the balance (intraday margin), so "
                     f"trades that don't fit are shrunk or skipped in time order. Live paper trades, R after costs. "
                     f"Only the rows marked tradeable could have been run with real money; the hindsight row uses "
                     f"today's list and shows how much picking after the fact flatters results.")}


def build(trades: pd.DataFrame, assign: dict | None, day: str, ledger: list[dict] | None = None,
          prev: dict | None = None, n_default: int = N_DEFAULT, now: str | None = None,
          spy_close: pd.Series | None = None) -> dict:
    lots = C20.lots_frame(trades)
    lots = lots[lots["account"] != GRAVEYARD].reset_index(drop=True) if len(lots) else lots
    lots = lots[lots["date"] <= day] if len(lots) else lots
    el = eligibility(per_setup(lots), assign)
    first = str(lots["date"].min()) if len(lots) else None
    wins = windows(day, first)
    ledger = read_ledger() if ledger is None else ledger
    notes = {w["key"]: rule_notes(ledger, w["start"], w["end"], max_dates=1 if w["key"] == "all" else 3) for w in wins}
    # changes effective after the last closed session (the page's live row for the running session)
    notes["next"] = rule_notes(ledger, (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"), "9999-12-31")
    now = now or pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d %H:%M ET")
    ns = sorted(set(CHOICES) | {int(n_default)})
    top = members(el, max(ns))
    rows = []
    for s in top:
        r = el.loc[s]
        per = {w["key"]: window_stats(lots, [s], w["start"], w["end"]) for w in wins}
        rows.append({"setup": s, "rank": int(r["rank"]), "accounts": _label(r["accounts"]), "trades": int(r.n),
                     "sessions": int(r.days), "total_r": _r(r.total_r, 2), "avg_r": _r(r.avg_r), "c20": _r(r.c20),
                     "exbest_avg_r": _r(r.exbest_avg_r), "best_share": _r(r.best_share),
                     "one_day": bool(pd.notna(r.best_share) and r.best_share >= ONE_DAY), "piles_up": bool(r.piles_up),
                     "windows": {k: {"r": v["r"], "trades": v["trades"]} for k, v in per.items()}})
    groups, membership = {}, {}
    pm = (prev or {}).get("membership") or {}
    log = [e for e in ((prev or {}).get("membership_log") or []) if e.get("after") and e["after"] < day]
    pa = (prev or {}).get("asof")
    if pa and pa < day and not any(e["after"] == pa for e in log) and (prev or {}).get("groups"):
        # the group the previous file published (before membership_log existed): that night's record
        log.append({"after": pa, "members": {k: g.get("members") for k, g in prev["groups"].items()}})
        log.sort(key=lambda e: e["after"])
    cache: dict = {}
    for n in ns:
        m = members(el, n)
        pit, how = pit_members(lots, n, assign, log, cache=cache)
        groups[str(n)] = {"members": m, "size": len(m),
                          # headline: each session scored with the group picked the night before it (no hindsight)
                          "picked_before": {w["key"]: window_stats(lots, m, w["start"], w["end"], pit=pit) for w in wins},
                          "picked_before_basis": {"recorded": sum(v == "recorded" for v in how.values()),
                                                  "rebuilt": sum(v == "rebuilt" for v in how.values())},
                          # today's members applied to the whole window (hindsight: membership uses these results)
                          "windows": {w["key"]: window_stats(lots, m, w["start"], w["end"]) for w in wins}}
        old = pm.get(str(n)) or {}
        if old.get("members") is None:
            membership[str(n)] = {"members": m, "changed": now, "session": day, "added": m, "removed": [],
                                  "first_run": True}
        elif sorted(old["members"]) != sorted(m):
            membership[str(n)] = {"members": m, "changed": now, "session": day,
                                  "added": [s for s in m if s not in old["members"]],
                                  "removed": [s for s in old["members"] if s not in m], "first_run": False}
        else:
            membership[str(n)] = old
    excl = {"graveyard_origin": int((el["gy_origin"] & el["live"]).sum()),
            "low_rep": int((el["live"] & ~el["gy_origin"] & (el["n"] < MIN_TRADES)).sum()),
            "exbest_not_positive": int((el["live"] & ~el["gy_origin"] & (el["n"] >= MIN_TRADES)
                                        & ~(el["exbest_avg_r"] > 0)).sum()),
            "eligible": int(el["eligible"].sum())}
    log = (log + [{"after": day, "members": {str(n): members(el, n) for n in ns}}])[-LOG_KEEP:]
    return {
        "title": "Primary candidates",
        "definition": (f"The top N setups by the leaderboard's primary score (C20 = R of the first 20 lots per setup-day "
                       f"÷ (those lots + 20)) among setups live now outside the Graveyard, not Graveyard-origin, with "
                       f"≥ {MIN_TRADES} live trades and a positive avg R without their best day. Closed live lots of "
                       f"every non-Graveyard account, R after costs (LR8), identical signals once. Headline numbers "
                       f"score each session with the group as it stood the night before it (no hindsight); the "
                       f"'today's members' column applies today's group to the whole window (hindsight: today's "
                       f"group was picked using those same results)."),
        "n_default": int(n_default), "choices": ns, "min_trades": MIN_TRADES, "arena": ARENA,
        "asof": day, "generated": now, "first_session": first, "lots": int(len(lots)),
        "windows": wins, "rule_notes": notes, "groups": groups, "membership": membership, "setups": rows,
        "excluded": excl, "membership_log": log, "progress": progress(lots, n=int(n_default)),
        "account_sim": account_sim(trades, lots, day, members(el, 10), spy_close),
        "winning": WS.build(lots, spy_close),
        "history_note": "Before 2026-12-02 Testing H was the Primary account and Testing G was On Deck (same Alpaca "
                        "accounts and journals): lots before 12-02 in those accounts ran under the old names and rules.",
        "disclaimer": DISCLAIMER}


def last_closed_day(dates, now: pd.Timestamp | None = None) -> str:
    """Latest session in the journals that has CLOSED. A run during a weekday session (before 16:15 ET; e.g. a nightly
    cron GitHub delivered hours late, as on 2026-12-15 at 10:49 ET) must not stamp the running session as closed: that
    hid the dashboard's live "Today" row (it shows only for a session newer than the file's asof)."""
    now = now if now is not None else pd.Timestamp.now(tz="America/New_York")
    today = now.strftime("%Y-%m-%d")
    ds = sorted({str(d) for d in dates})
    if not ds:
        return today
    if ds[-1] >= today and now.weekday() < 5 and (now.hour, now.minute) < (16, 15):
        prior = [d for d in ds if d < today]
        return prior[-1] if prior else ds[-1]
    return ds[-1]


def keep_spy(doc: dict, prev: dict | None, day: str, err: str | None) -> dict:
    """Bug fix 2026-12-17: a failed SPY fetch in the scheduled build wrote null over the last good S&P 500 side, so
    "Ours vs the S&P 500" was blank most nights. On a failed fetch keep the previous file's SPY values (as solo_spy
    keeps its last card): account_sim.spy (same start only; vs_spy rebuilt from it) and winning.vs_spy. `spy_error`
    says why, `spy_asof` is the session the SPY side runs to (older than `asof` when kept)."""
    doc["spy_error"] = err
    if not err:
        doc["spy_asof"] = day
        return doc
    prev = prev or {}
    doc["spy_asof"] = prev.get("spy_asof") or prev.get("asof")
    pa, a = prev.get("account_sim") or {}, doc.get("account_sim")
    if a and pa.get("spy") and pa.get("start") == a.get("start"):
        a["spy"] = pa["spy"]
        a["vs_spy"] = vs_spy(a["books"], a["spy"], a["start"], a["end"])
    pw, w = prev.get("winning") or {}, doc.get("winning")
    if w and pw.get("vs_spy"):
        w["vs_spy"] = pw["vs_spy"]
    if not (a or {}).get("spy") and not (w or {}).get("vs_spy"):
        doc["spy_asof"] = None
    return doc


def add_daytypes(doc: dict, trades: pd.DataFrame, day: str, buckets: dict | None = None, err: str | None = None) -> dict:
    """SPY day-type columns (owner 2026-12-22, mcf/report/daytype.py) on each candidate row: 'Up / Flat / Down: avg R
    (trades)' on the card's own lots (non-Graveyard, LR8 R after costs, identical signals once) + the 'down-day only'
    flag. DISPLAY ONLY: no ranking, membership or gate reads it; known after the close, never a live switch."""
    lots = C20.lots_frame(trades) if trades is not None and len(trades) else pd.DataFrame(columns=["setup", "date", "r", "account"])
    lots = lots[(lots["account"] != GRAVEYARD) & (lots["date"] <= day)]
    if buckets is None:
        try:
            buckets, err = DTY.load(lots["date"].unique(), day)
        except Exception as e:  # noqa: BLE001 - display only
            buckets, err = {}, type(e).__name__
    rows = doc.get("setups") or []
    split = DTY.split(lots, buckets, only=[r["setup"] for r in rows]) if buckets and len(lots) else {}
    for r in rows:
        r["daytype"] = split.get(r["setup"])
    seen = set(lots["date"])
    doc["daytype"] = {"note": DTY.NOTE, "error": err,
                      "sessions": {b: sum(v == b for d, v in buckets.items() if d in seen) for b in DTY.BUCKETS},
                      "down_day_only": sorted(s for s, v in split.items() if v.get("down_day_only"))}
    return doc


def main_from(trades: pd.DataFrame, day: str, assign: dict | None = None) -> str:
    """Called by mcf.report.c20.main (nightly) with the journals it already read."""
    try:
        prev = json.loads(OUT.read_text())
    except (OSError, ValueError):
        prev = None
    err = None
    try:
        from .solo_spy import spy_closes
        spy = spy_closes(day, lookback_days=150)
        if spy is None or not len(spy):
            err = "no SPY daily bars returned"
    except Exception as e:      # no market data: keep the last good SPY side (below) and say so
        spy, err = None, f"{type(e).__name__}: {str(e)[:160]}"
    doc = build(trades, assign if assign is not None else C20._load_assign(), day, prev=prev, n_default=config_n(),
                spy_close=None if err else spy)
    add_daytypes(doc, trades, day)
    keep_spy(doc, prev, day, err)
    if err:
        print(f"::warning::SPY daily closes not fetched ({err}); kept the previous S&P 500 side "
              f"(as of {doc.get('spy_asof')})")
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    g = doc["groups"][str(doc["n_default"])]
    t, h = g["picked_before"]["today"], g["windows"]["today"]
    return (f"Primary candidates {day}: top {g['size']} ({doc['excluded']['eligible']} eligible); session {t['r']}R over "
            f"{t['trades']} trades, group picked the night before (today's members, hindsight: {h['r']}R) "
            f"-> {OUT.relative_to(ROOT)}")


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description="Primary candidates card (docs/live/primary_candidates.json)")
    ap.add_argument("--day", help="last completed session (default: latest lot date in the journals)")
    ap.add_argument("--remote", default="origin")
    a = ap.parse_args(argv)
    t = C20.read_journals(a.remote)["trades"]
    day = a.day or last_closed_day(t["date"] if len(t) else [])
    t = t[t["date"] <= day] if len(t) else t
    print(main_from(t, day))
    print(DISCLAIMER)
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    main()
