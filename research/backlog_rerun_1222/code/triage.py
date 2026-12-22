"""BLR-1222 step 1-2: inventory + triage of every line in research/backlog.jsonl (read-only).

Buckets (first match wins, in this order; rules fixed before any scoring, see PREREG.md):
  ACTIVE      status live / probation / testing / lane-candidate / finalist / forward_wait / holdout_passed / proposed:
              already in the system or in a later stage -> not "parked or untested"; out of scope
  TESTED      parked / rework / holdout_failed / failed_locked / retired AND a recorded score (configs_tried > 0,
              verdict, result, locked_result, or numbers in the notes): already failed a pre-registered test -> skip
  GUARD       on the rule-26 guardrail list (top-5 execution tunes, CWT12/CWT14 variants, -FD copies, day-type /
              day-class switches and index gates, hedges, sizing tilts, trade / entry / stacking caps, latency /
              limit-entry / streaming, per-setup filters or exits from short live samples, earlier exits on gap-down
              short fades) -> flagged, not scored
  LOSER-COPY  a copy / rework of a parent with >= 100 live trades and live avg R <= 0 (docs/live/c20.json 12-21)
  NOT-SETUP   ops / infrastructure / analysis / research / reporting / portfolio items and account-mechanics risk
              rules: not an entry idea, cannot be scored on the 2-year screen
  DESIGN      rot3 "setup design" rows for existing live setups (parameter work on a live setup = Workbench domain)
  NON-INTRA   swing / long-term / crypto / options sleeves: not scorable on the intraday screen
  DATA        needs data this container / the 2-year screen does not have (news, earnings or macro calendar,
              pre-market, options, short volume, fundamentals, tick / quote / footprint, IPO or index-add lists,
              insider filings, night session, Reddit posts)
  SCORE       the rest: untested (or never-scored) single-stock / ETF entry ideas computable from lab frames + daily
              bars + the 09:30-09:50 opening range -> coded and scored (score.py)
Writes inventory.csv (every line) and triage_counts.json. Educational only - not financial advice."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]

ACTIVE = {"live", "probation", "testing", "lane-candidate", "finalist", "forward_wait", "holdout_passed", "proposed"}
TESTED_ST = {"parked", "failed", "rework", "holdout_failed", "failed_locked", "retired"}
NUM = re.compile(r"(-?\+?0?\.\d{2,}\s*R|t\s*[-+]?\d\.\d|n\s*=?\s*\d{2,}|configs?\b|\d+\s+configs)", re.I)
GUARD = [
    ("top-5 execution tune", re.compile(r"top-5 execution tune|top5 execution|nightly top-5", re.I)),
    ("CWT12/CWT14 variant", re.compile(r"\bCWT1[24]", re.I)),
    ("-FD copy", re.compile(r"automatic -FD|-FD copy|full-day copy", re.I)),
    ("day-type / day-class / index gate", re.compile(r"day[- ]?type|day[- ]?class|trend[- ]?day|chop[- ]?day|"
                                                     r"SPY.{0,40}(gate|veto|skip|against|above its open|below its open)|"
                                                     r"index[- ]gat|compass|split tape|up-confirmed|regime (gate|switch)|"
                                                     r"\bgate\b.{0,30}(SPY|QQQ|IWM|index|breadth)|turbulence|correlation-acceleration|"
                                                     r"overnight drift|ASYM1|WASH1|NEWSY1|MAC10", re.I)),
    ("hedge", re.compile(r"hedg|beta-?neutral|market-neutral", re.I)),
    ("sizing tilt", re.compile(r"siz(e|ing)\b|half[- ]size|2x\b|risk-normali", re.I)),
    ("trade / entry / stacking cap", re.compile(r"\bcap\b|caps\b|stacking|one lot per|one position per|max per|"
                                                r"one bet|twin group|cooldown|latch|brake|halt|debut lot", re.I)),
    ("latency / limit-entry / streaming", re.compile(r"latency|streaming|limit[- ]at[- ]mid|limit entry|tape-based", re.I)),
    ("earlier exit on gap-down short fades", re.compile(r"(gap-?d(ow)?n|gapdn).{0,60}(exit|scratch|no-progress)|"
                                                        r"(exit|scratch|no-progress).{0,60}(gap-?d(ow)?n|gapdn)", re.I)),
]
NOTSETUP_CAT = {"ops", "infrastructure", "analysis", "research", "portfolio", "execution"}
NONINTRA = re.compile(r"\bswing\b|long-term|long-hold|longhold|crypto|sleeve|ETF 3y|monthly|PEAD|"
                      r"\bEW\b|options sleeve|3-year total", re.I)
DATA = re.compile(r"news|headline|earnings|catalyst|calendar|pre-?market|premkt|PMH|options|OPRA|short[- ]volume|FINRA|"
                  r"fundamental|valuation|P/E|footprint|bid-ask delta|tick|quote|NBBO|\bIPO\b|new-listing|index-addition|"
                  r"S&P 500 addition|\bIDXADD|insider|Form 4|night[- ]session|23/5|reddit\.com|r/ai_trading|FOMC|"
                  r"NFP|CPI|macro|VIX9D|VIX3M|sentiment|FinBERT|1-minute strategy class|1-min candles|1-min strategy|"
                  r"country|industry|same-industry|sector-ETF relative|sector ETF|XLK|defensive|low-beta|"
                  r"MarcoFlow history|shadow signals|own forward data", re.I)
RISKMECH = re.compile(r"account|book|slot|per-setup|per setup|re-entry|reentry|stop on|stop cluster|spread-floor|"
                      r"sanity filter|cost model|exposure|refire|scale-out|giveback|profit lock|halt", re.I)


def live_records():
    d = json.loads((ROOT / "docs/live/c20.json").read_text())["setups"]
    return {k: (v.get("n", 0), v.get("avg_r")) for k, v in d.items()}


def classify(e: dict, live: dict) -> tuple[str, str]:
    st = e.get("status") or ""
    text = " ".join(str(e.get(k) or "") for k in ("id", "title", "hypothesis", "source"))
    notes = " ".join(str(e.get(k) or "") for k in ("notes", "verdict", "result", "locked_result", "evidence"))
    scored = bool(e.get("configs_tried")) or any(e.get(k) for k in ("verdict", "result", "locked_result")) \
        or (st in TESTED_ST and bool(NUM.search(notes)))
    if st in ACTIVE:
        return "ACTIVE", f"status {st}"
    if st in TESTED_ST and scored:
        return "TESTED", f"status {st}; scored (configs_tried={e.get('configs_tried')})"
    for name, rx in GUARD:
        if rx.search(text) or (name == "top-5 execution tune" and rx.search(str(e.get("source")))):
            return "GUARD", name
    par = e.get("parent") or ""
    for p in re.split(r"[ ,;]+", str(par)):
        p = p.replace("live-", "")
        if p in live and live[p][0] >= 100 and (live[p][1] or 0) <= 0:
            return "LOSER-COPY", f"parent {p}: live n {live[p][0]}, avg R {live[p][1]}"
    cat = e.get("category") or ""
    if cat in NOTSETUP_CAT or (cat in ("risk", "sizing", "gate") and RISKMECH.search(text)) or cat == "risk":
        return "NOT-SETUP", f"category {cat}: book / account mechanics or reporting, not an entry idea"
    if str(e.get("id", "")).startswith("rot3-") or "Setup design:" in str(e.get("title")):
        return "DESIGN", "parameter design of an existing live setup (Workbench domain)"
    if NONINTRA.search(text):
        return "NON-INTRA", "not an intraday entry (swing / long-term / crypto / sleeve)"
    if DATA.search(text + " " + notes):
        m = DATA.search(text + " " + notes).group(0)
        return "DATA", f"needs data not on the 2-year screen ({m})"
    if cat in ("exit",):
        return "NOT-SETUP", "exit overlay on existing setups (scored per parent, not as a new idea)"
    return "SCORE", "untested entry idea, computable on the 2-year screen"


def main():
    live = live_records()
    rows = [json.loads(l) for l in (ROOT / "research/backlog.jsonl").read_text().splitlines() if l.strip()]
    out = []
    for i, e in enumerate(rows):
        b, why = classify(e, live)
        out.append({"line": i + 1, "id": e.get("id"), "status": e.get("status"), "category": e.get("category"),
                    "added": e.get("added"), "source": str(e.get("source"))[:80],
                    "ever_scored": "yes" if (e.get("configs_tried") or e.get("verdict") or e.get("result")) else "no",
                    "configs_tried": e.get("configs_tried") or 0, "bucket": b, "why": why,
                    "title": str(e.get("title"))[:140]})
    with open(HERE / "inventory.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    c = Counter(r["bucket"] for r in out)
    cs = Counter((r["status"], r["bucket"]) for r in out)
    g = Counter(r["why"] for r in out if r["bucket"] == "GUARD")
    res = {"lines": len(out), "buckets": dict(c), "status_x_bucket": {f"{a}|{b}": n for (a, b), n in sorted(cs.items())},
           "guard_reasons": dict(g), "ever_scored": Counter(r["ever_scored"] for r in out),
           "score_ids": [r["id"] for r in out if r["bucket"] == "SCORE"]}
    (HERE / "triage_counts.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: res[k] for k in ("lines", "buckets", "guard_reasons")}, indent=1))
    for r in out:
        if r["bucket"] == "SCORE":
            print(r["line"], r["id"], "|", r["status"], "|", r["title"][:100])


if __name__ == "__main__":
    main()
