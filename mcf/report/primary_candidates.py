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


def window_stats(lots: pd.DataFrame, setups: list[str], start: str, end: str) -> dict:
    """The group's lots in [start, end]: combined R, trades, avg R per trade, R per setup, green sessions and the same
    without the best session."""
    n_set = len(setups)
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
        prior = lots[lots["date"] < wk].reset_index(drop=True)
        b = per_setup(prior) if len(prior) else pd.DataFrame()
        el = (b[(b["n"] >= MIN_TRADES) & (b["exbest_avg_r"] > 0)].sort_values(["c20", "n"], ascending=[False, False],
                                                                                 kind="mergesort") if len(b) else b)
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


def build(trades: pd.DataFrame, assign: dict | None, day: str, ledger: list[dict] | None = None,
          prev: dict | None = None, n_default: int = N_DEFAULT, now: str | None = None) -> dict:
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
    for n in ns:
        m = members(el, n)
        groups[str(n)] = {"members": m, "size": len(m),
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
    return {
        "title": "Primary candidates",
        "definition": (f"The top N setups by the leaderboard's primary score (C20 = R of the first 20 lots per setup-day "
                       f"÷ (those lots + 20)) among setups live now outside the Graveyard, not Graveyard-origin, with "
                       f"≥ {MIN_TRADES} live trades and a positive avg R without their best day. Closed live lots of "
                       f"every non-Graveyard account, R after costs (LR8), identical signals once. Each window applies "
                       f"today's members to the whole window."),
        "n_default": int(n_default), "choices": ns, "min_trades": MIN_TRADES, "arena": ARENA,
        "asof": day, "generated": now, "first_session": first, "lots": int(len(lots)),
        "windows": wins, "rule_notes": notes, "groups": groups, "membership": membership, "setups": rows,
        "excluded": excl, "progress": progress(lots, n=int(n_default)),
        "history_note": "Before 2026-12-02 Testing H was the Primary account and Testing G was On Deck (same Alpaca "
                        "accounts and journals): lots before 12-02 in those accounts ran under the old names and rules.",
        "disclaimer": DISCLAIMER}


def main_from(trades: pd.DataFrame, day: str, assign: dict | None = None) -> str:
    """Called by mcf.report.c20.main (nightly) with the journals it already read."""
    try:
        prev = json.loads(OUT.read_text())
    except (OSError, ValueError):
        prev = None
    doc = build(trades, assign if assign is not None else C20._load_assign(), day, prev=prev, n_default=config_n())
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    g = doc["groups"][str(doc["n_default"])]
    t = g["windows"]["today"]
    return (f"Primary candidates {day}: top {g['size']} ({doc['excluded']['eligible']} eligible); session {t['r']}R over "
            f"{t['trades']} trades -> {OUT.relative_to(ROOT)}")


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(description="Primary candidates card (docs/live/primary_candidates.json)")
    ap.add_argument("--day", help="last completed session (default: latest lot date in the journals)")
    ap.add_argument("--remote", default="origin")
    a = ap.parse_args(argv)
    t = C20.read_journals(a.remote)["trades"]
    day = a.day or (str(t["date"].max()) if len(t) else pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"))
    print(main_from(t, day))
    print(DISCLAIMER)
    return json.loads(OUT.read_text())


if __name__ == "__main__":
    main()
