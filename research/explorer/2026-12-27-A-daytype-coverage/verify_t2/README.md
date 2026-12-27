Educational only — not financial advice

# Check of T2 (one 5-session stretch). Live (paper) trade counts, 57 sessions 10-06..12-24

**The result holds. B2 is missed: 128 of 194 setups (66.0%) against a bar of 10%.** My own code, written from PREREG and AMENDMENTS before opening the track's files,
gives the same stretch share, positive-R share and traded days for all 194 setups (differences are rounding only).

## Corrections (small, none changes the bar)
- **"Too few trading days, not a special stretch" tells half of it.** Few days alone explain 64 of the 128 (equal trades on the same days). The other 64 need the uneven, big days too.
  Say both. "Not a special stretch" should read "no sign that busy days bunch together more than chance".
- **"November 66% vs 55%" is really the four weeks starting 11-02 to 11-23.** By calendar month it is 86 of 128 (67%) against 110 of 194 (57%). Same message.
- **5 above their own 95th percentile is 5 or 6**, depending on the random draws (I get 6 = 3.1%, luck 3.3%). Still far under the 10% needed for the "one market stretch" wording.

## Attempts to break it (all [added], none lifts the bar)
| Attempt | setups at >= 50% |
|---|---|
| Doubles across accounts removed (55 trades) | 125/194 (64.4%) |
| One vote per family (46 families) | 56.1% |
| One vote per base name (copies merged, rough name rule, 158) | 68.5% |
| One vote per distinct set of traded dates (164) | 68.9% |
| Any one date's trades removed | 63.9% to 68.6% |
| Any one calendar week removed | 66.5% to 80.9% |
| Only setups with 15+ traded days | 10/36 (27.8%), luck gives 6.8, p 0.07 to 0.10 |

- GEN setups are worse (67 of 84) than the rest (61 of 110). Copies and shared dates mean 194 is not 194 separate facts, but no grouping gets near 10%.
- Shuffle, one session order for all: 121.7 expected (111-131), p 0.13. Each setup shuffled separately: 121.8 (113-131), p 0.11. Average share 59.2% against 58.4%, p 0.18 and 0.11.
- Equal trades on shuffled days would give 64 setups; on the real days 68. So the dates themselves are hardly closer together than chance.
- Can the shuffle test see bunching at all? If each setup's biggest days are put side by side, 183 of 194 are flagged (23 of the 34 with 5 or fewer days; READY 61 of 68).
  So extreme bunching would show. Mild bunching could still be missed.
- No look-ahead: records stop on the clock day. Clock counts reproduce (194; 43 on 10-30; READY 68).

## Reading limits
- 19 setups had to be over 50% by their short span, and the bar allows 19, so the miss was nearly certain beforehand. The size of the miss is still informative.
- 50% is a low hurdle for sparse setups. The result says evidence is lumpy; it does not say any setup is good or bad. No setup result is cited. No rule, filter, cap or size is proposed.
- Rule changes in the window: lineups 11-16 and 11-20; ARENA 12-02 (0.125% size, -2R per-setup stop, which can cut busy days); later halt-scaling and lineup changes.

Configurations: the track's 5 (2 planned, 3 added) are right. My checks add 9: doubles, family, base name, date set, one date out, one week out, separate shuffles, equal trades on shuffled days, planted bunching.
Run: `python verify.py`, `python extra.py` (extra.py was written after opening the track's code). Outputs: `verify.out`, `extra.out`, `own_stretch.csv`.
