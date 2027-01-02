Educational only — not financial advice

POST-HOC (not in PREREG; labelled as exploratory). Source: Live AH lots, LR8 R.

## Tape size vs direction after entry (AH, Live lots; SPY / stock 1-min bars)

|                           |       W1 |       W2 |       W3 |      W4 |       W5 |   prior W3+W4 |
|:--------------------------|---------:|---------:|---------:|--------:|---------:|--------------:|
| lots                      | 1155     | 1704     | 1996     | 797     | 1018     |      2793     |
| rng_atr p50               |    0.36  |    0.424 |    0.391 |   0.321 |    0.311 |         0.368 |
| stk fav to close ATR mean |    0.024 |    0.026 |    0.06  |  -0.005 |   -0.038 |         0.041 |
| SPY fav to close % mean   |    0.035 |    0.033 |    0.148 |   0.017 |   -0.072 |         0.111 |
| SPY fav held % mean       |    0.013 |    0.045 |    0.107 |   0.03  |   -0.068 |         0.085 |
| share SPY against >0.2%   |   10.649 |   31.221 |   22.395 |  24.341 |   28.585 |        22.95  |
| tgt% tgt-lots             |   31.791 |   42.224 |   39.199 |  30.25  |   18.579 |        36.284 |

## Target rate (target lots) and R/lot (all lots) by spyb

| spyb       |   ('mean', 'W1-W2') |   ('mean', 'W5') |   ('mean', 'prior') |   ('size', 'W1-W2') |   ('size', 'W5') |   ('size', 'prior') |   ('R/lot mean', 'R/lot W1-W2') |   ('R/lot mean', 'R/lot W5') |   ('R/lot mean', 'R/lot prior') |
|:-----------|--------------------:|-----------------:|--------------------:|--------------------:|-----------------:|--------------------:|--------------------------------:|-----------------------------:|--------------------------------:|
| <-0.3      |               0.294 |            0.147 |               0.273 |                 282 |               68 |                 403 |                          -0.399 |                       -0.584 |                          -0.412 |
| -0.3..-0.1 |               0.251 |            0.159 |               0.239 |                 263 |              245 |                 251 |                          -0.263 |                       -0.319 |                          -0.189 |
| ±0.1       |               0.295 |            0.161 |               0.332 |                 577 |              161 |                 229 |                          -0.037 |                       -0.149 |                          -0.109 |
| 0.1..0.3   |               0.361 |            0.268 |               0.416 |                 371 |               41 |                 269 |                           0.037 |                        0.041 |                           0.066 |
| >0.3       |               0.64  |            0.471 |               0.499 |                 411 |               34 |                 441 |                           0.395 |                        0.333 |                           0.331 |

## Target rate (target lots) and R/lot (all lots) by rngb

| rngb     |   ('mean', 'W1-W2') |   ('mean', 'W5') |   ('mean', 'prior') |   ('size', 'W1-W2') |   ('size', 'W5') |   ('size', 'prior') |   ('R/lot mean', 'R/lot W1-W2') |   ('R/lot mean', 'R/lot W5') |   ('R/lot mean', 'R/lot prior') |
|:---------|--------------------:|-----------------:|--------------------:|--------------------:|-----------------:|--------------------:|--------------------------------:|-----------------------------:|--------------------------------:|
| q1 small |               0.069 |            0.018 |               0.128 |                 478 |              228 |                 391 |                          -0.043 |                       -0.14  |                          -0.026 |
| q2       |               0.273 |            0.19  |               0.317 |                 377 |              163 |                 460 |                          -0.109 |                       -0.189 |                           0.006 |
| q3       |               0.479 |            0.404 |               0.493 |                 482 |              114 |                 373 |                          -0.089 |                       -0.332 |                           0.02  |
| q4 big   |               0.618 |            0.477 |               0.541 |                 565 |               44 |                 366 |                           0.059 |                       -0.182 |                           0.066 |

- Re-weighting (target lots, cells = SPY-direction bucket x range quartile, 20 shared cells): prior rate 0.364; W5 actual 0.186; prior cell rates on W5's tape mix 0.270 (tape explains 53% of the gap); W5 cell rates on the prior tape mix 0.303
- lot-level spearman(target hit, rng_atr) target lots: +0.411
- lot-level spearman(target hit, spy_fav_close%) target lots: +0.244
- lot-level spearman(target hit, stk_fav_close_atr) target lots: +0.528