"""Winning setups card (owner 2026-12-04: "MCF's progress day over day, week over week, valued by the total of winning
setups ... is MCF's goal of a sustainably profitable, SPY-beating Primary account progressing?"). Report only: it never
trades and changes no setup, exit or account.

Four levels, owner-approved 2026-12-04. Each is judged with the closed live lots up to that day only (no hindsight), every
account except the Graveyard, LR8 R after costs, identical signals once:
  - Rated          >= 30 live trades AND >= 15 sessions traded (owner BAR-LEVELS = "30-15", 2026-12-17; was >= 20
                   trades; config report.winning_levels, default = the vetted book's 30/15 bar)
  - Contender      Rated + total R > 0 + avg R without the best day > 0
  - Winning        Contender + best day < 50% of the total R (no `1 day` tag) + green on >= 50% of the sessions it traded
  - Primary-grade  Winning + >= 10 sessions traded + positive over its last 10 traded sessions + total R >= its worst
                   drawdown of cumulative R
Outputs (primary_candidates.json "winning"):
  - daily / weekly counts at each level;
  - the forward check: setups at each level at the start of a week and their R that week (what a Monday pick earned);
  - today's Contenders with the standards each one misses;
  - versus SPY at equal risk: the Monday-picked Contender book with risk per R set before each session so its daily
    swings match SPY's over the trailing 20 sessions (capped at 2% per R), next to SPY with 100% of the account in it.
Educational only - not financial advice."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .vetted_book import BARS, DEFAULT_BAR


def _rated_bar() -> tuple[int, int]:
    """Rated bar (trades, sessions traded): config report.winning_levels {rated_trades, rated_sessions}; default = the
    vetted book's 30/15 bar (owner BAR-LEVELS = "30-15", 2026-12-17; was >= 20 trades, no session floor)."""
    t, s = BARS[DEFAULT_BAR]["trades"], BARS[DEFAULT_BAR]["sessions"]
    try:
        from ..config import load_config

        c = ((load_config() or {}).get("report") or {}).get("winning_levels") or {}
        return int(c.get("rated_trades", t)), int(c.get("rated_sessions", s))
    except Exception:
        return t, s


MIN_TRADES, MIN_SESSIONS = _rated_bar()
ONE_DAY = 0.5
GREEN_MIN = 0.5
PRIMARY_SESSIONS = 10
RECENT = 10
LEVELS = ("rated", "contender", "winning", "primary")
LABELS = {"rated": "Rated", "contender": "Contender", "winning": "Winning", "primary": "Primary-grade"}
VOL_WINDOW, VOL_MIN, MAX_RISK = 20, 5, 0.02
DISCLAIMER = "Educational only — not financial advice."


def _r(v, nd=2):
    return None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), nd)


def _week(dates: pd.Series) -> pd.Series:
    d = pd.to_datetime(dates)
    return (d - pd.to_timedelta(d.dt.weekday, unit="D")).dt.strftime("%Y-%m-%d")


def setup_stats(lots: pd.DataFrame) -> pd.DataFrame:
    """Per setup over `lots` (setup, date, r): n, days, total_r, best_day_r, exbest_avg_r, best_share, green_rate,
    last10_r, max_dd_r (deepest fall of cumulative session R from its peak, peak floored at 0)."""
    cols = ["n", "days", "total_r", "best_day_r", "exbest_avg_r", "best_share", "green_rate", "last10_r", "max_dd_r"]
    if lots is None or not len(lots):
        return pd.DataFrame(columns=cols)
    d = (lots.groupby(["setup", "date"])["r"].agg(["size", "sum"]).reset_index()
         .sort_values(["setup", "date"], kind="mergesort").reset_index(drop=True))
    g = d.groupby("setup")
    n, tot, days = g["size"].sum(), g["sum"].sum(), g.size()
    best = d.sort_values(["setup", "sum"], ascending=[True, False], kind="mergesort").groupby("setup").head(1).set_index("setup")
    n_ex = n - best["size"].reindex(n.index)
    exbest = pd.Series(np.where(n_ex > 0, (tot - best["sum"].reindex(n.index)) / n_ex.where(n_ex > 0, 1), np.nan), index=n.index)
    share = pd.Series(np.where(tot > 0, best["sum"].reindex(n.index) / tot.where(tot > 0, 1), np.nan), index=n.index)
    green = (d["sum"] > 0).groupby(d["setup"]).mean()
    last = d.groupby("setup").tail(RECENT).groupby("setup")["sum"].sum()
    cum = g["sum"].cumsum()
    peak = cum.groupby(d["setup"]).cummax().clip(lower=0)
    dd = (peak - cum).groupby(d["setup"]).max()
    return pd.DataFrame({"n": n, "days": days, "total_r": tot, "best_day_r": best["sum"].reindex(n.index),
                         "exbest_avg_r": exbest, "best_share": share, "green_rate": green, "last10_r": last,
                         "max_dd_r": dd})[cols]


def levels(b: pd.DataFrame) -> pd.DataFrame:
    """Boolean columns rated / contender / winning / primary per setup (each level includes the one before)."""
    if not len(b):
        return pd.DataFrame(columns=list(LEVELS), dtype=bool)
    rated = (b["n"] >= MIN_TRADES) & (b["days"] >= MIN_SESSIONS)
    cont = rated & (b["total_r"] > 0) & (b["exbest_avg_r"] > 0)
    win = cont & (b["best_share"] < ONE_DAY) & (b["green_rate"] >= GREEN_MIN)
    prim = win & (b["days"] >= PRIMARY_SESSIONS) & (b["last10_r"] > 0) & (b["total_r"] >= b["max_dd_r"])
    return pd.DataFrame({"rated": rated, "contender": cont, "winning": win, "primary": prim})


def misses(r: pd.Series) -> list[str]:
    """The Winning / Primary-grade standards a Contender misses, in plain words."""
    out = []
    if not (r["best_share"] < ONE_DAY):
        out.append(f"1 day ({r['best_share']:.0%} of its R)")
    if not (r["green_rate"] >= GREEN_MIN):
        out.append(f"green {r['green_rate']:.0%} of sessions")
    if r["days"] < PRIMARY_SESSIONS:
        out.append(f"{int(r['days'])} sessions")
    if not (r["last10_r"] > 0):
        out.append("last 10 sessions ≤ 0R")
    if not (r["total_r"] >= r["max_dd_r"]):
        out.append(f"drawdown {r['max_dd_r']:.1f}R > total")
    return out


def _counts(lots: pd.DataFrame) -> dict:
    lv = levels(setup_stats(lots))
    return {k: int(lv[k].sum()) if len(lv) else 0 for k in LEVELS}


def daily(lots: pd.DataFrame) -> list[dict]:
    """Counts at each level after every session, judged with the lots up to that session."""
    return [{"date": d, **_counts(lots[lots["date"] <= d])} for d in sorted(lots["date"].unique())]


def weekly(lots: pd.DataFrame) -> list[dict]:
    """Per week: counts at each level at the end of the week, and the forward check - the setups at each level at the
    START of the week (lots before it only) and what they made that week."""
    x = lots.assign(week=_week(lots["date"]))
    out = []
    for wk, g in x.groupby("week", sort=True):
        prior = x[x["date"] < wk]
        lv = levels(setup_stats(prior)) if len(prior) else levels(pd.DataFrame())
        fwd = {}
        for k in ("contender", "winning", "primary"):
            picks = list(lv.index[lv[k]]) if len(lv) else []
            gg = g[g["setup"].isin(picks)]
            per = gg.groupby("setup")["r"].sum()
            fwd[k] = {"picked": len(picks), "traded": int(len(per)), "positive": int((per > 0).sum()),
                      "trades": int(len(gg)), "r": _r(gg["r"].sum(), 1) if len(gg) else 0.0}
        out.append({"week": wk, "end": str(g["date"].max()), "sessions": int(g["date"].nunique()),
                    "counts": _counts(x[x["date"] <= g["date"].max()]), "forward": fwd})
    return out


def contender_book(lots: pd.DataFrame) -> pd.Series:
    """Daily R of the book that trades, each week, the setups that were Contenders at the start of that week."""
    x = lots.assign(week=_week(lots["date"]))
    parts = []
    for wk, g in x.groupby("week", sort=True):
        prior = x[x["date"] < wk]
        lv = levels(setup_stats(prior)) if len(prior) else levels(pd.DataFrame())
        picks = list(lv.index[lv["contender"]]) if len(lv) else []
        days = sorted(g["date"].unique())
        parts.append(g[g["setup"].isin(picks)].groupby("date")["r"].sum().reindex(days, fill_value=0.0))
    return pd.concat(parts).sort_index() if parts else pd.Series(dtype=float)


def vs_spy(book: pd.Series, spy_close: pd.Series | None, start: str | None = None) -> dict | None:
    """The book at SPY's risk: before each session, % of the account per 1R = stdev(SPY daily %) / stdev(book daily R)
    over the trailing VOL_WINDOW sessions (>= VOL_MIN of them, else no trade that day), capped at MAX_RISK; compounded.
    SPY = 100% of the account in SPY, close to close. Same sessions for both."""
    if spy_close is None or not len(spy_close) or not len(book):
        return None
    c = pd.Series(spy_close.values, index=[str(i)[:10] for i in spy_close.index], dtype=float).sort_index()
    ret = c.pct_change()
    s = pd.DataFrame({"r": book, "spy": ret.reindex(book.index)}).dropna()
    if start:
        s = s[s.index >= start]
    if len(s) < VOL_MIN + 1:
        return None
    risk = []
    for i in range(len(s)):
        w = s.iloc[max(0, i - VOL_WINDOW):i]
        sd = w["r"].std() if len(w) >= VOL_MIN else np.nan
        risk.append(min(MAX_RISK, w["spy"].std() / sd) if sd and np.isfinite(sd) and sd > 0 else 0.0)
    s["risk"] = risk
    s = s[s.index >= s.index[VOL_MIN]]     # both lines start once the book has a risk

    def path(r):
        eq = (1 + r).cumprod()
        peak = np.maximum(eq.cummax(), 1.0)
        return {"ret_pct": _r((eq.iloc[-1] - 1) * 100, 1), "max_dd_pct": _r(((eq - peak) / peak).min() * 100, 1)}

    return {"start": str(s.index[0]), "end": str(s.index[-1]), "sessions": int(len(s)),
            "avg_risk_pct": _r(s["risk"].mean() * 100, 3), "r": _r(s["r"].sum(), 1),
            "book": path(s["risk"] * s["r"]), "spy": path(s["spy"])}


def build(lots: pd.DataFrame, spy_close: pd.Series | None = None) -> dict | None:
    """`lots`: lots_frame of closed live lots outside the Graveyard, up to the last session (setup, date, r)."""
    if lots is None or not len(lots):
        return None
    lots = lots[["setup", "date", "r"]].assign(date=lots["date"].astype(str).str[:10])
    b = setup_stats(lots)
    lv = levels(b)
    cur = b[lv["contender"]].join(lv).sort_values("total_r", ascending=False)
    rows = [{"setup": s, "level": "primary" if r.primary else "winning" if r.winning else "contender",
             "trades": int(r.n), "sessions": int(r.days), "total_r": _r(r.total_r, 1), "exbest_avg_r": _r(r.exbest_avg_r, 3),
             "best_share": _r(r.best_share), "green_rate": _r(r.green_rate), "last10_r": _r(r.last10_r, 1),
             "max_dd_r": _r(r.max_dd_r, 1), "misses": misses(r)} for s, r in cur.iterrows()]
    wk = weekly(lots)
    return {
        "asof": str(lots["date"].max()), "first_session": str(lots["date"].min()),
        "levels": [{"key": k, "label": LABELS[k]} for k in LEVELS],
        "definition": {"rated": f"≥ {MIN_TRADES} live trades and ≥ {MIN_SESSIONS} sessions traded",
                       "contender": "Rated, total R above 0 and avg R without its best day above 0",
                       "winning": f"Contender, best day under {ONE_DAY:.0%} of its R and green on ≥ {GREEN_MIN:.0%} of the "
                                  f"sessions it traded",
                       "primary": f"Winning, ≥ {PRIMARY_SESSIONS} sessions traded, positive over its last {RECENT} "
                                  f"sessions, and total R at least its worst drawdown"},
        "now": _counts(lots), "live_setups": int(len(b)), "daily": daily(lots), "weekly": wk, "contenders": rows,
        "vs_spy": vs_spy(contender_book(lots), spy_close),
        "note": ("Each day's levels use only the trades up to that day, so no setup is graded with hindsight. Forward "
                 "check = the setups at a level at the start of the week and their R that week. Versus SPY: the book "
                 "trades the Contenders picked each Monday, sized before each session so its daily swings match SPY's "
                 "over the last 20 sessions (same risk); SPY = the whole account in SPY. Closed live paper trades, every "
                 "account except the Graveyard, R after costs. " + DISCLAIMER),
    }
