Educational only - not financial advice.

# UPDAY-1218: does an "up morning" mean the day keeps going up? (owner request 12-18, research only)

**What you asked (12-18):** if the market opens above yesterday's close and stays there for the first 30 minutes (or
any version of that), does the up day carry on? If yes, build new LONG setups with that as rule #1, then run the
auto generator. No trades 09:30-09:50.

**Short answer: no, the "above yesterday's close" version doesn't work as a signal. A different version looked a bit
promising, but no setup built on it was good enough to deploy, so nothing was deployed.**

- Opening above yesterday's close and staying there for 30 minutes (44% of days) makes a green close likely (79% vs
  55%), but that's mostly the head start. From 10:00 onward SPY does no better than on any other day (+1.2 bp vs
  +1.4 bp, t -0.07). Every "above the prior close" version we tried (at 09:50 / 10:00 / 10:20 / 10:30, at any point,
  gaps, gap-and-hold) gave the same answer.
- The version that did carry some information is **SPY-OPN60: SPY never dips below today's OPEN from 09:30 to
  10:29** (about 12% of days, ~30 a year). From 10:30 to the close SPY made +10.6 bp vs +1.2 bp normally (t 2.14), and
  the sign held in the newer 2026 data (+22 bp, t 3.21) and the last 6 days. It still missed the pre-set bar
  (t >= 3 after 240 tries), so it is "debatable", not proven.
- We then built 6 hand-made long setups with that gate first (27 configs, 2-year backtest) and ran the Setup
  Generator with the gate forced on (3,045 configs). **None qualified:** the hand-built longs all lost money after
  costs on gated days (best +0.027R per trade, below 0 without their best day, last weeks negative) and have no
  promising parent to be admitted under the "debatable" route; of the generator's 14 kept picks, 6 trade on only 4-9 of
  the 54 gated days (a day-type bet), 5 are carried by one day, 10 of the 11 with recent (Oct-Dec) trades lose money
  there, and the gate version the live system can actually see (5-minute bars) leaves 11 of 14 flat or negative
  without their best day.
- Live arena longs lose about -0.15R per trade on every kind of day; up-early days are only slightly less bad. A
  morning filter can't rescue a long that has no edge of its own.

**What changed:** nothing in config, setups, ledger or backlog. The 13 seats reserved for this work stay free.
**Worth keeping:** "stayed above the open for the first hour" is the one morning reading with the same sign in the
old data, 2026 and most years. It could be revisited as an on/off test for an existing long with its own edge.

Rule-change context: market-only study (A) is unaffected by MCF rules; the live-longs check (B) spans ARENA 12-02.
Files: studyA/ (market stats, 240 configs), studyB/ (stock longs, 46 configs), build/ (hand-built, 27 configs),
gen/ (generator, 3,045 configs), RESULTS.md, results.csv (every config row kept).
