"""Setup Generator seat-fill tags and the side-by-side pick note (WK-06, 2027-01-02). DISPLAY ONLY: nothing here
ranks, picks, seats, blocks or changes a setup.

Tags on every pick line of a seat-fill note:
  * side (long / short)
  * "PROT-17 family" when the spec has an ORB-fail trigger (orb_fail_up / orb_fail_dn): docs/PROTECTED.md PROT-17 lists
    "Generator ORB-fail" among the failed families that return only through a mechanism change. The tag only makes
    the question visible; whether a fresh ORB-fail pick counts as that family returning is the owner's call.
  * pre-live Session replay signal-days by SPY day type (research/replay_prelive/records.jsonl, weight 0, record
    only): sessions with >= 1 replay trade out of the sessions replayed, split by mcf/report/daytype.py's bucket
    (SPY 09:50 -> close: up / flat / down; known only after the close, never a switch).
`side_by_side(rep)` renders the run report's current-basis picks next to the TRAD1 masked-basis picks
(tradability.py). Source labels: 2-year screen (pick stats), Session replay (pre-live) (signal-days).
Educational only - not financial advice.
"""
from __future__ import annotations

import json
from pathlib import Path

DISCLAIMER = "Educational only — not financial advice"
ORB_FAIL = ("orb_fail_up", "orb_fail_dn")
PROT17 = "PROT-17 family"
BUCKETS = ("up", "flat", "down")


def prot17(spec: dict | None = None, name: str | None = None) -> bool:
    """True when the pick has an ORB-fail trigger (spec conds, or 'ORBfail' in the setup id when no spec is given)."""
    if spec and spec.get("conds"):
        return any(c[0] in ORB_FAIL for c in spec["conds"])
    return "orbfail" in (name or "").lower()


def day_type_split(signal_days, window_days, buckets: dict) -> dict:
    """{bucket: [signal-days, sessions replayed]} + 'unknown' for sessions without a day-type tag."""
    sig = {str(d)[:10] for d in (signal_days or [])}
    out = {b: [0, 0] for b in BUCKETS}
    out["unknown"] = [0, 0]
    for d in sorted({str(x)[:10] for x in (window_days or [])} | sig):
        b = buckets.get(d) if buckets else None
        k = b if b in BUCKETS else "unknown"
        out[k][1] += 1
        out[k][0] += d in sig
    if out["unknown"] == [0, 0]:
        del out["unknown"]
    return out


def replay_records(path) -> dict:
    """setup id -> its newest pre-live Session replay record (research/replay_prelive/records.jsonl); {} if missing."""
    out = {}
    try:
        for line in Path(path).read_text().splitlines():
            if line.strip():
                x = json.loads(line)
                out[x.get("setup")] = x
    except (OSError, ValueError):
        return {}
    return out


def replay_tag(rec: dict | None, buckets: dict | None = None) -> str:
    """'pre-live Session replay signal-days (weight 0, record only): up 3/8, flat 1/5, down 0/7'."""
    head = "pre-live Session replay signal-days (weight 0, record only): "
    if not rec:
        return head + "no record yet"
    split = rec.get("signal_days_by_day_type")
    if split is None and rec.get("signal_days") is not None and buckets:
        split = day_type_split(rec["signal_days"], rec.get("window_days"), buckets)
    if not split:      # records written before WK-06 carry only the total
        return head + f"{rec.get('sessions_traded', 0)}/{rec.get('sessions', 0)} sessions (day-type split n/a: record predates WK-06)"
    return head + ", ".join(f"{b} {v[0]}/{v[1]}" for b, v in split.items())


def pick_tags(pick: dict, rec: dict | None = None, buckets: dict | None = None, replay: bool = True) -> str:
    spec = pick.get("spec") or {}
    tags = [spec.get("side") or ("short" if (pick.get("name") or "").endswith("-short") else "long")]
    if prot17(spec, pick.get("name")):
        tags.append(PROT17 + " (ORB-fail trigger)")
    if replay:
        tags.append(replay_tag(rec, buckets))
    return " · ".join(tags)


def _f(v, fmt="+.3f"):
    return "n/a" if v is None else format(v, fmt)


def _row(i, p, masked: bool, recs, buckets) -> str:
    sc = p["screen"]
    tr, va, rb = sc["train"], sc["valid"], sc.get("robust") or {}
    label = p.get("name") or p.get("display") or p.get("key")
    cells = [str(i), label, pick_tags(p, (recs or {}).get(p.get("name")), buckets, replay=not masked),
             f"{_f(tr['exp_r'])} / {_f(va['exp_r'])}", _f(sc.get("per_day"), ".1f"),
             _f(rb.get("avg_r_wo_best_day")), _f(rb.get("best_day_share"), ".0%"), _f(rb.get("day_t"), ".2f"),
             _f(rb.get("avg_r_wo_top2_days"))]
    if masked:
        t = sc.get("trad") or {}
        cells += [_f(t.get("blocked_share"), ".0%"), "yes" if p.get("also_current") else "no"]
    else:
        mv = p.get("masked_view") or {}
        t = mv.get("trad") or {}
        cells += [_f(t.get("blocked_share"), ".0%"),
                  f"{_f((mv.get('train') or {}).get('exp_r'))} / {_f((mv.get('valid') or {}).get('exp_r'))}",
                  ("yes" if mv.get("tier1") else "no") if mv else "n/a", "yes" if p.get("also_masked") else "no"]
    return "| " + " | ".join(cells) + " |"


def side_by_side(rep: dict, records=None, buckets: dict | None = None) -> str:
    """Markdown seat-fill note: current-basis picks (seated) next to TRAD1 masked-basis picks (report only)."""
    t = rep.get("tradability")
    recs = replay_records(records) if isinstance(records, (str, Path)) else (records or {})
    L = [DISCLAIMER, "",
         f"## Setup Generator {rep['date']}: pick lists side by side (WK-06)", "",
         f"Source: 2-year screen, open history, costs in; {rep['n_tried']} configurations scored. Not a tested edge. "
         "Seating uses the CURRENT basis only."]
    hd = ("| # | pick | tags | train / valid avg R | signals/day | avg R w/o best day | best-day share | day t "
          "| w/o top 2 days |")
    L += ["", "### Current basis (seated)", "",
          hd + " blocked by TRAD1 | TRAD1 train / valid (LR8) | tier 1 under TRAD1 | also on masked list |",
          "|" + "---|" * 13]
    L += [_row(i, p, False, recs, buckets) for i, p in enumerate(rep["picks"], 1)]
    if not t:
        L += ["", "Masked list: not built (run with `--tradability`)."]
        return "\n".join(L) + "\n"
    c = t["config"]
    L += ["", f"### Masked basis {c['id']} (report only, NOT seated; stats on kept trades, LR8 basis)", "",
          hd + " blocked by TRAD1 | also on current list |", "|" + "---|" * 11]
    L += [_row(i, p, True, recs, buckets) for i, p in enumerate(t["picks"], 1)]
    s = t["summary"]
    L += ["", f"- Tier 1: current {s['tier1_current']}, masked {s['tier1_masked']}; "
              f"{s['tier1_current_kept']} of the current tier 1 stay tier 1 under {c['id']}.",
          f"- Picks on both lists: {s['picks_on_both']} of {len(rep['picks'])}; sides current "
          f"{s['sides_current']['long']}L / {s['sides_current']['short']}S, masked {s['sides_masked']['long']}L / "
          f"{s['sides_masked']['short']}S; {PROT17} picks current {s['prot17_current']}, masked {s['prot17_masked']}.",
          f"- Mask {c['id']} (one configuration, {c['prereg']}): price >= ${c['min_price']:g}; exact cost filter "
          f"{c['cost_filter_r']}R; spread proxy {c['max_spread_bps']:g} bp / {c['max_spread_risk_frac']:.0%} of stop "
          "(GW17 model, over-blocks); shorts easy-to-borrow proxy (weak); LR8-basis R. " + (t.get("etb_note") or ""),
          f"- Caveat: {t['caveat']}",
          "- Forward bar (owner decision, scored once after both batches reach 10 sessions, Live): blocked share of "
          "signals at least 15 points lower AND >= 50% of picks signal within their first 3 sessions."]
    return "\n".join(L) + "\n"
