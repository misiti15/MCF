Educational only — not financial advice

# SPREAD-FLOOR 12-17: check (d), a 3-session out-of-sample look, and a skeptic pass (research only; nothing changed)

## In plain English
1. Every stock has a small gap between the price buyers pay and the price sellers get. That gap is the **spread**. We pay it on every trade.
2. When a trade's safety exit (its stop) sits only a few spreads away, the spread eats a large part of what the trade can win or lose.
3. The idea is to **skip trades whose stop is closer than 6 spreads (F6) or 8 spreads (F8)**. That would skip about 1 trade in 8 (F6) or 1 in 4 (F8).
4. Over 13 live sessions (Nov 30 – Dec 16, testing accounts, Graveyard left out), the trades F6 would have skipped lost **−92R** and the ones F8 would have skipped lost **−160R**. Skipping them would have helped, and it beat random skipping every time.
5. The newest 3 sessions (Dec 14–16) pointed the same way overall (about −25R for each floor). But one of those three days went the other way: the skip would have cost 18–26R that day. Three days is far too few to trust.
6. The catch: the effect is weaker than the first headline numbers. Those included Graveyard trades. It also skips winners in some of our better setups: on our top-30 list it would have cost **−29R** (F8), most of it from one setup. And it tightens a rule on the protected list, so it needs more proof and your OK.
7. **Recommendation: log-only for now.** Keep recording it with no trading change. Re-score it once on the planned 20-session date (about Dec 28). If it holds up there, try F8 in two testing accounts first.

## Recommendation: LOG-ONLY (no-go for a live change today)
- Keep the shadow logger on, as it already is. Nothing changes in config.
- Score the lineage's own pre-registration (research/spreadfloor_1127/PREREG.md, bars 1–5) **once, at 20 logged sessions**. That is about session 2026-12-28. Use non-Graveyard lots only.
- If it passes **and** the owner approves the protected-list change, here is the field test:
  - **Rule text:** "Skip a new entry when the decision-time quoted spread is more than 1/8 of the stop distance (stop < 8 spreads): `live.max_spread_risk_frac: 0.125`."
  - **Where:** Gen and Testing B (explore1) only. They showed the largest and most consistent skip gains, and they are not Testing H.
  - **Control:** the other accounts keep 0.25 and keep logging would-skips, so the result reads as a paired comparison.
  - **Timing:** outside market hours, with a ledger entry carrying `protected_ids: ["PROT-01"]`.
- **Why not go now:**
  - (d) is mixed: it passes on 2 of 3 readings.
  - The quoted t-stats included Graveyard. Without Graveyard they are lower.
  - Only 3 out-of-sample sessions exist, and 1 of them was a loss day.
  - The protected-list evidence gate (PROT-01) is not met.
  - The top-30 setups are net worse off (rule 26: gates on proven setups are ask-first).

## Check (d), as pre-registered
The plan (research/forward/paired_card/PLAN.md) says: "the effect within 2 SE of the bench estimate (SPREADFLOOR: spreadfloor_1127)".
- spreadfloor_1127 built the logger. The bench estimate itself is the live leg of research/stopfloor_1127 (live.json skip.L-k6 / L-k8):
  - Engine: Live.
  - Accounts: non-Graveyard.
  - Window: 31 sessions, 10-14..11-25.
  - R basis: decision-basis gross minus realized cost.
- The plan does not name a scale. All three readings are shown, each with the forward SE.
- Forward data:
  - Engine: Live (paper journals).
  - Accounts: Testing A–H + Gen, Graveyard out.
  - Window: 11-30..12-11, 10 sessions.
  - R basis: pnl_adj / $ risk, which is the LR8 basis.
  - SE: day-clustered. Per-lot SE is a bootstrap over sessions (4,000 draws).

| Reading | F6 bench | F6 forward ± SE | z | within 2 SE? | F8 bench | F8 forward ± SE | z | within 2 SE? |
|---|---|---|---|---|---|---|---|---|
| Per lot: skipped minus kept avg R | −0.130 | −0.074 ± 0.056 | +0.99 | **yes** | −0.119 | −0.085 ± 0.043 | +0.79 | **yes** |
| R saved per session | +24.2 | +6.6 ± 2.8 | −6.3 | **no** | +42.9 | +13.4 ± 4.4 | −6.7 | **no** |
| Excess over a same-day random skip, per session | +8.0 | +4.4 ± 2.8 | −1.3 | **yes** | +12.6 | +7.9 ± 4.4 | −1.1 | **yes** |

- **Verdict on (d): pass on the two volume-free readings, fail on raw R per session.**
- The raw-R reading is not like for like, for two reasons:
  - The bench window traded 677 lots per session. The forward window traded 421.
  - Every bench bin lost money, so in the bench any skip "saved" R: the random mean was +503R / +941R.
- Still, the honest reading is that the forward effect is **smaller than the bench**. Per lot it is about 57% (F6) and 71% (F8) of the bench size. This is the usual shrink from discovery to forward.

## Scorecard (Live, non-Graveyard, R after costs on the LR8 basis)
| | F6 W1 card 11-30..12-11 | F6 W2 OOS 12-14..12-16 | F6 all 13 | F8 W1 | F8 W2 OOS | F8 all 13 |
|---|---|---|---|---|---|---|
| Lots / skipped (share) | 4,208 / 515 (12.2%) | 1,403 / 194 (13.8%) | 5,611 / 709 (12.6%) | 4,208 / 1,054 (25.0%) | 1,403 / 375 (26.7%) | 5,611 / 1,429 (25.5%) |
| R of skipped lots | −66.4 | −25.3 | −91.7 | −134.1 | −25.4 | −159.5 |
| Avg R skipped / kept | −0.129 / −0.055 | −0.130 / +0.090 | −0.129 / −0.019 | −0.127 / −0.042 | −0.068 / +0.107 | −0.112 / −0.006 |
| Day t of R saved | 2.38 | 0.64 | 2.11 | 3.03 | 0.50 | 2.57 |
| Per-lot gap, bootstrap t | 1.34 | 1.69 | 1.89 | 1.97 | 2.37 | 2.59 |
| Best-day share / total w/o best day | 36% / +42.4 | 94% / +1.4 | 26% / +67.6 | 33% / +89.7 | 104% / −1.0 | 28% / +115.1 |
| vs 2,000 same-day same-side random skips | 99.3 pct | 100 | 100 | 100 | 99.7 | 100 |
| Setups better / worse (R) | 71 (+153.2) / 40 (−86.8) | 41 / 23 | 85 (+188.8) / 41 (−97.1) | 88 (+270.9) / 52 (−136.8) | 56 / 35 | 104 (+340.2) / 53 (−180.7) |
| Top-30 (arena_priority) better / worse, net | 12 / 12, −23.4 | 11 / 6, +2.6 | 14 / 11, −20.8 | 17 / 13, −33.3 | 11 / 9, +4.7 | 17 / 13, −28.6 |
| Testing H: skipped lots, R saved | 47, −1.1 | 12, +4.1 | 59, +3.0 | 102, +4.2 | 24, +7.5 | 126, +11.6 |

- Per session, F6 over all 13: +12.9, −0.7, +1.9, −3.4, +3.3, +0.3, +13.8, +13.4, +0.9, +24.1 | **OOS** +23.8, **−17.8**, +19.2.
- Per session, F8: +19.5, +14.5, +8.6, −0.3, +8.1, +1.4, +23.6, +17.0, −2.7, +44.5 | **OOS** +26.4, **−25.6**, +24.6.
- **The card's own numbers included Graveyard lots.** Its base included them by design. Those are the numbers the owner was shown:
  - t: 3.49 / 3.10
  - best day: 29% / 35%
  - setups improving: 64% / 62%
  - n: 826 / 1,607
- This script reproduces them exactly (results.json `allGY.W1_card`).
- Without Graveyard, W1 reads as follows. Bars (a)–(c) still pass, with a smaller margin:
  - t: 2.38 / 3.03
  - best day: 36% / 33%
  - setups improving: 64% / 63%
- **The out-of-sample look (12-14..12-16) was scored once here.** The direction is the same and the per-lot gap is larger. But it is 3 sessions, one of them was a loss day for the skip, and the best-day share is about 100%. **It counts as no evidence either way.**
- **Configs:** 0 new. F6 and F8 belong to the spreadfloor_1127 lineage (+2 already counted there).

## Skeptic pass: trying to break it
1. **Look-ahead in the spread quote? None found.**
   - The tag is written from the same bid/ask that the entry gate (`_realism`) fetched before the order was sent. That quote is the decision-time snapshot.
   - All 8,845 tagged lots match the gate quote to the cent (results.json `timing_audit`). No lot lacks a tag.
   - The stop distance uses the signal reference price. That is known at decision time and is the same input the gate uses.
   - A live rule would see exactly this number, so the forward read is what live would have done.
   - Residual: a single snapshot is noisy. Spreads flicker, so a lot near the line can fall either side. That noise is the same live and in this read.
2. **Double counting with the cost model? Mostly no.**
   - R is paper-fill P/L minus LR8 add-ons (entry 1 bp, stop min $0.02/share, market-exit min, fees).
   - On all 13 sessions, non-Graveyard, F8:

     | | Skipped lots | Kept lots |
     |---|---|---|
     | Paper-fill R (before add-ons) | −0.069 | +0.024 |
     | LR8 add-ons | 0.043 | 0.030 |

   - So about 88% of the gap is in the actual paper fills, where the spread crossing already sits. About 12% comes from the modelled add-ons.
   - The filter is not just "trades the model charges heavily". The arena's 0.15R cost filter (`max_stop_cost_r`, in every account since 12-02) does not catch them either.
   - What the filter really selects is **wide-spread names**: median spread 17 bp vs 8 bp kept, with the same median stop in cents ($1.15 vs $1.10).
   - Real-money fills on wide-spread names are usually worse than paper, so this probably understates the effect rather than overstates it.
3. **Per-setup harm (remedies rule).** Over all 13 sessions:

   | Floor | Setups better | R gained | Setups worse | R lost | Share improving |
   |---|---|---|---|---|---|
   | F6 | 85 | +188.8 | 41 | −97.1 | 67% |
   | F8 | 104 | +340.2 | 53 | −180.7 | 66% |

   - It is broad, not targeted: one setup in three is made worse.
   - Largest losers:
     - GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short (top-30 #3): −18.7 / −40.1
     - GEN-261125-05-RSI2ge100…: −11.9 / −18.5
     - GEN-261205-04-VolRatioge0p98…: −18.3 (F8)
     - NS4-pm-vwap-reclaim-oversold-short(-FD): −7.4 / −7.9
   - **Top-30 setups are net worse:** −20.8 (F6) and −28.6 (F8). Most of that is GEN-261020-10. Without it the top-30 net is about −2 / +11.5.
   - A floor that takes R from a top-3 setup is exactly what the "gates on proven setups" guardrail is for.
4. **Testing H (was Primary)** gains a little:

   | Window | F6: lots, R | F8: lots, R |
   |---|---|---|
   | 13 sessions | 59, +3.0 | 126, +11.6 |
   | W1 | 47, −1.1 | 102, +4.2 |
   | OOS | 12, +4.1 | 24, +7.5 |

   - This is small and noisy. It is below the PROT-01 guard, which needs 20 Testing-H sessions.
5. **Rule 26 / protected list.**
   - F6 and F8 are exactly a tightening of `live.max_spread_risk_frac`:
     - The gate skips when spread / stop > 0.25, which is the same as stop < 4 spreads.
     - F6 = 0.167. F8 = 0.125.
   - That key is **PROT-01 (strong)**. Its change guard reads: "blocked-signal replay over >= 20 Primary sessions, spread in, at or above the taken average without the best day, with most setups improving. Tightening it goes to the backlog."
   - So any live change needs:
     - that evidence, which is not met (13 sessions);
     - owner approval;
     - a ledger entry with `protected_ids`.
   - It is a global execution filter, not a per-setup one, so STOP2 ("live per-setup filters from short samples") does not apply. Rule 26's "gates on proven setups" does apply through the top-30 harm above, so it is ask-first.
6. **Other holes.**
   - Book effects are not modelled. A skipped lot frees a slot and, through the twin block, possibly a symbol for another setup. Slots (400) rarely bind, so this is likely small.
   - Graveyard lots were in the card's base. They are excluded from every owner-facing number here.
   - Playing time: F8 skips 25% of lots, and up to most of a wide-spread setup's lots. That works against the playing-time rule. F6 halves that cost.

## Rule / config changes inside the window (research/ledger.jsonl)
- 11-30: AV50 / ETF-STOP50 (Testing H NM-ETF burst lots; the tag keeps the journal stop); Friday review 11-27 moves.
- 12-02: ARENA-U2 rulebook in every non-Graveyard account (1R = 0.125%, −2R closed per-setup stop, −20R halt, **cost filter 0.15R**). Also SHOCK-V, ARENA-MAP (26 setups moved), TOP30 priority, Primary → Testing H, and board shadows (journal only).
- The card's base removes lots a −2R closed latch would have skipped on 11-30 / 12-01, so those sessions read like the later ones.
- No ledger entries after 12-02 on this branch through 12-16.

## Files
- `sf1217.py`: the analysis. It reads copies of the 10 journals through 12-16. It uses card.py's latch mask and fwdlib helpers, never the locked block.
- `results.json`: every number above (`nonGY` / `allGY` × W1_card / W2_oos / W12_all × F6 / F8, `check_d`, `timing_audit`, `bins_nonGY_W12`).
- `lots.csv.gz`: the per-lot table.
- `chart.py` and `skipped_R_by_window.png`: R of the skipped trades by window, F6 vs F8, non-Graveyard.
- Stop-width bins, all 13 sessions, non-Graveyard (avg R | paper-fill R | LR8 add-on):

  | Stop width | n | Avg R | Paper-fill R | LR8 add-on |
  |---|---|---|---|---|
  | 4–6 spreads | 709 | −0.129 | −0.085 | 0.045 |
  | 6–8 | 720 | −0.094 | −0.053 | 0.041 |
  | 8–12 | 968 | −0.050 | −0.013 | 0.037 |
  | 12–20 | 1,076 | −0.042 | −0.011 | 0.032 |
  | 20+ | 2,137 | +0.033 | +0.059 | 0.026 |

Educational only — not financial advice
