Educational only — not financial advice.

# GW7 EARN-GO-2 — proposals (research only; nothing applied)

1. **EARN-ODD close-out (report only).** The owner's 12-11 "retest" is done: 1-minute, Rule-201-aware, structural
   stop, rest of day -> A-short -0.007R (557 trades, day t -1.25, CHECK -0.036). Its gain is only in names already
   down >= 10% (SSR), not in the ORB. Suggest the MCF Board card EARN-ODD is answered "retested: no edge as a rule;
   lead moved to EG-BIGDN". No owner decision needed beyond acknowledging.

2. **EG-BIGDN forward shadow (OWNER MUST ASK — conflicts with EARN-CLOSE, owner 2026-11-19, and the 4-day earnings
   blackout, owner 2026-10-07).** Pre-register the exact rule in NOTES.md ("Post-hoc lead") now and log it
   SHADOW-ONLY (no orders, no slots; journal run kind "shadow") through the Jan-Feb 2027 and Apr-May 2027 seasons
   (~16 trades per season in the 2026 analog). Bar before any testing-arena admission: >= 30 shadow trades and
   >= 15 active days, avg R after costs > 0 and > 0 w/o best day, best-day share < 50%, day t >= 1.5. Shadow weight
   stays 0 toward On Deck / path-to-live (SRCV1). Could ship after hours only with the owner's yes; not a Primary /
   Testing H change. Backlog-ready entry (for the coordinator to add to research/backlog.jsonl):
   `{"id": "gw7-eg-bigdn-short", "status": "idea", "side": "short", "mechanism": "large negative earnings surprise
   -> institutional de-risking continues through the reaction day; a gap <= -10% held below the OR midpoint at 09:51",
   "evidence": "research/bdi/greenweek_0102/earngo/NOTES.md (post-hoc, 2-year backtest n 125, +0.536R, w/o best
   +0.460, day t 2.99, FIT +0.92 / CHECK +0.36; Jan-Feb-26 -0.18)", "needs": "owner blackout exception; shadow first"}`

3. **Data (INFRA, no owner decision):** refresh the earnings calendar before ~2027-01-12; the 12-04 snapshot holds
   only 10 rows for Jan 8 - Feb 26 2027. Optionally fetch Dec 2026 1-minute bars (Alpaca GET) to add the Dec
   reaction days as a small untouched check of EG-BIGDN (expect < 5 events).

Not proposed: any of the 6 pre-registered configs (0 pass EDGE; A-long / A-short only meet the negative-median
top-10 standard); no day caps, day-type switches or sizing changes.
