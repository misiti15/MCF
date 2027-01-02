"""Target-exit line for the EOD report and the Daily Brief (HK-0102, GW10 proposal 1). REPORT / DISPLAY ONLY: no setup,
exit, sizing, filter, order or admission change, and never read by the live runner.

Why (research/bdi/greenweek_0102/targets/NOTES.md, branch claude/charming-mccarthy-i3rhhr): about half of all lots have no
target at all (hold-style exits), so "targets hit on 10% of lots" mixes two things. The line shows target exits as a share
of ALL lots and as a share of the lots that HAVE a target (journal `target` not null), with that session's SPY
09:50->15:55 range beside it, so a quiet tape is not read as a broken exit.

SPY 09:50->15:55 range = (highest high - lowest low) of the SPY bars from 09:50 to 15:55 ET, divided by the 09:50 price
(close of the last bar before 09:50), in % - the same measure as the GW10 study (post950_range%). On a half day the
bars simply end at the early close. Source: Alpaca SIP SPY bars (read-only GET by the caller), Live session.
Educational only — not financial advice.
"""
from __future__ import annotations

import pandas as pd

TZ = "America/New_York"
START, END = 950, 1555          # HHMM, bar start times (a bar that starts at 15:55 is the last one counted on 1-minute bars)
NOTE = ("Target exits among lots that have a target (journal target set at entry); lots without a target use hold-style "
        "exits. SPY 09:50→15:55 range = high-low of SPY bars 09:50-15:55 ET / the 09:50 price (GW10 measure). "
        "Display only: nothing here changes a setup, exit or rule.")


def target_stats(tr: pd.DataFrame) -> dict:
    """Closed lots -> {lots, target_exits, with_target, no_target, share_all, share_of_target_lots} (shares 0..1 or None)."""
    n = int(len(tr)) if tr is not None else 0
    if not n:
        return {"lots": 0, "target_exits": 0, "with_target": 0, "no_target": 0, "share_all": None,
                "share_of_target_lots": None}
    has = tr["target"].notna() if "target" in tr else pd.Series(False, index=tr.index)
    hit = (tr["exit_reason"].astype(str) == "target") if "exit_reason" in tr else pd.Series(False, index=tr.index)
    k, m = int(hit.sum()), int(has.sum())
    k_t = int((hit & has).sum())
    return {"lots": n, "target_exits": k, "with_target": m, "no_target": n - m,
            "target_exits_of_target_lots": k_t,
            "share_all": round(k / n, 4), "share_of_target_lots": round(k_t / m, 4) if m else None}


def _frame(bars: pd.DataFrame) -> pd.DataFrame:
    ts = pd.DatetimeIndex(pd.to_datetime(bars["ts"], utc=True) if "ts" in bars else bars.index)
    ts = ts.tz_localize("UTC") if ts.tz is None else ts
    ts = ts.tz_convert(TZ)
    return pd.DataFrame({"date": ts.strftime("%Y-%m-%d"), "tod": ts.hour * 100 + ts.minute,
                         "high": pd.Series(bars["high"]).astype(float).to_numpy(),
                         "low": pd.Series(bars["low"]).astype(float).to_numpy(),
                         "close": pd.Series(bars["close"]).astype(float).to_numpy()})


def spy_ranges(bars: pd.DataFrame | None) -> dict[str, float]:
    """SPY bars (tz-aware index or `ts` column; high/low/close) -> {date: 09:50->15:55 range in %} for every session that
    has a bar before 09:50 and at least one bar in the window."""
    if bars is None or not len(bars):
        return {}
    x = _frame(bars)
    out = {}
    for d, g in x.groupby("date"):
        ref = g[g.tod < START]
        w = g[(g.tod >= START) & (g.tod <= END)]
        if not len(ref) or not len(w):
            continue
        p = float(ref["close"].iloc[-1])
        if p > 0:
            out[d] = round((float(w["high"].max()) - float(w["low"].min())) / p * 100, 3)
    return out


def _pct(v) -> str:
    return "–" if v is None else f"{v * 100:.0f}%"


def line(st: dict, spy_range: float | None) -> str:
    """One plain sentence: target exits of all lots, of lots with a target, and SPY's 09:50->15:55 range."""
    rng = "SPY 09:50→15:55 range not available" if spy_range is None else f"SPY 09:50→15:55 range {spy_range:.2f}%"
    if not st.get("lots"):
        return f"Target exits: no closed lots. {rng}."
    tl = (f"{st['target_exits_of_target_lots']} of the {st['with_target']} lots that have a target "
          f"({_pct(st['share_of_target_lots'])})") if st["with_target"] else "no lot had a target"
    return (f"Target exits: {st['target_exits']} of {st['lots']} lots ({_pct(st['share_all'])}); {tl}; "
            f"{st['no_target']} lots had no target (hold-style exits). {rng}.")


def history(tr: pd.DataFrame, ranges: dict[str, float], day: str, n: int = 5) -> list[dict]:
    """The last `n` sessions up to `day` (exact dates): target share of target lots next to the SPY range."""
    if tr is None or not len(tr):
        return []
    d = tr["date"].astype(str)
    rows = []
    for s in sorted(x for x in d.unique() if x <= day)[-n:]:
        st = target_stats(tr[d == s])
        rows.append({"date": s, **st, "spy_range_pct": ranges.get(s)})
    return rows
