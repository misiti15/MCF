Educational only — not financial advice

# B22 proposals (nothing here changes a setup, filter, exit or seat)

Source of every number: 10-year bars event study (not Live). Full detail: `NOTES.md`.

- **Owner decisions:** none.
- **Testing-admission candidates:** **No admission candidate.** No cell meets the top-10 standard, and the closest one (C29, fade on expiry days without a hedge: 74 trades / 45 days, +15.0 bp and +0.130R after costs, Day t +1.15, w/o best day +0.076, w/o top 2 days +0.046, best-day share 45%, shrunk estimate −0.024R) has no promising parent and no mechanism left: the same rule on stocks without weekday expiries made −0.012R in the same months. It is not "debatable / derived from" anything.
- **Method note 1, leave a gap:** when a study relates one time window to the next, the two should not share a price. Here the shared 13:00 print added about 2 bp of false reversal to a 15 bp fade. Suggest a one-bar gap as the default in reversal studies (topic B80).
- **Method note 2, a common shift hides in a difference test:** a treated-minus-control design reads zero when both groups move. Print the plain before / after change of each group next to every such test, with dates.
- **Backlog lines, record only (the integrator did not edit the backlog):**
  `{"id": "b22-expiry-day-afternoon-fade", "title": "Fade the 09:50-13:00 move at 13:05 in stocks and index ETFs on days their options expire", "category": "setup", "status": "failed", "mechanism": "dealers who bought short-dated options from customers sell rallies and buy dips, pulling the morning move back", "evidence": "research/explorer/2026-12-31-B-sameday-options/NOTES.md: 0 of 18 cells pass after LR8 costs; best usable cell +0.130R, Day t +1.15 (bar 2.40), 74 trades / 45 days; extra pull-back where expiries were added -0.003 (SE 0.030); 113 configurations"}`
  `{"id": "b22-new-listing-first-weeks", "title": "Extra afternoon pull-back in the first weeks after a name gets weekday option expiries", "category": "research", "status": "parked", "mechanism": "new short-dated options draw heavy selling by customers at first, so dealer hedging is strongest right after listing and fades as others adapt", "evidence": "same file: -0.087 in the first two months (random-label p 0.039 alone, 0.163 after the four windows searched); a hint only; to be frozen and scored once on XLF / XLE and the 3 later stocks (topic B77)"}`
- **For the B4 follow-up:** the "why" of the sector-gap sign change is still open. The drift in sector ETFs is about 0.03 of the morning move, fits best from 2021 (a searched year) and is not shown without 2026 (t −1.75). Treat it as weak until it repeats.
