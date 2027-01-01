Educational only — not financial advice

# A22 cost refresh — proposals (for the coordinating session; nothing here is applied)

No owner decision is needed. Nothing is urgent.

1. **Keep the frozen LIVE-L cells** (`research/primshorts_1126/cells_live.json`) as the backtest cost model. Do not
   adopt the December refit. Evidence: pooled gap -0.014R per trade (Live, 12-02..12-31), inside the 0.03R band and inside
   ordinary month-to-month drift (-0.003R to +0.018R in placebo windows).
2. **Reading rule for research (convention, not a config change):** until the January score is in, treat a 2-year
   backtest avg R after LIVE-L within 0.015R of zero (0.03R for a setup that stops out on more than half its trades) as
   zero. No published result changes: the 4 figures inside that band were already written off.
3. **Backlog line (research tooling):** "Score the frozen LIVE-L cells and `cells_candidate_UNVALIDATED.json` once on
   January Live trades (pre-registered, >= 15 sessions). Decides whether the stop gap (-0.046R per stop in December)
   is lasting." Topic A79.
4. **Backlog line (research tooling):** "Check that the backtest engines round stop prices the way live has since
   11-20 (about half a cent per stop, about 0.01R per stop exit). If they do not, charge it where it happens." Topic A80.
5. **Housekeeping, low priority:** `mcf/report/missed_whatif.py` labels its costs "LIVE-L" but uses the hard-coded,
   more lenient research costs and never reads the cells. Rename the label or read the cells (dashboard wording only).
6. **For any future cost fit:** pin the exit bars (or use unadjusted prices) so the fit can be rebuilt after splits; fit
   at least two months after 11-20; add one term a backtest knows (holding time or quick stop-out) so entry timing stops
   leaking into the stop cells.
