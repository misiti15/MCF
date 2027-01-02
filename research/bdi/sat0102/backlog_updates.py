"""BDI sat 0102: backlog bookkeeping for the rework round and the light scan (research/backlog.jsonl; no status is
promoted, nothing is seated). Run once from the worktree root. Educational only - not financial advice."""
import json
from pathlib import Path
P = Path(__file__).resolve().parents[3] / "research" / "backlog.jsonl"
lines = [l for l in P.read_text().splitlines() if l.strip()]   # untouched lines are written back byte-identical
ids = {json.loads(l)["id"] for l in lines}
UPD = {
    "bdi-1230-qlag-quiet-name-downtape-short": (3, " | 2027-01-02 BD&I Saturday rule-18 rework QLAG2 (research/bdi/sat0102/rework, pre-registered 927d8f244; "
        "2-year screen, same engine / universe / costs; ONE change = lag condition, name fromOpen >= 0 at the decision bar; 3 configs, lineage 3,011, BAR90 3.60): "
        "QLAG2-S n 4,969 / 105 sessions avg +0.013, day t +0.26, w/o best day -0.010 (best-day share 176%), w/o top 2 -0.030, excess vs the same-minute random short "
        "+0.026 (t 1.24), P1 +0.012 / P2 -0.049 / P3 +0.079. Mirrors: F already-fell quiet names -0.003 (S - F +0.016); L lag without quiet n 26,825 avg -0.086, day t -2.19. "
        "FAIL; 'debatable' only on the letter of the pre-registered wording (avg > 0, 2 of 3 periods, excess t >= 1) - not recommended for a seat: the lag adds +0.016R, "
        "'quiet' is the selection that matters (+0.099 vs lag-only), the live parent GEN-261205-04 already trades it, and the result is still SPY's direction after the gate "
        "(down +0.263 / up -0.361). 2-year frames spent for this lineage (7 configs); forward tally swing1230-L25 stays the test. Educational only - not financial advice."),
    "mh-1209-earn-s4": (3, " | 2027-01-02 BD&I Saturday rule-18 rework PEAD-D2S (research/bdi/sat0102/rework, pre-registered 927d8f244; 2-year screen; ONE change = positive EPS "
        "surprise on the reaction-day report; 3 configs, lineage 17, bar 2.142; random baseline FIXED = a random 12:00-13:25 bar on every flagged symbol-day): "
        "X8 beat n 303 / 139 sessions avg +0.095, day t +1.37, w/o best day +0.082, w/o top 2 +0.069, best-day share 16%, TRAIN +0.166 / VALID +0.005, random mean +0.046 "
        "(pct 100%), up days +0.284 / flat +0.017 / down -0.006. X4 beat n 625 avg -0.008 (VALID -0.113). Mirror X8 miss n 33 avg +0.064 (too thin to separate). "
        "0 pass; X8 beat is a better NEAR-MISS than 12-26 (+0.061 -> +0.095, t 0.76 -> 1.37) but VALID is flat and it is long beta; about half the result is the day set "
        "(random bar +0.046). Not admissible (parent not live / not top-10). Next ingredient, if any: guidance / revenue surprise or analyst revisions (UPG1 data), not timing. "
        "Educational only - not financial advice."),
}
for i, l in enumerate(lines):
    r = json.loads(l)
    if r["id"] in UPD and "sat0102/rework" not in str(r.get("notes")):
        k, note = UPD[r["id"]]
        r["configs_tried"] = int(r.get("configs_tried") or 0) + k; r["notes"] = str(r.get("notes") or "") + note
        lines[i] = json.dumps(r, ensure_ascii=False)
NEW = [
    {"id": "scout-0102-bbwin1-buyback-window-dip-long", "title": "BBWIN1: open-buyback-window dip long - a large cap with an active repurchase programme that is down >= 1 ATR from its open "
     "after 10:30 and reclaims VWAP, only while the company's trading window is OPEN (from 2 sessions after its earnings report to ~2 weeks before quarter end); t1s1 long, flat 15:55",
     "added": "2027-01-02", "source": "BD&I Saturday scan 2027-01-02 (WebSearch: daily open-market repurchase triggers, Monash; corporate calendar / blackout timing, Tinbergen 21-101)",
     "category": "setup", "status": "idea", "configs_tried": 0, "module": None, "parent": None, "variant": None,
     "tags": ["scout", "websearch", "long", "coverage", "quiet-day", "buyback", "mechanism:corporate-bid"],
     "mechanism": "Companies executing open-market buybacks buy after price drops and below the day's VWAP (price support), and stop in the blackout before earnings; "
                  "so an intraday dip in a buyback name has a patient natural buyer in the open window that is absent in the blackout window.",
     "hypothesis": "The same dip-reclaim long earns more in the open window than in the blackout window of the same names (mirror), and more than in non-buyback large caps.",
     "rule_spec": "Universe adv20 rank <= 300, price >= $10; buyback flag = point-in-time repurchase activity (10-Q / 10-K repurchase table, EDGAR) or, as a first proxy, "
                  "window only (earnings dates from research/bdi/earnings/data/earnings_yf.parquet); entry first 10:30-14:00 bar with fromOpen <= -1 ATR-equivalent and close back above VWAP.",
     "test_needed": "Step 1 (no new data): open-window vs blackout-window mirror on the 2-year screen, 2 configs, same-minute random long as the baseline. Step 2 only if step 1 "
                    "separates: EDGAR repurchase flag (see sw-w5-factor-macro-edgar). Costs in, locked block not read.",
     "notes": "Status idea (0 configs). Long side, not tape-gated: aimed at the quiet-day gap named in greenweek GW16. Educational only - not financial advice."},
    {"id": "scout-0102-gammaeod1-stock-gamma-last-half-hour", "title": "GAMMAEOD1: single-stock last-half-hour continuation / reversal by option positioning - in names with heavy "
     "short-dated option activity, trade the last 30 minutes in the direction of the day's move when hedgers are likely short gamma, and fade it when long gamma (pinning near a big strike on expiry Fridays)",
     "added": "2027-01-02", "source": "BD&I Saturday scan 2027-01-02 (WebSearch: Barbon-Beckmeyer-Buraschi-Moerke stock-level gamma and end-of-day predictability; Ni-Pearson-Poteshman pinning; "
     "single-stock market-maker hedging pressure, AEA 2025)", "category": "setup", "status": "idea", "configs_tried": 0, "module": None, "parent": None, "variant": None,
     "tags": ["scout", "websearch", "both-sides", "close", "options", "mechanism:dealer-hedging"],
     "mechanism": "Option market makers hedge in the underlying into the close: short gamma means they buy strength / sell weakness (end-of-day momentum), long gamma the reverse "
                  "(reversal, pinning to the strike). Stock-level version of the index effect already in the backlog (ix-oe, EODREV1).",
     "hypothesis": "The sign of the 15:30-15:55 return in a stock follows its 09:50-15:30 return on short-gamma days and opposes it on long-gamma days, beyond what SPY's own late move explains.",
     "rule_spec": "Needs a point-in-time gamma proxy per name: option volume / open interest by strike (mcf-data-options-watch has a live feed only; no 2-year history). "
                  "Proxy-only first pass: expiry Fridays, price within 0.5% of a round strike at 15:00 -> fade moves away from the strike.",
     "test_needed": "Data check first (is there any historical chain / OI source within the allowed hosts?). Without it only the expiry-Friday strike-pin proxy is testable: 2 configs, "
                    "2-year screen, costs in. Read-out link: the 12-30 / 12-31 give-back came in the last 45 minutes on a 91-100% short book (research/bdi/sat0102/NOTES.md section 3).",
     "notes": "Status idea (0 configs). Proposal only; not a rule-26 item (a new setup idea, not a late-exit rule on live setups). Educational only - not financial advice."},
]
lines += [json.dumps(n, ensure_ascii=False) for n in NEW if n["id"] not in ids]
P.write_text("\n".join(lines) + "\n")
print(len(lines), "rows")
