# Round 6 census — ADD3 (cost-structure variants of X1b), pre-registered 2026-12-05 ~02:42 ET
Educational only — not financial advice. Written after T3 + T2 of X1a / X1b and BEFORE any 2024-26 score of family X
(the 2024-26 run for X1a/X1b was stopped during raw hits, before scoring, so the third window stays clean for X).

Facts so far (LIVE-L / gross): X1b EXT25-S-noon T3 84 tr +0.463 / +0.627 (w/o best +0.277, best day 42%, both years > 0);
T2 138 tr +0.011 / +0.190 (w/o best -0.041, best day 459%) -> BENCH FAIL on T2. X1a T2 -0.007 / +0.171.
Gross edge holds on T2 (~+0.17..+0.19R) but LIVE-L costs take ~0.18R per trade at R = 0.25 x ATR.

Cost-structure variants (exit unchanged: stop 1R, no target, flat 15:55; <= 2 changes from X1b):
| id | change(s) vs X1b | why |
|---|---|---|
| X1c EXT25-S-r05 | R = 0.5 x daily ATR (was 0.25) | cost per R halves; hold-to-close drift edge should keep most of its R |
| X1d EXT25-S-r05-adv100 | R = 0.5 x ATR; min_adv $100M (was $20M) | + cheaper fills on liquid names |

HONEST STATUS of the windows for these two: T3 = mining window; **T2 is no longer clean for family X** (X1a/X1b T2
results seen before writing this); 2024-26 (FIT+CHECK) is clean. Verdicts will be reported with the full BENCH bar
AND this caveat; a "pass" that relies on T2 is labelled "T2 not clean (family seen)". Configs tried: 61 + 2 = 63.
