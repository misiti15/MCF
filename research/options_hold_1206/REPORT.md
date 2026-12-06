# Options expiry chooser: a move expected within 1-5 trading days (OPTIONS_HOLD_1206, 2026-12-06)

**Educational only — not financial advice.**
Buyer's planning study only: no orders, no trading code, no config / ledger / assignment change. Alpaca market data GET only; keys never printed or written.
The locked block 2024-11-01..2025-02-28 was never requested or read. Pre-registration pushed before any score (8934edd800, amendment A1 b2ac83546b).
This is NOT a test of MCF signal edge (`research/options_1206` answered that: no edge). It answers: *if I expect a move of size X within H days, which expiry should I buy?*

**Data source (GLOSSARY):** 2-year history, option-bar repricing — real Alpaca OPRA 1-minute option bars. 302,299 contract entries
(313 entry days, every 2nd trading day 2024-01-19..2024-10-24 and 2025-03-03..2026-11-27; 9,445 name-days; 33 names), each priced at
~10:00 and again near 15:55 on each of the next 0-4 trading days = 1,357,686 priced holds. 85.5% of exits are real traded prices; 14.5% are
Black-Scholes at the entry IV (3% at 0-2 DTE, 16-22% at 14-60 DTE; flagged). "Model" numbers (Black-Scholes) are labelled and never mixed in.
**Costs:** half the measured spread × 1.5 per side + $0.05 per contract per side (spreads from the Friday 12-04 closing-quote snapshot).
**Move sizes** are in ATR = the stock's 14-day average daily range before the entry (SPY ≈ 1.0%, NVDA ≈ 3.4% typical).
**Cells / configs counted: 15,500** (2,704 primary real cells, 2,299 with n ≥ 30; 3,713 timing cells; 5,076 model cells; 459 window×expiry summaries;
216 hold-out rows; 692 overnight cells; 771 weekend cells; 1,276 earnings-window cells; 490 sweet-spot rows; 103 decision rows),
each primary cell under 4 cost variants. Running research total ≈ 80,700. Descriptive study: no pass / fail.

## 1. The plain-English answer

**The one-line rule: buy about one week of expiry for every night you expect to hold, and for a same-day move buy 2-3 days.**

0.50 delta (at the money), +1 ATR move; brackets = the 70% variant or a different answer for a +2 ATR move.

| You expect the move... | Index ETFs (SPY/QQQ/IWM) | A-list stocks | B-list stocks |
|---|---|---|---|
| **today** (sell by 15:55) | best **2 DTE**; longest sensible **3 DTE** (70%: 5) | best **2 DTE**; longest **2 DTE** (70%: 3) | best **2 DTE**; longest **3 DTE** |
| **by tomorrow** (1 night) | best **7 DTE**; longest **7 DTE** (+2 ATR or 70%: 10) | best **10 DTE**; longest **10 DTE** | best **7 DTE**; longest **7 DTE** (+2 ATR or 70%: 10) |
| **within 2 nights** | best **14 DTE**; longest **14 DTE** | best **14 DTE**; longest **14 DTE** | best **10 DTE**; longest **10 DTE** (70%: 14) |
| **within 3 nights** | best **21 DTE**; longest **30 DTE** (70%: 45) | best **21 DTE**; longest **21 DTE** (70%: 30) | best **21 DTE**; longest **21 DTE** (+2 ATR or 70%: 30) |
| **within 4 nights** | best **30 DTE**; longest **45 DTE** (70%: 60) | best **30 DTE**; longest **30 DTE** (+2 ATR or 70%: 45) | best **21 DTE**; longest **21 DTE** (70%: 30) |

At **0.70 delta** (in the money) everything moves one step shorter, because in-the-money options decay less: ETFs today 1 DTE, 1 night 2-3,
2 nights 7-10, 3 nights 10-14, 4 nights 14; stocks today 1 DTE, 1 night 3-5, 2 nights 7-10, 3-4 nights 10-14.

How to read it: "best" = the shortest expiry whose decay with NO move over the whole window stays at or under 15% of what you paid
(it then gives the biggest return for the move among the "safe" expiries); "longest sensible" = the longest expiry that still gives at least
80% (70%) of that best return. For stocks the hit-rate view (below) keeps pointing at ~10 DTE for 2-4 night holds, because single-stock
weeklies beyond ~2 weeks were quoted much wider at the close; if you go longer on a stock, use the standard monthly (3rd Friday).

What the numbers say:
1. **If the move comes, shorter always pays more.** A +1 ATR move made +299% on a same-day 0DTE SPY/QQQ/IWM option, +98% on 3 DTE,
   +46% on 14 DTE, +18% on 60 DTE (after costs). That is the pre-registered "sweet spot": it is always the shortest expiry that lasts the window.
2. **If it doesn't come, shorter always loses more.** With no move, 0DTE lost 79% by the close; 2-3 DTE lost 12-15% same day; 7 DTE 5% same day,
   15% over one night, 26% over two nights. So the pre-registered "longest sensible" rule (≥ 80% of the best return AND ≤ 15% decay) finds
   **no expiry** in most cells: the best-return expiry always decays too fast. That is why the table above applies the 15% decay cap first
   (added after seeing the results, labelled).
3. **"How often must I be right?"** (added view): the hit rate that breaks even if the alternative is "no move".
   For a same-day +1 ATR move it is ~11-13% for anything from 1 to 14 DTE on the ETFs, but 21% for 0DTE. For 1 night it is 18-20% for 7-45 DTE
   (ETFs). It roughly doubles if the alternative is a 1 ATR move the wrong way. Long expiries are not "safer" in this sense: they lose less but also gain much less.
4. **A move that slips a day or two costs little, if it still comes.** For a 7 DTE ETF option, a +1 ATR move paid +73% on day 1, +71% if it came on
   day 2, +70% on day 3 and +48% on day 4. The real cost of holding is the no-move case: 7 DTE goes −9% (day 1) → −18% (day 2) → −29% (day 3) → −61% (day 5).
5. **Overnight gaps hurt short expiries most.** A gap of 0.75-1.5 ATR against you took 93% off a 1 DTE option overnight, 56% off 7 DTE, 42% off 14 DTE,
   28% off 30 DTE, 20% off 60 DTE (before costs). Gaps ≥ 1 ATR happen on ~3-5% of normal nights but 43-63% of earnings nights.
6. **Fridays cost extra.** A one-night hold over a weekend loses more with no move: 7 DTE A-list −13% → −20%, B-list −12% → −17%; 5 DTE −18..−21% → −29..−31% (before costs). A Friday 3 DTE option is a Monday expiry: −62..−88%.
7. **0.70 delta (in the money) halves the no-move pain on short expiries** (0DTE ETF −31% vs −79% at 0.50Δ) for roughly 60% of the punch (+178% vs +299%).

## 2. Key tables (0.50Δ, real bars, after costs unless stated; "–" = n < 30 or expiry cannot last the window)
Rows: how long you hold (same day = buy ~10:00, sell 15:55; 1 night = sell 15:55 the next trading day, ...). Columns: days to expiry at purchase.

#### Decision summary (0.50Δ, +1 ATR move unless noted)
| Group | Window | Max punch (pre-reg sweet spot) | Lowest hit rate needed | Expiries within 2 pts of it | Decay ≤ 15% from | Longest sensible (decay cap first, ≥ 80% of best) | 70% / 90% |
|---|---|---|---|---|---|---|---|
| Index ETFs | same day | 0d (+299%) | 7d (11%) | [2, 5, 7, 10, 14] | 2d (+109%) | 3d | 5 / 2 |
| Index ETFs | 1 night | 1d (+176%) | 14d (18%) | [7, 10, 14, 30, 45] | 7d (+72%) | 7d | 10 / 7 |
| Index ETFs | 2 nights | 2d (+120%) | 45d (23%) | [30, 45, 60] | 14d (+48%) | 14d | 14 / 14 |
| Index ETFs | 3 nights | 3d (+84%) | 45d (28%) | [45, 60] | 21d (+30%) | 30d | 45 / 30 |
| Index ETFs | 4 nights | 5d (+62%) | 60d (33%) | [45, 60] | 30d (+25%) | 45d | 60 / 30 |
| A-list stocks | same day | 0d (+343%) | 3d (9%) | [3, 7] | 2d (+126%) | 2d | 3 / 2 |
| A-list stocks | 1 night | 1d (+203%) | 10d (17%) | [3, 10] | 10d (+62%) | 10d | 10 / 10 |
| A-list stocks | 2 nights | 2d (+137%) | 10d (24%) | [10] | 14d (+38%) | 14d | 14 / 14 |
| A-list stocks | 3 nights | 3d (+104%) | 10d (31%) | [10] | 21d (+22%) | 21d | 30 / 21 |
| A-list stocks | 4 nights | 3d (+100%) | 10d (42%) | [10] | 30d (+18%) | 30d | 45 / 30 |
| B-list stocks | same day | 0d (+345%) | 3d (12%) | [1, 2, 3, 5] | 2d (+110%) | 3d | 3 / 2 |
| B-list stocks | 1 night | 1d (+175%) | 3d (20%) | [3] | 7d (+63%) | 7d | 10 / 7 |
| B-list stocks | 2 nights | 2d (+132%) | 3d (32%) | [3, 7, 10] | 10d (+50%) | 10d | 10 / 10 |
| B-list stocks | 3 nights | 3d (+99%) | 10d (38%) | [10] | 21d (+16%) | 21d | 30 / 21 |
| B-list stocks | 4 nights | 3d (+85%) | 10d (46%) | [10] | 21d (+15%) | 21d | 30 / 21 |


#### Index ETFs: return on premium after costs, 0.50Δ, for a +1 ATR favourable move (median, n ≥ 30)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | +299% | +147% | +109% | +98% | +83% | +73% | +54% | +46% | +32% | +28% | +22% | +18% |
| 1 night | – | +176% | +123% | +107% | +89% | +73% | +57% | +50% | +34% | +29% | +23% | +19% |
| 2 nights | – | – | +120% | +96% | +88% | +69% | +55% | +48% | +32% | +30% | +26% | +21% |
| 3 nights | – | – | – | +84% | +76% | +59% | +51% | +44% | +29% | +27% | +23% | +19% |
| 4 nights | – | – | – | – | +63% | +54% | +45% | +40% | +28% | +25% | +22% | +18% |

#### A-list stocks: return on premium after costs, 0.50Δ, for a +1 ATR favourable move (median, n ≥ 30)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | +343% | +166% | +126% | +91% | – | +75% | +52% | +39% | +24% | +21% | +15% | +11% |
| 1 night | – | +203% | +136% | +112% | – | +73% | +62% | +37% | +24% | +21% | +15% | +12% |
| 2 nights | – | – | +137% | +103% | +92% | +69% | +63% | +38% | +22% | +20% | +16% | +13% |
| 3 nights | – | – | – | +104% | – | +63% | +57% | +38% | +22% | +17% | +14% | +12% |
| 4 nights | – | – | – | +100% | – | +60% | +52% | +36% | +20% | +18% | +14% | +10% |

#### B-list stocks: return on premium after costs, 0.50Δ, for a +1 ATR favourable move (median, n ≥ 30)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | +345% | +151% | +110% | +90% | +77% | +62% | +49% | +28% | +17% | +14% | +8% | +3% |
| 1 night | – | +175% | +125% | +100% | +75% | +63% | +48% | +30% | +19% | +15% | +10% | +7% |
| 2 nights | – | – | +132% | +95% | +77% | +64% | +50% | +32% | +18% | +14% | +10% | +7% |
| 3 nights | – | – | – | +99% | +70% | +59% | +48% | +31% | +16% | +13% | +10% | +6% |
| 4 nights | – | – | – | +85% | +62% | +55% | +45% | +28% | +15% | +12% | +8% | +5% |

#### Index ETFs: +2 ATR move
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | – | – | – | – | – | – | – | – | – | – | – | – |
| 1 night | – | +318% | +231% | +223% | +166% | +134% | +114% | +91% | +66% | +58% | +47% | +36% |
| 2 nights | – | – | +238% | +188% | +174% | +132% | +108% | +94% | +62% | +56% | +45% | +38% |
| 3 nights | – | – | – | +210% | +180% | +142% | +116% | +100% | +71% | +58% | +48% | +40% |
| 4 nights | – | – | – | – | +174% | +142% | +112% | +91% | +64% | +54% | +49% | +40% |

#### A-list stocks: +2 ATR move
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | – | – | – | – | – | – | – | – | – | – | – | – |
| 1 night | – | +407% | – | +230% | – | +173% | +135% | +99% | +67% | +53% | +44% | +35% |
| 2 nights | – | – | +311% | +234% | – | +166% | +142% | +96% | +63% | +55% | +45% | +33% |
| 3 nights | – | – | – | +246% | – | +169% | +134% | +96% | +62% | +49% | +44% | +31% |
| 4 nights | – | – | – | +206% | – | +164% | +135% | +100% | +66% | +53% | +43% | +33% |

#### B-list stocks: +2 ATR move
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | – | – | – | – | – | +138% | – | +74% | +57% | +40% | – | – |
| 1 night | – | +361% | +274% | +212% | +158% | +140% | +114% | +75% | +56% | +42% | +33% | +19% |
| 2 nights | – | – | +284% | +214% | +180% | +143% | +110% | +80% | +52% | +43% | +34% | +23% |
| 3 nights | – | – | – | +235% | +195% | +149% | +118% | +83% | +55% | +44% | +33% | +23% |
| 4 nights | – | – | – | +226% | +172% | +150% | +118% | +86% | +55% | +44% | +33% | +26% |

#### Index ETFs: decay with NO move (before costs, % of premium)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | -78% | -20% | -12% | -12% | -8% | -5% | -3% | -3% | -2% | -2% | -0% | -1% |
| 1 night | – | -85% | -33% | -33% | -25% | -15% | -10% | -8% | -5% | -3% | -2% | -2% |
| 2 nights | – | – | -87% | -57% | -48% | -26% | -19% | -14% | -9% | -6% | -5% | -4% |
| 3 nights | – | – | – | -87% | -83% | -42% | -28% | -20% | -11% | -8% | -6% | -5% |
| 4 nights | – | – | – | -91% | -92% | -60% | -36% | -28% | -15% | -11% | -8% | -6% |

#### A-list stocks: decay with NO move (before costs, % of premium)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | -80% | -19% | -14% | -6% | -8% | -5% | -4% | -2% | -1% | -1% | -1% | -0% |
| 1 night | – | -88% | -38% | -22% | -25% | -15% | -9% | -7% | -5% | -4% | -2% | -3% |
| 2 nights | – | – | -92% | -42% | -41% | -26% | -17% | -12% | -8% | -6% | -4% | -3% |
| 3 nights | – | – | – | -66% | -72% | -37% | -23% | -18% | -12% | -9% | -6% | -5% |
| 4 nights | – | – | – | -94% | -89% | -52% | -35% | -24% | -17% | -13% | -8% | -6% |

#### B-list stocks: decay with NO move (before costs, % of premium)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | -78% | -18% | -10% | -6% | -6% | -4% | -3% | -2% | -1% | -1% | -1% | -1% |
| 1 night | – | -87% | -39% | -20% | -23% | -13% | -8% | -6% | -4% | -3% | -2% | -2% |
| 2 nights | – | – | -91% | -40% | -43% | -25% | -15% | -11% | -7% | -5% | -4% | -3% |
| 3 nights | – | – | – | -67% | -64% | -36% | -22% | -16% | -11% | -7% | -5% | -3% |
| 4 nights | – | – | – | -93% | -90% | -50% | -32% | -22% | -14% | -10% | -6% | -5% |

#### Index ETFs: break-even move after costs (ATR)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | 0.20 | 0.14 | 0.14 | 0.14 | 0.12 | 0.11 | 0.12 | 0.14 | 0.20 | 0.15 | 0.17 | 0.18 |
| 1 night | – | 0.33 | 0.26 | 0.27 | 0.27 | 0.23 | 0.21 | 0.21 | 0.28 | 0.23 | 0.20 | 0.23 |
| 2 nights | – | – | 0.46 | 0.44 | 0.42 | 0.37 | 0.34 | 0.31 | 0.34 | 0.28 | 0.27 | 0.27 |
| 3 nights | – | – | – | 0.59 | 0.59 | 0.53 | 0.45 | 0.41 | 0.41 | 0.37 | 0.31 | 0.30 |
| 4 nights | – | – | – | – | 0.68 | 0.64 | 0.56 | 0.53 | 0.47 | 0.44 | 0.34 | 0.37 |

#### A-list stocks: break-even move after costs (ATR)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | 0.20 | 0.15 | 0.10 | 0.12 | 0.11 | 0.11 | 0.09 | 0.31 | 0.40 | 0.38 | 0.45 | 0.51 |
| 1 night | – | 0.33 | 0.30 | 0.23 | 0.31 | 0.23 | 0.18 | 0.36 | 0.48 | 0.44 | 0.47 | 0.55 |
| 2 nights | – | – | 0.42 | 0.38 | 0.43 | 0.35 | 0.27 | 0.40 | 0.52 | 0.51 | 0.53 | 0.60 |
| 3 nights | – | – | – | 0.47 | 0.51 | 0.45 | 0.40 | 0.46 | 0.59 | 0.57 | 0.60 | 0.59 |
| 4 nights | – | – | – | 0.58 | – | 0.55 | 0.50 | 0.52 | 0.63 | 0.65 | 0.63 | 0.61 |

#### B-list stocks: break-even move after costs (ATR)
| Held | 0d | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| same day | 0.20 | 0.16 | 0.14 | 0.15 | 0.16 | 0.18 | 0.21 | 0.43 | 0.56 | 0.58 | 0.68 | 0.83 |
| 1 night | – | 0.34 | 0.30 | 0.25 | 0.28 | 0.29 | 0.28 | 0.46 | 0.60 | 0.62 | 0.68 | 0.75 |
| 2 nights | – | – | 0.43 | 0.38 | 0.43 | 0.39 | 0.37 | 0.50 | 0.67 | 0.66 | 0.73 | 0.80 |
| 3 nights | – | – | – | 0.51 | 0.61 | 0.50 | 0.46 | 0.55 | 0.70 | 0.73 | 0.73 | 0.88 |
| 4 nights | – | – | – | 0.56 | 0.64 | 0.60 | 0.54 | 0.62 | 0.76 | 0.77 | 0.81 | 0.85 |


## 3. Hold-out, slips and overnight risk
"Advantage to hold out": the price of buying a longer expiry as insurance is lower punch on day 1; the payoff is a much smaller no-move loss
if the move slips. If the move does come late, short and long expiries both still pay (short ones even gain a little from gamma).

#### Index ETFs, 0.50Δ, +1 ATR: move on day 1 vs slipped (after costs, median)
| Expiry | Move day 1, sold day 1 | Slipped to day 2 | day 3 | day 4 | day 5 | No move, held to day 2 | day 3 | day 5 |
|---|---|---|---|---|---|---|---|---|
| 0d | +299% | – | – | – | – | – | – | – |
| 1d | +147% | +186% | – | – | – | -85% | – | – |
| 2d | +109% | +123% | +103% | – | – | -35% | -87% | – |
| 3d | +98% | +113% | +77% | +63% | – | -36% | -58% | – |
| 5d | +83% | +90% | +87% | +67% | – | -27% | -49% | -92% |
| 7d | +73% | +71% | +70% | +48% | +46% | -18% | -29% | -61% |
| 10d | +54% | +56% | +53% | +43% | +36% | -13% | -22% | -38% |
| 14d | +46% | +50% | +46% | +39% | +37% | -11% | -17% | -30% |
| 21d | +32% | +35% | +29% | +26% | +24% | -11% | -14% | -20% |
| 30d | +28% | +29% | +27% | +26% | +22% | -7% | -10% | -15% |
| 45d | +22% | +22% | +27% | +21% | +20% | -5% | -8% | -11% |
| 60d | +18% | +19% | +19% | +17% | +17% | -5% | -7% | -9% |

#### B-list stocks, 0.50Δ, +1 ATR: move on day 1 vs slipped (after costs, median)
| Expiry | Move day 1, sold day 1 | Slipped to day 2 | day 3 | day 4 | day 5 | No move, held to day 2 | day 3 | day 5 |
|---|---|---|---|---|---|---|---|---|
| 0d | +345% | – | – | – | – | – | – | – |
| 1d | +151% | +176% | – | – | – | -88% | – | – |
| 2d | +110% | +131% | +125% | – | – | -43% | -91% | – |
| 3d | +90% | +100% | +92% | +92% | +62% | -25% | -44% | -94% |
| 5d | +77% | +75% | +74% | +62% | +38% | -27% | -47% | -91% |
| 7d | +62% | +62% | +62% | +49% | +45% | -20% | -31% | -54% |
| 10d | +49% | +48% | +46% | +44% | +37% | -17% | -23% | -38% |
| 14d | +28% | +30% | +30% | +25% | +23% | -22% | -26% | -33% |
| 21d | +17% | +18% | +17% | +15% | +11% | -23% | -26% | -31% |
| 30d | +14% | +15% | +14% | +11% | +8% | -20% | -22% | -26% |
| 45d | +8% | +10% | +9% | +9% | +5% | -18% | -19% | -21% |
| 60d | +3% | +7% | +7% | +5% | +2% | -18% | -18% | -19% |

#### Overnight: option value change from 15:55 to ~09:40 next morning, 0.50Δ, before costs, non-earnings nights (median)
| Group | Gap vs you | 1d | 2d | 3d | 5d | 7d | 10d | 14d | 21d | 30d | 45d | 60d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Index ETFs | 0.75-1.5 ATR against | -93% | -78% | -79% | -69% | -56% | -48% | -42% | -34% | -28% | -23% | -20% |
| Index ETFs | > 1.5 ATR against | -96% | – | -89% | -83% | -75% | -66% | -59% | -48% | -44% | – | – |
| Index ETFs | flat (< 0.25 ATR) | -20% | -9% | -10% | -8% | -5% | -3% | -2% | -2% | -1% | -0% | -1% |
| A-list stocks | 0.75-1.5 ATR against | -92% | -80% | -64% | -70% | -56% | -47% | -42% | -36% | -31% | -23% | -21% |
| A-list stocks | > 1.5 ATR against | – | – | -91% | – | -76% | -64% | -61% | -53% | -46% | – | – |
| A-list stocks | flat (< 0.25 ATR) | -28% | -13% | -9% | -12% | -6% | -4% | -3% | -2% | -2% | -1% | -1% |
| B-list stocks | 0.75-1.5 ATR against | -90% | -78% | -68% | -68% | -54% | -45% | -41% | -35% | -29% | -24% | -20% |
| B-list stocks | > 1.5 ATR against | -95% | -93% | -87% | -85% | -69% | -63% | -60% | -53% | -43% | -37% | -31% |
| B-list stocks | flat (< 0.25 ATR) | -24% | -12% | -7% | -10% | -5% | -3% | -2% | -2% | -1% | -0% | -1% |

#### Overnight gap size in ATR (daily bars 2024-01-19..2026-12-04, lock removed)
| Group / day type | n | median abs | 90th pct | 99th pct | ≥ 0.5 ATR | ≥ 1 ATR | ≥ 2 ATR |
|---|---|---|---|---|---|---|---|
| ETF / normal | 1911 | 0.27 | 0.79 | 1.58 | 25.5% | 4.8% | 0.5% |
| A / normal | 4428 | 0.25 | 0.76 | 1.89 | 22.2% | 5.2% | 0.9% |
| A / earnings | 54 | 0.89 | 1.92 | 4.28 | 81.5% | 42.6% | 9.3% |
| B / normal | 13187 | 0.21 | 0.63 | 1.45 | 16.6% | 3.1% | 0.4% |
| B / earnings | 190 | 1.44 | 3.99 | 6.88 | 82.1% | 62.6% | 38.9% |

## 4. Worked examples (dollar prices from the Friday 2026-12-04 closing quotes; returns = real-bar group medians, after costs)
**Example 1 — NVDA (B-list), expecting a move tomorrow.** NVDA closed at $138.81. Its typical daily range (60-day median ATR) is 3.4%,
but the last 14 days averaged 8.7%, so options are expensive right now (IV ≈ 75%).
The 7-day (12-11) $141 call (0.47Δ) was $4.92 mid = **$492 per contract** (round-trip cost in this model ≈ 4-7% of premium).

| What happens | Return (B-list, 7 DTE, 0.50Δ) | In dollars |
|---|---|---|
| +2% (≈ 0.6 ATR) on day 1, sold day 1 | +18% | +$89 |
| +2% that arrives on day 2 | +15% | +$74 |
| +2% that arrives on day 3 | +8% | +$39 |
| +4% (≈ 1 ATR) on day 1, day 2 or day 3 | +62% each | +$305 |
| No move, sold day 1 / day 2 / day 3 | −12% / −20% / −31% | −$59 / −$98 / −$153 |
| 1 ATR the wrong way by day 3 | −78% | −$384 |

A 2% NVDA move is small next to its normal range: it barely beats decay after day 2. Compare the 3-day (Monday 12-07) option: a 4% move pays
+90-100% but no move by day 3 costs −44% (it is an expiry-day option by then). The 14-day monthly (12-18 $140 call, $7.22 = $722) pays only +28-32% for 4%.

**Example 2 — SPY, expecting ≈ 1% (≈ 1 ATR) within 3 days.** SPY closed at $728.08.

| Expiry (0.50Δ call, 12-04 mid) | Move on day 1 | Slips to day 2 | Slips to day 3 | No move, held to day 3 | 1 ATR wrong way, day 3 | Hit rate needed* |
|---|---|---|---|---|---|---|
| 5 DTE (12-09 $729, $544) | +83% (+$452) | +90% | +87% | −49% (−$267) | −94% | 36% |
| 7 DTE | +73% | +71% | +70% | −29% | −79% | 29% |
| 14 DTE (12-18 $730, $917) | +46% (+$422) | +50% | +46% | −17% (−$156) | −57% | 27% |
| 30 DTE | +28% | +29% | +27% | −10% | −38% | 27% |
| 45 DTE (01-15 $730, $1,614) | +22% (+$355) | +22% | +27% | −8% (−$129) | −31% | 23% |

\*how often the move must come for break-even if the alternative is no move (day-3 window).
For "within 3 days" the 14-30 DTE options are the sweet zone: nearly the same hit rate as 45 DTE with roughly twice the punch, and less than
half the 5 DTE option's no-move loss.

## 5. Model cross-check (labelled "model": Black-Scholes, never mixed with the real-bar numbers above)
- Grid model (each name's 12-04 ATM IV term structure, 60-day typical ATR, Monday 10:00 entry, same costs): 5,076 cells; 2,266 overlap real cells
  with n ≥ 30. Real minus model: median −4.3 points of premium (median absolute gap 6.9 points). The model is a bit optimistic, mostly
  in no-move / wrong-way and big-move stock cells (B-list +2/+3 ATR: real 13-16 points below the model).
- Row-wise check (each real exit re-priced by Black-Scholes at its own entry IV, 1,160,874 real exits): median gap +0.2 points (absolute 4.0).
  So "constant IV" reproduces real exits well; the grid gap comes from today's IV / ATR levels, not from the option maths.
- Model cells are in `out/cells_model.csv` and in the chooser cube as `model` (used where real n < 15). Friday-entry model variant included.

## 6. Earnings windows (excluded from everything above; n small)
Holding through an earnings reaction day cuts the payoff of the same move roughly in half or worse (IV crush). B-list, 0.50Δ, 1 night,
+1 ATR move: 7 DTE +33% (vs +62% normal), 14 DTE +1% (vs +30%), 30 DTE +2% (vs +15%); n = 11-14 each. `out/earnings_windows_real.csv`.
The earnings calendar ends 2026-11-09, so later reports are untagged.

## 7. Charts and the chooser
`research/options_hold_1206/charts.json` (plain arrays, labels, units):
- (a) `a_heatmaps`: group × delta × {+1 ATR, +2 ATR, no move}: rows = window H, columns = expiry, values = after-cost median return (and n);
- (b) `b_decay_lines`: decay with no move vs expiry, one line per window;
- (c) `c_breakeven_lines`: break-even move (ATR) vs expiry, one line per window;
- (d) `d_sweet_spot`: pre-registered sweet spot / longest (70/80/90%) and the decay-first + hit-rate views;
- (e) `e_day1_vs_slipped`: move on day 1 vs slipped to day 2-5, plus the no-move lines, by expiry;
- (f) `f_overnight_gap`: overnight loss on a bad gap by expiry + the gap distribution;
- `chooser.cube["<group>|<delta>|<H>|<move>"]`: for one window and move size, every expiry's median / mean / tight / monthly-cost return,
  efficiency, model value, decay, break-even (ATR and %), round-trip cost, leverage, n, real-exit share and source (real / real-thin / model).

## 8. Data limits
- **No historical bid/ask** (Alpaca quotes 404). Prices are 1-minute trade VWAPs (mid proxy). Costs come from ONE Friday closing-quote snapshot
  (12-04), which is wider than midday quotes; for 0-2 DTE the 3-7 DTE spread is used (a Friday-close snapshot has no live 1-2 DTE contracts).
- **Single-stock far weeklies:** the 12-04 snapshot quoted non-standard weeklies beyond ~2 weeks at 10-20% wide (e.g. A-list 0.50Δ 8-14 DTE weekly
  6.4% vs monthly 1.7%), which is what makes 14+ DTE stock cells look poor in the pre-registered (pooled) cost model. With standard-monthly
  costs (`ret_monthly`) 14-60 DTE stock options gain 2-13 points on a +1 ATR move, yet the stock hit-rate view still prefers 3-10 DTE for
  0-3 nights (4 nights: A-list 14 DTE, B-list a 21-30 DTE tie). Treat stock answers beyond 14 DTE as "use the monthly, and check the live spread".
- **Expiry cells:** each cell uses the nearest listed expiry in [T, next T). Friday-only weekly stocks fill 0-3 DTE cells only on some weekdays
  (so those cells mix in a weekday effect); 5 DTE is thin for A-list names (n < 30 in most windows).
- **Exit fallbacks:** 14.5% of exits are Black-Scholes at the entry IV (up to 22% at 30 DTE). Real-exit-only medians are in `cells_real.csv`
  (`med_real_only`); the row-wise check shows the fallback is close to real prices on average.
- **Exit time:** the bar nearest 15:55 within 14:30-15:59 (amendment A1); the move is measured to the stock at that same minute.
- **Regime:** 2024-01..10 and 2025-03..2026-11 only; 33 names (SPCX, SKHY, SNDK, NBIS, IBIT list part-way through). Group medians, not per-name.
- **Move buckets are realised moves**: the tables say what happens IF a move of that size comes; they say nothing about how often it comes.
- **Engine:** option-bar repricer in `code/f1_fetch.py` (OPRA bars) + `code/g1_score.py`; Black-Scholes only as the labelled model. No new stock simulator.

## Files
`PREREG.md` · `code/` (`f1_fetch.py` fetch, `g1_score.py` real cells, `m1_model.py` model, `spreads.py` cost model, `make_charts.py`) ·
`out/` (`cells_real.csv`, `summary_real.csv`, `sweet_spot_real.csv`, `decision_views.csv`, `holdout_real.csv`, `cells_timing.csv`,
`nomove_weekend.csv`, `overnight_gap_loss_real.csv`, `gap_distribution.json`, `earnings_windows_real.csv`, `cells_model.csv`,
`model_vs_real_agreement.csv`, `rowwise_constIV_vs_real.csv`, `spread_by_group_type_dte_delta.csv`, `meta_*.json`) · `charts.json`.
The 170 MB row file (`long_rows.parquet`) is not committed; `g1_score.py` rebuilds it from the fetched parts.

*Educational only — not financial advice.*
