Educational only — not financial advice

# GW4 amendments (before any per-setup number was computed)

A1 (parity). "A–H" in the week review = the 8 lettered accounts (Testing A–H: testing2, explore1, livelab, testingd,
testinge, testingf, testing, primary) — NOT the Setup Generator account. With gen excluded the loader reproduces the
review exactly: 6,670 lots, gross −55.2R, net −266.1R, cost 210.9R (0.0316R/lot). The PREREG line "every account except
the Graveyard" is narrowed to A–H for every scored number. The gen account (1,370 lots, gross −69.5R, net −125.7R) is
reported once as a separate context row only; its lots are not in any class, bucket or green-day number.

A2 (POST HOC, written after the pre-registered scoring, labelled as such everywhere). Two findings appeared in scoring:
(a) the journal's "gross" (raw paper broker R) already pays the quoted spread, because paper fills copy the quote; the
LR8 "cost" is only the add-on. (b) lots with decision spread >= 10 bps were 0.105R/lot worse gross (day t −3.36).
Added, each counted as 1 extra configuration (total 27 + 3 = 30):
  P1 estimated spread crossing per lot = half the decision spread at entry + half at exit for non-target exits, over
     risk per share ("mid gross" = gross + P1). ESTIMATE: exit-time spread is not logged.
  P2 per-setup class on mid gross: MIDGROSS-FLIPPED = mid-gross avg > 0 AND mid-gross w/o best day > 0 AND net <= 0.
  P3 out-of-sample replication of the >= 10 bps gap on the same 8 accounts, Live run 1, 2026-11-12..2026-12-01 (LR8 era,
     pre-ARENA, different 1R; read once). Pass for the lead: same sign with day t <= −2.0 on gross.
