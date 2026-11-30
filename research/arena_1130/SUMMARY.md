# Testing arenas: one rulebook for every setup (owner summary, 11-30)

*Educational only — not financial advice.* This is a plan with prepared drafts. Nothing has changed yet; nothing changes
until you say yes in the chat. Paper results, R after costs. Details: `PLAN.md`.

## What we found
- **The accounts run under different rules, so their records cannot be compared.**
  - Primary has a −2R daily stop per setup, a −20R account stop and full-size lots.
  - On Deck has full-size lots and no per-setup stop.
  - Testing A-F have half-size lots and no per-setup stop.
  - Gen has no cost filter.
  - On 11-25 Primary's −20R stop kept its 4 setups out of about 499 trades (487 of them L3). That same day On Deck lost 390.8R.
- **Room is not the problem.** No account ran out of slots in the last 8 sessions. Reps are limited by how often a
  setup fires (median 5.6 trades a week; 25 setups took none) and by entry filters.
- **Big pile-up days drive the records** (PILEUP-1130 rule: over 20 lots and over 3x the setup's usual). They are 5% of
  setup-days but 28% of lots and −1,276R (−997R on 11-25 alone). All 20 of today's top-20 setups carry the `1 day` tag,
  and only 11 of them stay top 20 when ranked on the first 10 lots a day (C10).

## Your decision: three options for the shared rules (all non-Graveyard accounts, Gen included)
| | **A1 (recommended)** | A2 | A3 |
|---|---|---|---|
| In short | Testing rules everywhere | Primary rules everywhere | Testing rules + a −4R emergency stop per setup |
| Per-setup daily stop | none | −2R | −4R |
| Account stop | −300R | −90R (5R x 18 setups) | −300R |
| Lots lost (10-23..11-27) | 0 | 20% (35 setups lose > 1/5 of reps) | 14% (22 setups) |
| Paper R effect | 0 | +1,232R, but +256R without 11-25; 62 setups better / 31 worse | +945R; +107R without 11-25; 41 / 24 |
| Leaderboard | full record **plus** a "what a −2R stop would have left" column | latched record only | partly latched |

Common to all three:
- Lots are half size (1R = 0.125% of equity) with 400 slots.
- Each setup may hold up to 100 open lots.
- The burst brake stays at 30 entries per 10 minutes.
- The 0.15R cost filter is on.
- First entry 09:50 and flatten 15:55.
- Benched rotation applies, and FOOTRACE-EXIT on Fridays.
- No daily lot cap per setup. PILEUP-1130 found a 10-lot cap is not a remedy (58 setups better, 61 worse), and a cap of
  20 would cut 36% of all lots, which breaks your playing-time rule. The board's C10 ranking gives the same fairness.

**Why A1:**
- A1 keeps every rep.
- It judges setups on their full results, which is why you removed the arena stop on 10-22 (ST-A).
- We can still show exactly what a Primary-style −2R stop would have booked, computed from the journal.
- A2 cuts a fifth of the reps. Its R gain comes almost all from one day (11-25).

## What changes under A1
- **Primary becomes "Testing H"** and **On Deck becomes "Testing G".** They keep the same Alpaca accounts and
  history, and no workflow change is needed.
- Primary's 4 setups stay where they are; only the rules around them change.
- The BASE1 shadow, the Primary shadow lane and the Primary scoreboard end. A "Virtual Primary" scorecard, computed
  from the journals, replaces the scoreboard.
- **27 setups change account**, so copies of one idea, long and short members of one family, and setups that trade
  the same stocks are not in the same account. Pairs in conflict inside one account go from 24 to 1. Each account
  holds 16-18 setups. Explore 1 and Live Lab (Testing B and C) stay the low-rep homes.
- **New leaderboard (as PILEUP-1130 proposed, plus three columns):**
  - ranked on C10 (the first 10 lots a day);
  - pile-up days, pile-up lot share, a "piles up" tag, flaw score, and R without pile-up days;
  - rule-period tag;
  - R per setup-day, R under a −2R stop, lots/week.
  A "rules-clean" view counts only trades taken under the new rules.
- **Path to a live Primary:** the bars are fixed now (PLAN section 5).
  1. Contender: at least 15 days and 60 trades under the new rules; positive with and without its best day, on C10,
     and without its pile-up days; no `1 day` tag.
  2. Four green-leaning weeks in the Virtual Primary.
  3. At least 15 sessions of full-size rehearsal.
  4. 20 more sessions, a positive 2-year bench, and your yes.
  No setup passes step 1 today.

## What could slowly go wrong, and how we would catch it
| Risk | Check | When |
|---|---|---|
| Bigger paper losing days in the old Primary (no −2R / −20R stop): L3 baskets | Daily: worst account-day R, halt days per account | every session |
| One busy setup's basket halts an account (−300R), costing the others reps | Halt days per account (today: 1 in 165 account-days) | weekly |
| Records ruled by pile-up days | Board: C10 rank, flaw score, "R w/o pile-up days" | weekly |
| Rare setups still get no reps (25 at zero) | Reps line: traded-session rate, setups at 0 | weekly |
| Old and new rule periods mixed on the board | Rule-period tag and rules-clean view | before every review |
| Gen gets fewer trades (cost filter, half lots) | Gen lots/day vs 107 today | 12-04 |

## How to undo
- The change is one config commit plus the assignments file. Revert that commit outside market hours, regenerate the
  assignments, and add a ledger "reverts" line.
- The journals and records are untouched. Trades taken under the new rules carry their rule-period tag.

## When to apply (your choice)
- **Apply after today's close**, on your confirmation. Primary's part is an epoch change, so this needs your waiver of
  the Friday-only rule.
- **Apply at the 12-04 Friday-after-close window** (the epoch rule as written).
- **Recommended: 12-04.** The dry run showed 75 tests and several reports still assume Primary and On Deck are special.
  They need updating during the week first.
- **Discuss first**, for example on A1 vs A2, or on keeping Primary as a full-size rehearsal as VPRIMARY suggested.

**Check-ins:**
- 12-04: Friday review of the first sessions under the new rules.
- 12-11: reps, halts and pile-ups after 1-2 weeks.
- 12-19 or 12-29: the first rules-clean contenders (15 sessions after the switch).
- 01-08: whether any setup is close to the Virtual Primary bar.

*Educational only — not financial advice.*
