Educational only — not financial advice.

# BLR-1222 triage of research/backlog.jsonl (1,301 lines, read-only)

Full per-line list: `inventory_final.csv` (line, id, status, source, ever scored, configs tried, bucket, reason; `bucket_auto` = the automatic pass, `[hand]` = hand override). Rules: PREREG.md section 1.

| bucket | lines | meaning |
|---|---|---|
| TESTED | 916 | already failed (or was refuted in) a recorded pre-registered test: skipped |
| GUARD | 115 | on the rule-26 guardrail list: flagged for the owner, not scored |
| ACTIVE | 103 | live / testing / finalist / later stage: not parked or untested |
| NOT-SETUP | 61 | book / account mechanics, reviews, policies, infrastructure, filters with no entry |
| DESIGN | 41 | parameter work on an existing live setup (Workbench domain) |
| SCORE | 30 | scored here (30 ideas, 282 configurations) |
| DATA | 21 | needs data the 2-year screen lacks (news, calendars, pre-market, options, sectors...) |
| NON-INTRA | 7 | swing / long-term / crypto: not an intraday entry |
| ENGINE | 4 | needs entries outside the E2 frames (before 09:50 or after 15:00) or a book replay |
| LOSER-COPY | 3 | copy / rework of a parent with >= 100 live trades and live avg R <= 0 |

Status counts in the file: parked 545, rework 320, idea 300, testing 38, lane-candidate 26, holdout_failed 23, finalist 14, probation 14, retired 6, live 5, failed_locked 4, forward_wait 4, holdout_passed 1, proposed 1.

## Guardrail flags (rule 26: not scored; owner can override)

Prior evidence per class (RESEARCH_RULES 26): structural / cross-setup caps cost L3-gap-slope-fromopen-FD −2.8 to −31.6R (research/crunch/w7_primaryday/RESULTS.md); live per-setup filters from short samples 0 of 31 passed, 8 of 31 hurt (−58.2R; research/crunch/w4_conditions/RESULTS.md); earlier exits on gap-down short fades −0.025 to −0.030R per trade (research/crunch/w5_workbench/RESULTS.md); top-5 execution tunes / Guild / Reddit Part B ~0 passes from ~480 ideas (rule 26 text); day-type gates: ix-gate 0/912, regime1009 0/1,052, REGSW 0/74 (backlog notes).

| line | id | status | class |
|---|---|---|---|
| 22 | one-per-underlying | idea | trade / entry / stacking cap |
| 31 | window-open-cluster | idea | trade / entry / stacking cap |
| 123 | loop-1008-exhaustion-cluster | idea | trade / entry / stacking cap |
| 124 | loop-1008-multisetup-consensus | idea | sizing tilt |
| 164 | bdi-tod-ns2-lineage-skip-1305-1400 | idea | gate on a proven setup lineage (RW6 / NS2) |
| 168 | bdi-reddit-rdt-rrs-fullday | idea | day-type / day-class / index gate |
| 170 | bdi-reddit-gap-go-hod-fullday | idea | earlier exit on gap-down short fades |
| 210 | bdi-rg-vol-regime-sizing | idea | sizing tilt |
| 211 | bdi-rg-beta-hedged | idea | hedge |
| 215 | loop-1009-spy30-against | idea | day-type / day-class / index gate |
| 231 | sw-w5-tape-orderflow | idea | latency / limit-entry / streaming |
| 237 | sw-w4-z4-orwidth-sitout | idea | sizing tilt |
| 240 | sw-w4-config-order-preemption | idea | sizing tilt |
| 254 | sw-w2-eod-hedged-line | idea | hedge |
| 271 | sat1010-new-pead-sleeve-rework | idea | trade / entry / stacking cap |
| 328 | ix-gate | idea | sizing tilt |
| 372 | nightly-1012-structural-exit-risk-normalize | idea | sizing tilt |
| 376 | bdi1012-signal-breadth-gate | idea | CWT12/CWT14 variant |
| 378 | nightly-1013-stack-clone-skip | idea | CWT12/CWT14 variant |
| 379 | nightly-1013-no-short-stacking | idea | trade / entry / stacking cap |
| 380 | nightly-1013-tight-target-progress-skip | idea | CWT12/CWT14 variant |
| 383 | bdi1013-splitgate-qqq-up-iwm-down | idea | day-type / day-class / index gate |
| 387 | nightly-1014-t2-cap50-review | idea | trade / entry / stacking cap |
| 391 | bdi1014-st2-wrong-side | idea | STOP2 (2): per-setup live filter from a short live sample |
| 403 | nightly-1015-l3-fromopen-refire-cap | idea | trade / entry / stacking cap |
| 418 | nightly-1016-trend-day-long-reversal-veto | idea | CWT12/CWT14 variant |
| 420 | bdi1016-dayclass-direction-gate | idea | day-type / day-class / index gate |
| 423 | bdi1016-dayclass-trade-with-trend | idea | CWT12/CWT14 variant |
| 424 | bdi1016-dayclass-late-decision | idea | day-type / day-class / index gate |
| 425 | bdi1016-cwt14pdh-reentry-after-stop | idea | CWT12/CWT14 variant |
| 426 | bdi1016-rw7-late-exit | idea | earlier exit on gap-down short fades |
| 441 | swarm1017-trend-against-skip-0.15 | idea | day-type / day-class / index gate |
| 442 | swarm1017-cwt14-trail1R-exit | idea | CWT12/CWT14 variant |
| 454 | swarm1017-cwt14-retire-review | idea | CWT12/CWT14 variant |
| 480 | swarm1017-cwt14x-pdl-p05-lowvol-brdlo-fo1-long | idea | CWT12/CWT14 variant |
| 481 | swarm1017-cwt14x-orl-p10-gapup-heatlo-long | idea | CWT12/CWT14 variant |
| 493 | swarm1017-orh-reclaim-continuation-long | idea | day-type / day-class / index gate |
| 494 | swarm1017-midshort-daygate-trendcont | idea | day-type / day-class / index gate |
| 495 | swarm1017-gates-concentration | idea | trade / entry / stacking cap |
| 519 | tf1019-t2-cwt14-or-level-definition | idea | CWT12/CWT14 variant |
| 525 | tf1019-arena-grid-housekeeping | idea | sizing tilt |
| 530 | gb-1019-cut-1100-fd | idea | day-type / day-class / index gate |
| 566 | nightly-1021-scaleout-cap-allocation | idea | CWT12/CWT14 variant |
| 568 | bdi1021-cwt12k6-breakeven | idea | CWT12/CWT14 variant |
| 590 | nightly-1022-setup-stop-latch | idea | trade / entry / stacking cap |
| 654 | nightly-1026-country-gap-basket-cap | idea | trade / entry / stacking cap |
| 685 | bdi1027-spread-bps-skip-replay | idea | trade / entry / stacking cap |
| 686 | bdi1027-graveyard-cap-replay | idea | day-type / day-class / index gate |
| 711 | nightly-1028-ns3-family-one-bet | idea | trade / entry / stacking cap |
| 712 | bdi1028-t2-pdl-trio-twin-group | idea | CWT12/CWT14 variant |
| 713 | bdi1028-gen-new-setup-first-poll-cap | idea | trade / entry / stacking cap |
| 714 | bdi1028-primary-stp-sizing-audit | idea | sizing tilt |
| 738 | regime1029-preopen-vol-regime | idea | day-type / day-class / index gate |
| 775 | audit-1102-guardrail-saved-net | idea | sizing tilt |
| 776 | shadow-1102-constant-size-track | idea | sizing tilt |
| 778 | nightly-1102-l3-inverse-etf-skip | idea | sizing tilt |
| 780 | mh-1102-group-laggard-hedged | idea | hedge |
| 781 | bdi-1102-underlying-exposure-cap | idea | trade / entry / stacking cap |
| 807 | regime1102-fade-1000-forward | idea | day-type on/off switch |
| 808 | livelab-1102-live-first-lane | idea | sizing tilt |
| 843 | swing1103-L4-net-beta-cap | idea | trade / entry / stacking cap |
| 844 | swing1103-L5-early-latch-whatif | idea | trade / entry / stacking cap |
| 845 | nightly-1103-brake1-morning-trigger | idea | trade / entry / stacking cap |
| 875 | top20-1103-half-size-against-tape | idea | day-type / day-class / index gate |
| 880 | nightly-1104-spy-gate-spike-exhaustion | idea | day-type / day-class / index gate |
| 881 | nightly-1104-pdl-longs-smallcap-rotation | idea | CWT12/CWT14 variant |
| 917 | burst1-equal-dollar-risk | idea | sizing tilt |
| 918 | nightly-1105-uni1-pool-by-daytype | idea | CWT12/CWT14 variant |
| 919 | nightly-1105-restart-catchup-entries | idea | sizing tilt |
| 945 | xa-1105-turbulence-sensor | idea | day-type / day-class / index gate |
| 946 | xa-1105-resid-vol-sizing | idea | sizing tilt |
| 949 | xa-1105-swing-garch-stop-cooldown | idea | trade / entry / stacking cap |
| 952 | nightly-1106-etp-component-stack | idea | trade / entry / stacking cap |
| 953 | nightly-1106-halt-scope-latched-only | idea | sizing tilt |
| 985 | sat1107-index-first-open-two-sided | idea | day-type switch (side picked from the index at the open) |
| 987 | nightly-1109-mf-short-upconfirmed-gate | idea | day-type / day-class / index gate |
| 988 | nightly-1109-gen-index-gated-short-trend-day | idea | day-type / day-class / index gate |
| 990 | ecg2-1109-strong-up-gate | idea | day-type / day-class / index gate |
| 1019 | top20-1109-compass-unconfirmed-halfsize | idea | day-type / day-class / index gate |
| 1022 | reddit-1109-chop-day-inside-pdr-lowvol-filter | idea | day-type / day-class / index gate |
| 1041 | nightly-1110-midday-flip-open-book-exit | idea | day-type / day-class / index gate |
| 1047 | mfx2-1110-flip-magnitude | idea | day-type / day-class / index gate |
| 1078 | top20-1110-CWT09-vwaploss-g5-skip-price-lt20 | idea | gate on a proven setup (CWT09 is a top-10 bench setup) |
| 1088 | bdi-1112-l3-fromopen-cap-overflow | idea | day-type / day-class / index gate |
| 1089 | nightly-1117-etp-twin-groups | idea | sizing tilt |
| 1093 | scout-1119-sector-corr-acceleration-gate | idea | day-type / day-class / index gate |
| 1099 | gb-1119-exposure-brake-control | idea | trade / entry / stacking cap |
| 1105 | beg-1120-gapgo-spydown-block | idea | day-type / day-class / index gate |
| 1113 | scout-1120-spy-intraday-asymmetry-day-gate | idea | day-type / day-class / index gate |
| 1120 | mh-1121-spread-skip-execution | idea | latency / limit-entry / streaming |
| 1137 | nightly-1123-index-gap-residual-gap | idea | sizing tilt |
| 1144 | scout-1124-mr-long-family-momentum-gate | idea | day-type / family on-off gate |
| 1187 | scout-1125-ongate2-follow-overnight-drift | idea | day-type / day-class / index gate |
| 1190 | qqqopen-1127-idx3-size-haircut | idea | sizing tilt |
| 1192 | nightly-1127-halfday-hold-to-close | idea | sizing tilt |
| 1196 | scout-1127-midrev1-15min-idio-reversal-long | idea | trade / entry / stacking cap |
| 1210 | mh-1128-brake-queue-k6-priority | idea | trade / entry / stacking cap |
| 1217 | nightly-1130-latch-burst-one-loss | idea | CWT12/CWT14 variant |
| 1220 | scout-1130-ipo1-new-listing-orb-long | idea | sizing tilt |
| 1221 | nightly-1201-burst-brake-index-turn | idea | sizing tilt |
| 1224 | scout-1201-taxloss1-december-ytd-loser-long | idea | trade / entry / stacking cap |
| 1228 | nightly-1202-gapdn-short-no-progress-exit | idea | day-type / day-class / index gate |
| 1232 | nightly-1203-debut-lot-cap | idea | trade / entry / stacking cap |
| 1233 | scout-1203-wash1-persistent-selling-washout-long-gate | idea | day-type / day-class / index gate |
| 1234 | nightly-1204-two-sided-symbol-whipsaw-cooldown | idea | trade / entry / stacking cap |
| 1235 | scout-1204-newsy1-earnings-month-long-gate | idea | day-type / day-class / index gate |
| 1247 | ov06-1208-0950-size-flags-watchlist | idea | sizing tilt |
| 1250 | scout-1208-mac10f-macro-release-fade | idea | day-type / day-class / index gate |
| 1274 | nightly-1210-spyup-gate-0950-fade | idea | day-type / day-class / index gate |
| 1275 | nightly-1210-hold-exit-trend-day-share | idea | day-type / day-class / index gate |
| 1280 | nightly-1214-upgate-below-0950-anchor | idea | day-type / day-class / index gate |
| 1282 | nightly-1215-open-r-latch-concurrent-burst | idea | trade / entry / stacking cap |
| 1285 | compass2-1216-anchor950-forward-shadow | idea | day-type / day-class / index gate |
| 1287 | tod-midday-weakness-per-setup | idea | STOP2 (2): per-setup live filter from short samples |

Plus 1 parked / rework GUARD rows without a recorded score (listed in inventory_final.csv).

## DATA

| line | id | status | reason |
|---|---|---|---|
| 21 | reddit-baseline-links | idea | needs data not on the 2-year screen (r/ai_trading) |
| 26 | news-catalyst | idea | needs data not on the 2-year screen (news) |
| 27 | sector-rs | idea | needs data not on the 2-year screen (sector-ETF relative) |
| 28 | shadow-0930 | idea | needs data not on the 2-year screen (shadow signals) |
| 29 | marcoflow-mining | idea | needs data not on the 2-year screen (MarcoFlow history) |
| 70 | orb-news-guard | idea | needs data not on the 2-year screen (news) |
| 118 | bdi-vid-1min-entries | idea | needs data not on the 2-year screen (1-min candles) |
| 119 | bdi-vid-earnings-avwap | idea | needs data not on the 2-year screen (earnings) |
| 121 | bdi-vid-footprint | idea | needs data not on the 2-year screen (footprint) |
| 129 | bdi-1008-material-news-filter | idea | needs data not on the 2-year screen (news) |
| 171 | bdi-reddit-premarket-levels | idea | needs data not on the 2-year screen (premarket) |
| 224 | sw-w5-vix-regime | idea | needs data not on the 2-year screen (VIX9D) |
| 914 | mh-1104-group-gapup-fade-open | idea | needs data not on the 2-year screen (same-industry) |
| 981 | reddit-1106-dataday-wait-or-settle | idea | needs data not on the 2-year screen (macro) |
| 1188 | scout-1126-spx-add-flow-long | idea | needs data not on the 2-year screen (IDXADD) |
| 1189 | scout-1126-insider-cluster-buy-long | idea | needs data not on the 2-year screen (insider) |
| 1225 | scout-1201-night1-nasdaq-night-session-inplay | idea | needs data not on the 2-year screen (night-session) |
| 1231 | scout-1202-earnah1-afterhours-share-extension-long | idea | needs data not on the 2-year screen (earnings) |
| 1238 | scout-1205-premkt-rvol-inplay-950 | idea | needs data not on the 2-year screen (premkt) |
| 1246 | scout-1207-gap23-night-session-gap-basis | idea | needs data not on the 2-year screen (night-session) |
| 1295 | scout-1219-idxadd-post-effective-fade-short | idea | needs data not on the 2-year screen (idxadd) |

## ENGINE

| line | id | status | reason |
|---|---|---|---|
| 745 | mh-1029-open-drive-window | idea | 09:35-09:45 entries: before the 09:50 frames and against the owner's 'never enter at 9:30' anchor (2026-11-14) [hand] |
| 1090 | guild-1117-lasthalfhour-continuation | idea | 15:30-15:55 entries are outside the E2 frames (end 15:00); pre-registered as forward-only Shadow [hand] |
| 1183 | nightly-1125-squeeze-stopcluster-flip-long | idea | trigger depends on the live family's stop cluster (needs a book replay, not a frame mask) [hand] |
| 1226 | scout-1201-uncmom1-open-volume-share-late-momentum-long | idea | 15:25 entry is outside the E2 frames (end 15:00) [hand] |

## DESIGN

| line | id | status | reason |
|---|---|---|---|
| 407 | bdi1015-idxdip-late-low-trigger | idea | rework of the live IDX dip-bounce lineage (1,214 configs) [hand] |
| 1094 | papers-1119-rsi-session-boundary | idea | fix to existing setups = new copies (Workbench domain) [hand] |
| 1095 | papers-1119-fade-intraday-component | idea | family remedy for existing fade setups (Workbench domain) [hand] |
| 1145 | rot3-1125-design-LD4-st4-breadthup-t1s05-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1146 | rot3-1125-design-GEN-261021-08-RSI2le0-Ret15mATRge0p16-ATRdge3p6-LUNCH-QQQgt0p6-holdtr-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1147 | rot3-1125-design-CWT04-backside-lh-a25-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1148 | rot3-1125-design-GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1149 | rot3-1125-design-CWT04-backside-vwaptest-a25-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1150 | rot3-1125-design-GEN-261023-01-VWAPxUp-VWAPatrge0p33-LAM-SPYgt0p5-t05s05-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1151 | rot3-1125-design-IDX3-spy075-0955-3x-trail | idea | parameter design of an existing live setup (Workbench domain) |
| 1152 | rot3-1125-design-IDX2-spy075-0945-3x-trail | idea | parameter design of an existing live setup (Workbench domain) |
| 1153 | rot3-1125-design-IDX5-spy050-0945-3x-trail | idea | parameter design of an existing live setup (Workbench domain) |
| 1154 | rot3-1125-design-GEN-261029-10-RSIslopege19-Ret5mlem0p21-EMAdiffge0p29-OPEN-BRvwgt0p5-t1s1-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1155 | rot3-1125-design-IDX1-qqq100-0955-TQQQ-trail | idea | parameter design of an existing live setup (Workbench domain) |
| 1156 | rot3-1125-design-IDX1-qqq100-0955-TQQQ-hold | idea | parameter design of an existing live setup (Workbench domain) |
| 1157 | rot3-1125-design-LD8-spy-dip030-breadthturn-spxl-holdtr-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1158 | rot3-1125-design-LIQ-pdl-sweep-open15-vwap-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1159 | rot3-1125-design-GEN-POD1022-03-wt-bull-flag-bailout-S-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1160 | rot3-1125-design-GEN-261020-02-RSIslopelem19-BarRngATRge0p14-BuyPressge0p17-LATE-BRvwgt0p7-t05s1-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1161 | rot3-1125-design-GEN-261028-03-EMAdChgge0p15-VWAPxUp-Since950ATRlem0p43-LUNCH-SPYgt0p25-hold-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1162 | rot3-1125-design-LD5-st2-breadthup-t05s1-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1163 | rot3-1125-design-GEN-POD1022-02-breadth-thrust-index-etf-holdtr-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1164 | rot3-1125-design-LD6-spy-dip020atr-breadthturn-spxl-holdtr-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1165 | rot3-1125-design-LD3-st2-idxturn-t05s1-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1166 | rot3-1125-design-CWT04-backside-lh-a15-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1167 | rot3-1125-design-GEN-261021-03-RSI5le34-Ret15mATRge0p12-DayRngVsPrevge1p2-LUNCH-SPYltm0p25-t05s1-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1168 | rot3-1125-design-LD1-ns1-breadthup-t05s1-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1169 | rot3-1125-design-CWT04-backside-vwaptest-a15-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1170 | rot3-1125-design-LD7-ns1-idxturn-holdtr-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1171 | rot3-1125-design-NM-RWN4-ns2-spyup05-notfri-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1172 | rot3-1125-design-GEN-261029-09-RangeExpge1p6-Since950ATRlem0p43-OPEN-BRvwgt0p5-hold-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1173 | rot3-1125-design-GEN-261021-10-MACDhge0p079-VWAPbarslem7-OPEN-QQQup-t1s05-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1174 | rot3-1125-design-CWT05-flush-m075-v5-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1175 | rot3-1125-design-NM1-cwt09-g10-vwaploss-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1176 | rot3-1125-design-NM-AMS-N1-quiet-morning-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1177 | rot3-1125-design-GEN-261026-09-BBpctle0p3-SMA20slopege0p46-FromPCATRge0p45-LATE-BRvwgt0p6-t05s05-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1178 | rot3-1125-design-GEN-261020-04-MACDhge0p12-BullDiv-MID-SPYgt0p25-t05s1-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1179 | rot3-1125-design-GEN-261029-05-BearDiv-RSI14ge78-Compress6le0p091-AM-BRopgt0p5-t05s05-long | idea | parameter design of an existing live setup (Workbench domain) |
| 1180 | rot3-1125-design-RW6G1-ns2-up3-vwap2sd-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1181 | rot3-1125-design-GEN-261019-09-EMAdChgge0p15-Since950ATRge0p6-PM-SPYltm0p5-t05s1-short | idea | parameter design of an existing live setup (Workbench domain) |
| 1182 | rot3-1125-design-LD2-qqq-dip015-breadthturn-tqqq-t05s1-long | idea | parameter design of an existing live setup (Workbench domain) |

## LOSER-COPY

| line | id | status | reason |
|---|---|---|---|
| 34 | rw-vf1_rsis7_atr20 | retired | parent exhaustion_short: live n 158, avg R -0.053 |
| 373 | nightly-1012-hfl-big-swing-skip | idea | parent heat_fade_long: live n 307, avg R -0.227 |
| 374 | nightly-1012-mf5-never-worked | idea | parent MF5-flowsell-vwapup-rsi5hi: live n 203, avg R -0.069 |

## NON-INTRA

| line | id | status | reason |
|---|---|---|---|
| 267 | lh-etf-faber10-locked-control | parked | not an intraday entry (swing / long-term / crypto / sleeve) |
| 272 | sat1010-new-svr-avoid-rework | idea | not an intraday entry (swing / long-term / crypto / sleeve) |
| 527 | lt1019-top10-etf-3y-ma200-dipbuy | idea | not an intraday entry (swing / long-term / crypto / sleeve) |
| 569 | bdi1021-hfl-fd-hold-no-target | idea | not an intraday entry (swing / long-term / crypto / sleeve) |
| 948 | xa-1105-swing-value-momentum | idea | not an intraday entry (swing / long-term / crypto / sleeve) |
| 950 | xa-1105-swing-sentiment-overlay | idea | not an intraday entry (swing / long-term / crypto / sleeve) |
| 1216 | board-1201-crypto-daily-trend-filter | idea | not an intraday entry (swing / long-term / crypto / sleeve) |

