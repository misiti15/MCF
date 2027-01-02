Educational only — not financial advice

# KH-20 Survivorship bend — DISPATCH

Run 2027-01-01-20 KH, lane H (Move Hunt), area KH-20: "How far, and which way, does survivorship bend Move Hunt
rates?" Written 2027-01-02 about 02:00 UTC (evening of 2027-01-01 ET), market closed. RESEARCH ONLY: a measurement
on stored bars. No setup, exit, config, rule, account, backlog or ledger entry is touched. Nothing is scored in
this file.

## 1. The claim

- Row KH-20 in `research/kestrel/REGISTRY.md` is `claimed 2027-01-01-20 KH` (commit 47542544, already pushed).
- Question: the "2-year history bars" packs were built from the Alpaca asset list as it stood on the pull date
  (2026-11-17..20), so names that had left the list by then are missing. The "Live session bars" packs (from
  2026-10-06) hold the names the live system really had that day. How much, and in which direction, does the
  missing-names problem move the standing who-moves numbers (base rate, repeat rate, opening-range and gap lifts,
  recall@50 of the 09:50 score)?
- Why it matters: every Move Hunt study that trains or tests on the 2-year tier carries this bias with no size
  and no sign attached. KNOWLEDGE only says "treat that tier as survivor-biased".

## 2. Dedup check (rule: more than half answered = dup)

Searched for `survivor`, `delist`, `dead tick`: REGISTRY.md, `research/explorer/TOPICS.md`,
`research/explorer/INDICATORS.md`, `research/backlog.jsonl` titles, research folder names, and the Move Hunt
folders (`research/movehunt_1127`, `research/movehunt_1209`, `research/bdi/moves`).

| prior | what it did | overlap with KH-20 |
|---|---|---|
| KH-04 `runs/2026-12-30-KH-repeat-movers/SKEPTIC_LEAK.md` section 4 (post-hoc) | Pooled repeat rate of names gone from the last 20 packs: 9.64% vs a 5.75% base (ratio 1.68; 1,431 rows, 111 names) against 6.36% / 4.24% (1.50) for names still there. Tier ratios 1.54 (2-year history bars) vs 1.80 (Live session bars) | One rate, one post-hoc cut, 2-year tier only, "gone from the packs" mixes dead names with names that only went quiet. No paired rebuild, no other rate, no size for the tier. The lead this row comes from, not an answer |
| Explorer B29 (TOPICS.md line 135, **open, their queue**) | "Dead tickers put back": re-score 5 PROMISING setups with dead names included | Setups' R, not who-moves rates. Different target. Not taken; its method (B6 `code/s0_dead.py`) is named in PREREG as the follow-up only |
| Explorer B6 `2026-12-24-B-earnings-gap` (done, FAIL) | One earnings-gap setup on 2016-2026 with 3,159 dead tickers added | One setup's R. Useful fact: Alpaca's list drops dead tickers outright but still serves their bars |
| REGISTRY KQ-30 (open) | Survivorship of SETUPS in a long-record panel | Different population (setups, not symbols) |
| `research/forward/long_survivors` | A tracker of two long setups | Unrelated (name only) |
| `research/backlog.jsonl` | 0 titles with survivor / delist / dead ticker | none |
| INDICATORS.md | no hit | none |
| movehunt_1127 / movehunt_1209 | survivorship named as a caveat only | no measurement |

261 research `.md` files mention survivorship, all as a caveat. None measures the direction or size of the bias
on a Move Hunt rate by rebuilding the same sessions twice. **Result: not more than half covered. Not a dup.**

## 3. Rule-26 (guardrail) and other rule checks

- Rule 26: this is a measurement of a data bias. It is none of the ask-first items (no book by green %, no
  day-type switch, no sizing tilt, no trade cap, no CWT12/14 variant, no execution tune, no gate on a proven
  setup, no "2-year meets parent" pass, no early-kill verdict, no Guild / Reddit work, no latency project, no
  STOP2 item). No setup comes out of it.
- Protected list (docs/PROTECTED.md): nothing is questioned or changed.
- Conflict check (owner 2026-11-19): none found. The run does not re-rate any earlier verdict; it only attaches a
  size and a sign to the "survivor-biased" label.
- Locked block 2024-11-01..2025-02-28: never read. No `1day` pack dated before 2025-05-20 is opened (this run
  opens `1day` packs only from 2026-10-06 on).
- No fresh holdout exists: the Live sessions to 2026-12-23 were already scored by KH-04. PREREG says so and
  treats every number as a description of these sessions.

## 4. What the scout found (names and dates only; no rate, no move, no return was computed)

1. **Releases.** `bars-2026-10/11/12` (Live session bars, 64 sessions 2026-10-06..2026-12-31) and
   `bars2y-2025-03`..`bars2y-2026-10` (2-year history bars, to 2026-10-05). The two tiers never share a date, so
   the same dates cannot be compared tier against tier; the survivor-style universe has to be rebuilt.
2. **How each tier picks names** (`mcf/replay/packs.py`). Live: the dated `universe.csv` the live prep used that
   day (pack metadata `universe_source`; session 2026-10-06 uses the 2026-10-07 copy, the earliest). 2-year: the
   live filters applied point-in-time to `candidate_assets()`, which is **today's** Alpaca asset list (active and
   tradable, or inactive; major exchanges; no partnership flag). That list call is the whole survivorship
   mechanism.
3. **Bars of the early Live sessions were fetched late.** Sessions 2026-10-06..11-16 were all fetched on
   2026-11-16; from 11-17 each session is fetched the same night. Names came from the dated universe file, so
   the name list is point-in-time, and Alpaca still served bars for names that had died (4,905 of 4,909 asked
   symbols have bars on 10-06).
4. **Today's list** (2 GET requests, 2027-01-02 about 01:45 UTC; 33,574 rows; file in scratch): 14,449 active,
   18,860 inactive; 14,911 pass the 2-year builder's candidate filter.
5. **Names of a Live universe that a rebuild today would not carry:**

   | session | universe | not on the list at all | inactive | fail the candidate filter (all reasons) |
   |---|---|---|---|---|
   | 2026-10-06 | 4,898 | 31 | 1 | 67 |
   | 2026-10-20 | 4,778 | 27 | 1 | 34 |
   | 2026-11-13 | 5,109 | 12 | 0 | 18 |
   | 2026-11-17 | 5,117 | 9 | 0 | 13 |
   | 2026-12-31 | 5,149 | 0 | 0 | 0 |

   Dead names leave the list completely (1 inactive against 31 gone), which is why the 2-year packs show only
   1-8 "inactive" names a session: that count is a floor, not the size of the hole.
6. **Among liquid names it is thin.** On 2026-10-06, 1,215 names pass the eligibility floors (daily basis, $95M);
   9 of them fail today's candidate filter: 4 are off the list (KVUE, MSGS, ROKU, VAL) and 5 are still listed but
   filtered (partnership flag: AGQ, EPD, GS, UGL; exchange now TXSE: ET). So at 3 months' distance about 0.3% of
   eligible names are truly gone. Some off-list names are renames (BKH -> BKHA style), which a rebuild would
   carry under the new symbol.
7. **Daily history.** Each Live `1day` pack holds 55 prior daily bars for that session's own names (footer
   minimum 2026-07-20 for the 10-06 pack), dead names included. The 2-year minute packs do not hold the names
   that died between 10-06 and the 11-17 pull, so prior-day facts on the Live tier must come from the `1day`
   packs, not from the 2-year chain KH-04 used.

## 5. Plan

PREREG.md (this folder) fixes universes, rates, 12 configurations, the bias statistic, the bars and the file
contract before anything is scored. Then: builder -> three analysts (A base + repeat rates, B lifts + recall,
C who the dropped names are + time profile) -> skeptic -> NOTES.
