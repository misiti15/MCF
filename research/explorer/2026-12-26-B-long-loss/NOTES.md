Educational only — not financial advice

# B15 — why have Live longs lost since ARENA? (Explorer-B, 2026-12-26) — verdict: **PASS by the letter, but no new or long-only cause found**

**Short answer: we found no ARENA-specific reason. Longs were losing before 12-02 too. What we can name is a steady trading cost of about 0.10 to 0.13R per trade. Shorts pay it as well, and it was just as large before.**

- **Longs averaged −0.169R before ARENA and −0.076R since.** The second figure is too noisy to call a proven loss (p 0.30), and so is the change (p 0.28).
- **Stock choice was not shown to hurt.** ARENA longs did a little better than similar stocks, about +0.04 to +0.07R, but no better than the market.
- **Before trading costs the longs show no proven gain or loss.** They have no proven edge big enough to pay the cost.

![split](charts/long_split.png)

## 1. The registered tests (Live, ARENA longs, 3,530 trades, 17 days, Holm over 8)
| Test | Avg R | w/o best day | Best-day share | Day t | p | Holm p |
|---|---|---|---|---|---|---|
| P1 net | −0.076 | −0.108 | n/a | −1.8 | 0.30 | 0.83 |
| P2 market direction | +0.036 | +0.006 | 86% | 0.05 | 0.53 | 0.83 |
| P3 similar stocks against the market | −0.047 | −0.061 | n/a | −2.4 | 0.05 | 0.29 |
| P4 picking the stock | +0.067 | +0.056 | 23% | 3.7 | 0.0004 | 0.003 |
| **P5 trading cost** | **−0.132** | −0.134 | n/a | −7.4 | 0.0001 | **0.001** |
| P6 net, ARENA minus before | +0.093 | | | | 0.28 | 0.83 |
| P7 picking, longs minus shorts | +0.029 | | | | 0.20 | 0.81 |
| P8 net, same 35 setups, ARENA minus before | −0.139 | | | | 0.14 | 0.69 |

Best-day share does not exist where the total is negative. Day t gives each day equal weight, p counts each trade.

**Why "PASS by the letter".** P5 met every check we wrote down: negative on 17 of 17 days, and larger than the whole net loss. But our rule was too easy for this part, because a trading cost is always negative. The skeptics **refuted** the reading that it explains why longs in particular lost.

## 2. The cost is steady
| Trading cost, avg R | Before ARENA | ARENA, 15 days with full bars |
|---|---|---|
| Longs | −0.118 (12,170 trades, day t −18.9) | −0.126 (3,329 trades, day t −10.1) |
| Shorts | −0.128 (12,600 trades, day t −15.7) | −0.122 (2,723 trades, day t −12.8) |

- **About −0.112R of the ARENA long figure is direct friction:** entry spread 0.040, exit slip and spread 0.039 (partly assumed), and 0.033 from the LR8 cost model, which never left the paper account. The rest is timing noise.
- **Winning setups pay it too** (−0.109R against −0.113R for losing ones), so it does not tell good setups from bad.
- **Before that friction** all longs averaged −0.036R (15,497 trades, 55 days, w/o best day −0.049, day t −0.9).
- **Tight stops make it 2 to 4 times larger in R.** Yet in every stop-size group, longs before ARENA lost before costs as well.
- **This does not contradict cost audit A5.** A5 checked costs beyond the paper fill and found LR8 slightly strict. B15 also counts the spread already inside the fill. Neither says the cost model is wrong.

## 3. What did not explain the loss
- **Market direction: not shown, not ruled out.** Market plus similar stocks came to −0.011R (p 0.86). It decides which days are good or bad, but not the average. We could only have seen an effect of about 0.14R or more.
- **Similar stocks lagging:** half of it is one day (12-11), and it had the opposite sign before ARENA.
- **Stock choice:** +0.067R falls to +0.042R (Holm p 0.18) when the exit price is read just after the fill. Against the market instead of similar stocks it is +0.020R (p 0.55). Do not read it as skill.
- **Longs against shorts:** no long-only fault shown. A real gap of 0.1R could hide in this noise.

## 4. Did ARENA change anything? We cannot tell
- With 17 days only a change of about 0.23R would show. The +0.093R is only +0.032R if each day counts once.
- **The setup list changed a lot:** 62 long setups left (−0.223R before they went), 38 joined (−0.040R), 62 stayed (−0.025R before, −0.098R since).
- **This is no proof that pruning worked.** Setups were removed because they had lost, and kept because they had looked good, so some fading is expected. The same-setup drop swings from −0.139R to −0.012R with the weighting.
- Only 2 of the 100 ARENA long setups have enough days and trades to be judged. The setup tables in results/ are not a cut list.

## 5. What to take from this
1. **Drop "longs broke at ARENA" as a working idea.** Nothing here shows it.
2. **A new long idea needs about 0.11R before costs just to break even.** Show the move before costs first; this agrees with B8 and B14.
3. No filter, day switch, exit or seat change follows from this study (rule 26).

## Counting, checks and limits
- **Configs:** 8 registered tests, about 7,900 further described cells by nine agents (many repeat the same cell). None of those may be used as a finding.
- **Independent rebuild:** 31,764 of 31,764 trades and all 31,696 splits match, 20 of 20 checked by hand.
- **Cut-short bars, found after registration:** the 1-minute files stop at 12:03 on 12-02 and 10:44 on 12-15, so 808 trades (191 long) have later moves booked under trading cost. Net R is not affected. Long results hold without them. ARENA short cost as registered (−0.091R) is wrong; use −0.122R.
- **Exit minute:** prices are read at the last full minute, so the last move into a stop or target counts as trading cost. Read just after the fill, P5 is −0.107R and still passes. Do not quote cost by exit type from the registered version.
- **Noise:** day totals of net R are related from one day to the next, so real uncertainty is a little larger than shown. Short figures leave out borrow fees.
- **Rule changes in the window:** LR8 11-12 (applied to all trades), burst brake 11-23, ARENA rulebook 12-02 (size, −2R stop everywhere, 0.15R cost filter), HALT-SCALE 12-03, Friday lineup changes.
- **Leaving out fault days and half days:** ARENA longs −0.124R (2,466 trades, 12 days, p 0.20), trading cost −0.130R. Same reading.

Files: PREREG.md, PROPOSALS.md, code/ (build, lib15; a0 = plan check, a1–a5 = analysts, sk1–sk3 = skeptics, chart), results/. Bars and journals were scratch and are deleted; build.py rebuilds the trades from the release packs and the mcf-data branches.
