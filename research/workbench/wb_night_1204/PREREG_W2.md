# WB-NIGHT-1204 — Wave 2 pre-registration (written and pushed BEFORE scoring; no wave-1 result had been read)

Same pipeline, legs, split, pass rule and diagnosis basis as PREREG_W1.md. Educational only - not financial advice.
Considered and not pre-registered (no mechanism the FIT-half live trades support): GEN-261023-06 (8 FIT trades; its 2R target / 0.5R stop
record is one day, 11-23, plus one +16.6R outlier on 11-18), GEN-261026-03 and NM-RWR4 (no loser pattern; wb_top30 exit copies already
failed), GEN-261028-05 and GEN-261023-02 (6-10 matched FIT trades), Tier B ST5 / ST6 / CWT09-lowerhalf / GEN-261023-09 / GEN-261027-01
(2-12 matched FIT trades), GEN-261022-01 (GY; no loser pattern beyond bars-since-HOD noise), NS2-* (losing, 100+ live: C3-WB bar).
**Guardrail item, flagged and NOT tested (needs the owner's yes):** GEN-261020-09 (proven parent, best-day share 95%): FIT-half losers came
with breadth 0.16 vs winners 0.37 and later entries (11:45 vs 11:05). A breadth gate or window cut on a proven setup is on the rule-26 list
("gates on proven setups").


| # | copy | built on | change(s) vs parent | mechanism (from FIT-half live evidence) |
|---|---|---|---|---|
| 1 | `GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short-WB2` | parent | target 0.5R -> 0.4R (stop 1R unchanged) (`{"tgt_scale": 0.8}`) | FIT-half live (4 sessions, 39 matched): 29 of 39 exit at the flatten (avg -0.10R), 10 at the 0.5R target; winners' MFE median 0.43R, losers' 0.17R. Same mechanism as W1 GEN-261029-06-WB2 (a late-window short fade travels less than its target before the close): target set at the winners' median MFE rounded down to 0.05R. Exit-only (proven parent). |
| 2 | `GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB3` | GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB1 | WB1 (QQQ from open > +0.5%) + QQQ from open <= +1.0% (`{"gates": [["qqq_fo", ">", 0.5], ["qqq_fo", "<=", 1.0]]}`) | Builds on Tier A copy WB1 (CHECK w/o best day -0.136: one-day carried). FIT-half live trades that pass WB1 (30, but only 3 sessions: thin): losers came with QQQ from open +1.26% vs winners +0.70% (top tercile ~0R) - a late-morning dip buy on an index already up > 1% buys into a stretched tape that tends to fade into lunch. Graveyard parent: GY-LIFE label 'needs owner yes' unless clean on both legs. |

Copies pre-registered in this wave: **2**. Educational only - not financial advice.
