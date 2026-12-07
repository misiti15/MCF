import json
O="/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/skeptic/out/"
X=json.load(open(O+"size_X.json")); T2=json.load(open(O+"size_T2.json")); F=json.load(open(O+"fcheck.json"))
def rc(cid):
    x=X[cid+"|X"]; t=T2[cid+"|T2"]
    keep=lambda v:{k:v.get(k) for k in ("n","days","hit","base","lift","z_daymatched","z_day_vs_slotbase","upfirst","dnfirst","t05_fresh_hit","t05_fresh_base","rodrng_over_morning_rng","base_rodrng_over_morning_rng","straddle_2dte_k1","straddle_2dte_k1.5","straddle_2dte_k2","straddle_7dte_k1","straddle_7dte_k1.5","mean_rodrng_atr","base_rodrng_atr","sub") if v.get(k) is not None}
    return {"X_2426":keep(x),"T2":keep(t)}
STALE=("Stale-yardstick test: with the touch threshold set to 0.5 x max(ATR14, today's range so far) instead of 0.5 x ATR14, ")
OPT=("Straddle view re-run with the cube curve and implied vol scaled k x (k=1 is the lane's assumption): k=1.5 and k=2 shown; busy names carry elevated IV that day, so k=1 is optimistic.")
V=[]
def add(lane,cid,verdict,reasons,recomp=None,src=None):
    V.append({"lane":lane,"id":cid,"verdict":verdict,"reasons":reasons,"recomputed":recomp,"recompute_source":src})
own="independent snapshots from raw 1-min bars (skeptic build.py; own ATR14/adv20/rvol; ETFs and half days dropped)"
A=[("SIZE:F22_F03_1_9+rvol","SIZE:F22_F03_1_9+rvol"),("SIZE:F02_1100_-9_-1","SIZE:F02_1100_-9_-1"),("SIZE:F20_1100_ext_dn","SIZE:F20_1100_ext_dn"),("SIZE:F12_1030_rv3_up","SIZE:F12_1030_rv3_up")]
extra={"SIZE:F22_F03_1_9+rvol":"Fresh-yardstick lift shrinks to +5 pts on X (0.545 vs 0.498) and +8 on T2. Weaker than the plain single control 'range so far >= 1.5 ATR' (X 92.8%). The trigger is a one-sided UP move (+1..+9 ATR); the plain text says 'moved', not 'up'.",
 "SIZE:F02_1100_-9_-1":"Fresh-yardstick lift is NEGATIVE (X 0.294 vs 0.309, T2 0.295 vs 0.339): the whole 81% comes from measuring a shock-hour stock with a pre-shock ATR. X_LIVE 76%.",
 "SIZE:F20_1100_ext_dn":"Fresh-yardstick lift +9 pts X, +5 T2. Hit decays inside X: X_FIT 86% -> X_CHECK 76% -> X_LIVE 76%. 12% of X events fall on one day.",
 "SIZE:F12_1030_rv3_up":"Confirms the lane's own note: up-first 0.42 vs down-first 0.37 (base 0.21/0.21), so the harness 'RELIABLE' on up-first touch is a size effect, not direction. Fresh-yardstick lift +10 pts X / +13 T2: the most robust of the A claims."}
for cid,k in A:
    add("A_intraday",cid,"WEAKENED",["Hit rate replicated from raw bars (no lookahead; locked block filtered in the read; 2024-26 and T2 agree).",
        STALE+"most of the lift disappears: "+extra[cid],
        "The intraday range mean-reverts: rest-of-day range / morning range is far BELOW the base ratio, so the 'about 2x normal afternoon' is relative to a stale 14-day ATR, not to what the market already knows that morning.",
        "Mechanism written after the data: lane A pre-registered DIRECTION / first-touch outcomes only (PREREG line 15 'size patterns belong to other lanes'). The touch-either SIZE reading is a post-hoc diagnostic (diag_touch.py). Volatility clustering is a well-known effect, not a new finding.",
        "Stock payoff 0 by construction (no direction). "+OPT+" Straddle edge is about +3% of premium at k=1.5 and negative at k=2.",
        "Survivorship: the 2024-26 universe is today's ~1,200-name lab list (delisted names missing); minor for a range outcome."],rc(k),own)
for cid,ver,why in [("D23_spyrng_hi_stk_wider","CONFIRMED","Day-level trigger, so the honest unit is days (X 152 trigger days, T2 93). Day-clustered t 4.2 on both. Small effect: mean rest-of-day range 0.82 vs 0.75 ATR on X (+0.07; the claim says +0.12). Day-matched z is ~0 by construction (whole-day trigger); the lane correctly used slot-base t."),
                   ("D23_spyrng_lo_stk_narrower","CONFIRMED","X 158 trigger days, t 4.9; T2 174 days, t 4.1. Median range 0.62 vs 0.66 ATR: real but small. Useful only as 'do not buy premium on quiet mornings'."),
                   ("D23_disp_hi_stk_wider","WEAKENED","Replicated (X hit 0.562 vs 0.476, t 5.7 over 149 days; T2 0.612 vs 0.509, t 6.5 over 118 days). But dispersion of 10:00 moves is mostly 'many stocks had big mornings', the stock-level size control (lane's own caveat). Nothing shows it adds to the stock's own range-so-far. Mean range +0.07 ATR.")]:
    add("D_context",cid,ver,[why,"No option P/L. Known volatility-clustering effect."],rc(cid),own)
fneg=("Size, not direction: P(+1R first | either side touched) equals the setup's own base in every window (lane F dir1R verdict NOISE; win verdict NOISE). -1R-first rises too. As a 'signal likelihood' it predicts nothing about winning.")
def fr(key):
    return {w:F.get(f"{key}|{w}") for w in ("T3","T2","X","LIVE")} if key else None
Fpos=[("all|rng_atr|D10|hit1R","rng_atr_D10"),("all|rvol|D10|hit1R","rvol_D10"),("all|mom30_a|D1|hit1R","mom30_a_D1"),("all|vwap_a|D1|hit1R",None),("all|day_a|D1|hit1R",None),("all|gap_a|D10|hit1R",None),("all|k|30-60|hit1R",None),("L1|all|rvol|Q5&all|mom30_a|Q1|hit1R",None),("M|M1-logistic|top10|hit1R",None),("M|M2-gbm|top10|hit1R",None)]
for cid,k in Fpos:
    add("F_signal",cid,"REFUTED",[fneg,"The hit1R lift comes from fewer 'neither' outcomes (more travel), and X is the only window with +1R-first > -1R-first. T3 has -1R first ABOVE +1R first: a 2024-26 bull-tape artifact.",
        "Payoff after LR8 is negative on T3, T2 and LIVE. X is ~0 and negative without its best day (2025-04 tariff swings).",
        "Feature check: rng_atr spot-checked against raw bars on 4 events; it equals the range of bars before the entry minute (no lookahead). The model claims (M1/M2) use the same size features; GBM T3 is in-sample (T3 dir 0.65 -> T2 0.51)."],fr(k),"lane F per-signal files sig_*.parquet re-aggregated with own code (signals from the bench engine; not re-simulated)")
for cid,k,why in [("all|rng_atr|D1|hit1R","rng_atr_D1","Mechanical: quiet names travel less, so both +1R and -1R first fall. Direction share = base."),
                  ("all|rvol|D1|hit1R",None,"Mechanical: sleepy names travel less. Direction share = base."),
                  ("L1|all|k|240+&all|rng_atr|Q1|hit1R",None,"Mechanical: little time and range left. A true but trivial restatement; it says nothing about the signal's quality."),
                  ("all|atrp|D10|hit1R","atrp_D10","The 'final R better in all four windows' part does not hold up. T2 within-setup lift is only +0.010, with 19 setups improving vs 22 worse. Absolute R is negative on T3, T2 and LIVE. Just outside the harness universe (ATR > 25% of price) the T2 tail averages about -0.42R per trade (skeptic re-aggregation, n 5,009 with no universe filter), so a high-ATR preference is fragile.")]:
    add("F_signal",cid,"WEAKENED",[why,"Fewer-touch effect replicated in the lane's per-signal files; no payoff edge; options lose."],fr(k),"lane F sig_*.parquet re-aggregated")
add("layers","L4|count=4+|hit1R","REFUTED",["T3: -1R first 0.526 vs +1R first 0.401 (the direction share is 43%, worse than a coin flip). T2 is 53%, X 63%, LIVE 44% (z 0.68). The +1R-first lift is a size effect plus a 2024-26 tape effect.",
    "Win verdict NOISE in every window. Final R is negative on T3, T2 and LIVE.","Report only (STOP2)."],None,"layers library first_touch block")
for cid,k,why in [("L1_busy|count=4+|t05","L1_busy|count=4+|t05","Replicated: X 90.3% (n 7,193, 378 days), T2 91.8%. But the single reading 'range so far >= 1.5 ATR' alone gives 92.8% (n 5,338): layering adds nothing over one reading, and the ladder is mostly that one reading. Fresh-yardstick 65.7% vs 49.8%. X_CHECK 87%."),
                  ("L1_busy|GAPBIG+RNGWIDE+SPYRNG_HI|t05","L1_busy|GAPBIG+RNGWIDE+SPYRNG_HI|t05","Replicated: X 97.3% (n 1,218 over 141 days), T2 98.1% (n 263 over 73 days). It is a subset of RNGWIDE (92.8%): +4.5 pts. Fresh-yardstick 60.9% vs 49.8%. Clustered on busy-SPY days."),
                  ("L1_busy|RVOL15+GAPBIG+RNGWIDE|t05","L1_busy|RVOL15+GAPBIG+RNGWIDE|t05","Replicated: X 96.4% (n 2,701), T2 96.8%. Subset of RNGWIDE: +3.6 pts. Fresh-yardstick 57.8% vs 49.8%."),
                  ("L1b_busy11|SHOCKHR+EXT+RVOL15|t05","L1b_busy11|SHOCKHR+EXT+RVOL15|t05","Replicated: X 90.5% (n 666), T2 93.7% (n 207). The fresh-yardstick lift is NEGATIVE (27.2% vs 30.9%): fully a stale-ATR effect. X_LIVE 83%.")]:
    add("layers",cid,"WEAKENED",[why,"The hit rate is real, but it is volatility clustering measured with a stale 14-day ATR. The afternoon range relative to the morning range is BELOW normal (mean reversion).",
        "No stock payoff. "+OPT+" The best triples keep about +9% of premium at k=1.5 and ~0 at k=2. The high-confidence label applies to the touch statistic only, never to a trade.",
        "Thresholds were taken from lanes A and D T3 results (fine), but the layers PREREG was written after lane A's size diagnostics."],rc(k),own)
add("layers","L1_logit|top10|t05","WEAKENED",["Not re-fit independently (no time). Its top decile (75.4%) is far below the single reading RNGWIDE (92.8%). Same stale-ATR and IV-repricing caveats. Ordering of deciles is plausible."],None,"not re-run")
add("layers","L1_quiet|SPYRNG_LO+RNGQUIET+RVOLLO|t10","CONFIRMED",["Replicated: X 96.1% vs 89.1% (n 20,959 over 158 days, t 15), T2 95.3% vs 89.1%; stable across X_FIT/CHECK/LIVE (96.5/95.4/97.8).",
    "Small lift on a high base (+7 pts). Useful as 'do not buy premium'. Selling premium was not modelled and would need IV data. A known effect."],rc("L1_quiet|SPYRNG_LO+RNGQUIET+RVOLLO|t10"),own)
J={"lane":"skeptic","date":"2026-12-07","disclaimer":"Educational only - not financial advice. 2-year-backtest-type history numbers (bench replay / 1-min history); LIVE = paper journals, kept separate.",
   "method":"SIZE claims re-computed from raw 1-minute bars with own code (code/build.py + code/analyze.py); signal claims re-aggregated from lane F per-signal files with own code (code/fcheck.py). Locked block filtered in every parquet read and asserted absent. Skeptic configs tried: 17 conditions x 2 windows, plus 5 F cells x 4 windows.",
   "global_findings":["No lookahead found: snapshots use bars that start before t and ATR through yesterday; F features spot-checked against raw bars.",
     "Every surviving pattern is SIZE (volatility clustering), not direction. Every direction / signal-likelihood claim reduces to 'more travel either way'.",
     "Stale-yardstick: measured against max(ATR14, today's range), the 80-97% touch rates fall to 27-66% (base ~31-50%).",
     "Option straddle gains rely on IV NOT repricing. At 1.5x IV they mostly fall to ~0-9% of premium; at 2x they are ~0 or negative.",
     "Single control 'range so far >= 1.5 ATR' = 92.8% on 2024-26 (n 5,338): the layered stacks add <= 4.5 pts over it."],
   "counts":{"CONFIRMED":sum(v["verdict"]=="CONFIRMED" for v in V),"WEAKENED":sum(v["verdict"]=="WEAKENED" for v in V),"REFUTED":sum(v["verdict"]=="REFUTED" for v in V)},
   "verdicts":V,"control_rng_atr_ge_1.5":rc("CTRL_rng_atr>=1.5")}
json.dump(J,open("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/wt_skeptic/research/swarm_1207/skeptic/verdicts.json","w"),indent=1,default=float)
print(len(V),J["counts"])
