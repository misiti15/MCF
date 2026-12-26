"""Safe reading of the journal's `trades.meta` string (Fable review 2026-12-26, research/kestrel/fable_review_1226).

A Live `trades.meta` is the order's decision-time JSON (bid, ask, spread_bps, quote_dev_pct, quote_age_s, bar_age_min,
stop_cost_r, cap_qty, coid, ...) followed by tokens the reconcile step APPENDS at the exit:
`;touch_fill` (the lot was closed by its target), `;costs=lr8`, `;exit_parts=target:10@12.0,flatten:8@10.5`, `;SPYEXIT`.

The entry keys are never rewritten (present on 100% of lots for every exit reason, 47,843 lots 10-06..12-24), but a
parse that cuts at ONE named suffix, or not at all, fails on exactly the rows that carry another token - and
`;touch_fill` means "hit its target". Treating the failed rows as "feature missing" then leaks the outcome into an
entry-time feature (Kestrel-M v0: rank correlation +0.61 from this alone; research/kestrel/model/PLAN.md addendum A).

Use `entry_meta` for decision-time fields and `exit_tokens` for the appended ones; never mix them, and never use an
exit token as a feature of the entry. Research helper only: nothing on the trading path imports this module.
Educational only - not financial advice.
"""
from __future__ import annotations

import json

_DEC = json.JSONDecoder()
EXIT_TOKENS = ("touch_fill", "costs", "exit_parts", "SPYEXIT", "spy_exit")


def split_meta(meta) -> tuple[dict, str]:
    """(decision-time dict, the rest of the string after the JSON object). ({}, whole string) when there is no JSON."""
    s = "" if meta is None else str(meta)
    t = s.lstrip()
    if t.startswith("{"):
        try:
            obj, end = _DEC.raw_decode(t)
            if isinstance(obj, dict):
                return obj, t[end:]
        except ValueError:
            pass
    return {}, s


def entry_meta(meta) -> dict:
    """The decision-time JSON of a `trades.meta` / `orders.meta` / `signals.info` string, whatever was appended later."""
    return split_meta(meta)[0]


def exit_tokens(meta) -> dict:
    """The `;key=value` / `;flag` tokens appended after the JSON (flags map to True). Outcome information."""
    out: dict = {}
    for tok in split_meta(meta)[1].split(";"):
        tok = tok.strip()
        if not tok:
            continue
        k, sep, v = tok.partition("=")
        out[k] = v if sep else True
    return out
