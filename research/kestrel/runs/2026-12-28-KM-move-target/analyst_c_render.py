"""Renders ANALYST_C.md from results/analyst_c.json (KM-01 analyst C; description only). Educational only - not financial advice."""
import json, os
R = os.path.dirname(os.path.abspath(__file__)) + '/'
o=json.load(open(R+'results/analyst_c.json'))
L=[]
w=L.append
def sh(v): 
    s=v['best_share']
    return 'n/a (total <= 0)' if s is None else ('>100%' if s>1 else f"{s*100:.0f}%")
def row(name,v,d=4):
    return f"| {name} | {v['n']:,} | {v['mean']:+.{d}f} | {v['median']:+.{d}f} | {v['day_t']:+.2f} | {v['wo_best']:+.{d}f} | {v['wo_top2']:+.{d}f} | {sh(v)} | {v['green_days']*100:.0f}% |"
H="| quantity | lots | mean per lot | median | day t | w/o best day | w/o top 2 days | best-day share | sessions > 0 |\n|---|---|---|---|---|---|---|---|---|"
names={'move30_atr':'move 30 min (ATR)','move60_atr':'move 60 min (ATR)','move30_r':'move 30 min (R units, no costs)','move60_r':'move 60 min (R units, no costs)','move30_atr_adj':'SPY-adjusted move 30 min (ATR)','move60_atr_adj':'SPY-adjusted move 60 min (ATR)','r_gross':'realised gross R (journal exit, no costs)','r':'realised R after LR8 costs','cost':'LR8 cost per lot (gross R - LR8 R)'}
def tab(key,cols):
    w(H)
    for c in cols: w(row(names[c],o['uncond'][key][c]))
    w('')
A=o['assoc']
w("""Educational only — not financial advice

# KM-01 analyst C — anatomy of move vs R (description of labels, 2026-12-28)

**What this is.** A description of the v1 labels and realised R on **Live** lots (paper fills; 47,822 lots, 306 setups,
57 sessions 2026-10-06..2026-12-24, all ten journals incl. Graveyard as data; OOS = the 36 sessions 2026-11-04..12-24,
34,811 lots). No model score is used, nothing is fitted, no configuration is added to the 11 registered ones.
**Nothing here is a setup, filter, exit or stop proposal**: every "what if the move had been kept" figure compares an
observed label with an observed R; no alternative exit is simulated (PREREG section 8; giveback_1119 FAIL; STOP2 (3)).
Tables beyond PREREG section 7's descriptive line are labelled description / post-hoc and decide nothing.

Script: `analyst_c.py` (this folder) -> `results/analyst_c.json` -> `analyst_c_render.py` -> this file. Input: scratch
`v1.parquet` (builder `research/kestrel/model/v1_build_dataset.py`). Conventions: day t = t of the per-session mean;
"w/o best day" drops the session with the largest total; best-day share only when the total is positive. Costs = LR8
(`r`). Move labels are the REPAIRED-basis columns (195 split lots repaired by the builder; sensitivity below). R-unit
moves have fat tails from tiny stops (range -97.7..+136.7R), so medians and a +/-3R clipped mean are shown next to raw
means.

**Rule-change context (ledger).** ARENA from session 2026-12-02 (1R = 0.125%% of equity, -2R per-setup stop on closed R
everywhere, -20R halt, SHOCK-V, cost filter 0.15R) is inside the window; LR8 costs effective 2026-11-12 (LR8 basis
applied to every row here). The lot mix changes with those rules; a pre / post split is in section 2.

## Short answers
1. **The 60-minute move explains about a third of R.** Per-session Spearman of realised LR8 R on move60 (R units)
   = +%.3f (range %.2f..%.2f over 56 sessions), per-session R^2 = %.2f (mean; %.2f with both clipped at +/-3R).
   move30: Spearman +%.3f, R^2 %.2f. Two thirds of R's variance is the lot's own stop / target / exit timing
   and what happens after minute 60.
2. **On average the entries do NOT pick the direction before geometry and costs.** Mean signed move after entry is
   below zero at both horizons: move60 = %+.4f ATR per lot (day t %+.2f, w/o best day %+.4f, positive in %d%% of
   sessions); move30 = %+.4f ATR (day t %+.2f). In R units move60 = %+.3fR (median %+.3fR), against a mean LR8
   cost of %.3fR. Of the average LR8 R of -0.139 per lot, direction is ~55%%, costs ~35%%, stop/target geometry ~10%%.
3. **A perfect move60 forecast would be worth a lot.** Oracle top decile by the true move60 (ATR), within session,
   OOS: avg realised LR8 R = %+.3f per lot (w/o best day %+.3f, best-day share %d%%, day t %+.1f), gap vs rest
   %+.3fR. The bridge is wide open if the move is rankable: only about a third of the top-decile move is lost on the
   way to R.
4. **SPY-adjusting changes nothing material.** move60 SPY-adjusted = %+.4f ATR (day t %+.2f); the negative mean is
   stock-level, not market drift.
""" % (A['all|r~move60_r']['sp_mean'],A['all|r~move60_r']['sp_min'],A['all|r~move60_r']['sp_max'],A['all|r~move60_r']['r2_mean'],A['all|r~move60_r|clip3']['r2_mean'],
       A['all|r~move30_r']['sp_mean'],A['all|r~move30_r']['r2_mean'],
       o['uncond']['all']['move60_atr']['mean'],o['uncond']['all']['move60_atr']['day_t'],o['uncond']['all']['move60_atr']['wo_best'],round(o['uncond']['all']['move60_atr']['green_days']*100),
       o['uncond']['all']['move30_atr']['mean'],o['uncond']['all']['move30_atr']['day_t'],o['uncond']['all']['move60_r']['mean'],o['uncond']['all']['move60_r']['median'],o['uncond']['all']['cost']['mean'],
       o['oracle']['oos|move60_atr']['top_avg'],o['oracle']['oos|move60_atr']['top_wo_best'],round(o['oracle']['oos|move60_atr']['best_share']*100),o['oracle']['oos|move60_atr']['top_day_t'],o['oracle']['oos|move60_atr']['gap'],
       o['uncond']['all']['move60_atr_adj']['mean'],o['uncond']['all']['move60_atr_adj']['day_t']))

w("## 1. How much of R is the move (Live)\n")
w("Per-session figures over sessions with >= 20 lots (56 of 57 all, 36 OOS). R^2 = squared Pearson within session; the pooled raw R^2 in R units is dragged down by a handful of tiny-stop lots, hence the clipped column.\n")
w("| y ~ x | window | per-session Spearman (mean) | min..max | day t | per-session R^2 mean / median | same, both clipped +/-3 | pooled Spearman | pooled R^2 raw / clipped |\n|---|---|---|---|---|---|---|---|---|")
for win in ['all','oos']:
    for y in ['r','r_gross']:
        for x in ['move30_r','move60_r','move30_atr','move60_atr']:
            if y=='r_gross' and win=='oos': continue
            a=A[f'{win}|{y}~{x}'];c=A[f'{win}|{y}~{x}|clip3']
            w(f"| {y} ~ {x} | {win} | {a['sp_mean']:+.3f} | {a['sp_min']:.2f}..{a['sp_max']:.2f} | {a['sp_t']:.0f} | {a['r2_mean']:.3f} / {a['r2_median']:.3f} | {c['r2_mean']:.3f} | {a['pooled_sp']:+.3f} | {a['pooled_r2']:.3f} / {c['pooled_r2']:.3f} |")
w("")
s=o['sign']
w(f"Sign: move60 > 0 on {s['move60_pos']*100:.1f}% of lots (move30: {s['move30_pos']*100:.1f}%); gross R > 0 on {s['r_gross_pos']*100:.1f}%, LR8 R > 0 on {s['r_pos']*100:.1f}%; sign of move60 and of LR8 R agree on {s['agree_m60_r']*100:.1f}% of lots. Costs barely change the ranking (r vs r_gross rows are near-identical).\n")
w("How the link depends on when the lot exited (pooled, description): the 60-minute move is nearly the whole story only for lots that exit near minute 60.\n")
w("| holding time | lots | pooled Spearman(move60_r, LR8 R) | stop exits | target exits | avg gross R | avg LR8 R | move60 median (R) |\n|---|---|---|---|---|---|---|---|")
for h in o['hold']: w(f"| {h['hb']} min | {h['n']:,} | {h['sp']:+.2f} | {h['stop']*100:.0f}% | {h['target']*100:.0f}% | {h['r_gross']:+.3f} | {h['r']:+.3f} | {h['m60r_med']:+.3f} |")
w("")
w("### Conversion table: deciles of move60 (R units), all Live lots, pooled deciles\n")
w("| decile | lots | move60 range (R) | move60 median | move60 mean | avg gross R | avg LR8 R | day t (LR8 R) | LR8 R w/o best day | best-day share | win % | stop | target | flatten | timestop | other | median hold (min) |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in o['conv_move60_r']:
    w(f"| {r['dec']} | {r['n']:,} | {r['lo']:+.2f}..{r['hi']:+.2f} | {r['move_med']:+.3f} | {r['move_mean']:+.3f} | {r['r_gross']:+.3f} | {r['r']:+.3f} | {r['day_t']:+.1f} | {r['wo_best']:+.3f} | {sh(r)} | {r['win']*100:.0f}% | {r['pct_stop']*100:.0f}% | {r['pct_target']*100:.0f}% | {r['pct_flatten']*100:.0f}% | {r['pct_timestop']*100:.0f}% | {r['pct_other']*100:.0f}% | {r['hold_med']:.0f} |")
w("")
w("Same table by deciles of move60 in ATR units (the primary target):\n")
w("| decile | lots | move60 range (ATR) | move60 median (ATR) | move60 median (R) | avg gross R | avg LR8 R | day t | w/o best day | win % | stop | target | flatten |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in o['conv_move60_atr']:
    w(f"| {r['dec']} | {r['n']:,} | {r['lo']:+.3f}..{r['hi']:+.3f} | {r['move_med']:+.3f} | {r['m60r_med']:+.3f} | {r['r_gross']:+.3f} | {r['r']:+.3f} | {r['day_t']:+.1f} | {r['wo_best']:+.3f} | {r['win']*100:.0f}% | {r['pct_stop']*100:.0f}% | {r['pct_target']*100:.0f}% | {r['pct_flatten']*100:.0f}% |")
w("")
w("OOS-only deciles of move60_r give the same shape (decile 1: LR8 R %+.3f; decile 10: %+.3f, day t %+.1f, w/o best day %+.3f).\n" % (o['conv_move60_r_oos'][0]['r'],o['conv_move60_r_oos'][9]['r'],o['conv_move60_r_oos'][9]['day_t'],o['conv_move60_r_oos'][9]['wo_best']))
w("""Reading: R is the move squeezed at both ends. In the bottom decile the stop turns a median -1.39R move into -1.08R
(95% stop exits); in the top decile a median +1.18R move books +0.77R (75% target exits). In deciles 3-9 realised R
sits 0.03-0.11R BELOW the move, which is costs plus stops that fire on lots whose 60-minute move was small.
The mapping is monotone in every decile; nothing about the move is "hidden", it is compressed.
""")
w("### Where a good move fails to become R, by exit reason\n")
def et(key,title):
    w(f"**{title}**\n")
    w("| exit reason | lots | share | move60 median (R) | avg gross R | avg LR8 R | LR8 cost | median hold (min) | exited before min 60 | sum LR8 R | sum (move60 clipped +/-3 - LR8 R) |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for r in o[key]:
        w(f"| {r['er']} | {r['n']:,} | {r['share']*100:.1f}% | {r['m60r_med']:+.3f} | {r['r_gross']:+.3f} | {r['r']:+.3f} | {r['cost']:.3f} | {r['hold_med']:.0f} | {r['exit_before_60']*100:.0f}% | {r['r_sum']:+,.0f} | {r['gap_clip_sum']:+,.0f} |")
    w("")
et('exit_all','All lots ("other" = scaled exits and spy_exit)')
et('exit_top_dec','Top decile of move60_r (move >= +0.80R; 4,782 lots)')
et('exit_pos_move','All lots with move60 > 0 (22,181 lots, 46.4%)')
et('exit_neg_move','All lots with move60 <= 0 (25,639 lots, 53.6%)')
td={r['er']:r for r in o['exit_top_dec']}; n=sum(r['n'] for r in o['exit_top_dec']); g=sum(r['gap_clip_sum'] for r in o['exit_top_dec'])
wg=o['wiggle']; st_=o['stops']; tg=o['targets']; pm=o['pos_move']; nm=o['neg_move']; fl=o['flatten']
w(f"""Top decile, the gap between the 60-minute move (clipped at +/-3R) and realised LR8 R is {g/n:.2f}R per lot ({g:,.0f}R over {n:,} lots):
- **Target capped: {td['target']['gap_clip_sum']/n:+.2f}R per lot ({td['target']['gap_clip_sum']/g*100:.0f}% of the gap).** 75% of these lots exit at the target (median target {tg['tgt_r_med']:.2f}R over all target exits), 93% of them before minute 60, median hold 22 min: move median +1.20R, booked +0.79R.
- **Stopped although the 60-minute move was large: {td['stop']['gap_clip_sum']/n:+.2f}R per lot ({td['stop']['gap_clip_sum']/g*100:.0f}%).** {td['stop']['n']} lots (9.8%), avg LR8 R {td['stop']['r']:+.2f} against a median move of +1.24R; half stopped before minute 60 (wiggle), half after it (the move was given back later).
- **Flatten at the close: {td['flatten']['gap_clip_sum']/n:+.2f}R per lot** (these lots got MORE than the 60-minute move: avg LR8 R {td['flatten']['r']:+.2f}, held a median 279 min).
- **Costs: {sum(r['cost']*r['n'] for r in o['exit_top_dec'])/n:.3f}R per lot** (inside the figures above; the stop exits carry {td['stop']['cost']:.2f}R each).
- Time stops and other exits: negligible ({td['timestop']['n']+td['other']['n']} lots).

Both directions of the "wiggle", all lots (observed, not a what-if):
- Stopped BEFORE minute 60 while the 60-minute move ended positive ("stopped out before the move"): {wg['stop_pre60_move_pos']['n']:,} lots ({wg['stop_pre60_move_pos']['share']*100:.1f}% of all), LR8 R sum {wg['stop_pre60_move_pos']['r_sum']:+,.0f}R, median move {wg['stop_pre60_move_pos']['m60r_med']:+.2f}R.
- Stopped AFTER minute 60 on a lot whose 60-minute move was positive (move given back later): {wg['stop_post60_move_pos']['n']:,} lots ({wg['stop_post60_move_pos']['share']*100:.1f}%), {wg['stop_post60_move_pos']['r_sum']:+,.0f}R.
- The mirror image: target hit BEFORE minute 60 while the 60-minute move ended negative: {wg['tgt_pre60_move_neg']['n']:,} lots ({wg['tgt_pre60_move_neg']['share']*100:.1f}%), {wg['tgt_pre60_move_neg']['r_sum']:+,.0f}R; target hit after minute 60 on a negative-move60 lot: {wg['tgt_post60_move_neg']['n']:,} lots, {wg['tgt_post60_move_neg']['r_sum']:+,.0f}R.
- Target before minute 60 with the move ending above the booked R (capped): {wg['tgt_pre60_move_above']['n']:,} lots ({wg['tgt_pre60_move_above']['share']*100:.1f}%); stop before minute 60 with the move ending below the booked R (the stop saved R): {wg['stop_pre60_move_below']['n']:,} lots ({wg['stop_pre60_move_below']['share']*100:.1f}%).
- Of all {st_['n']:,} stop exits, {st_['move_pos']*100:.1f}% had a positive 60-minute move, {st_['move_gt_half']*100:.1f}% a move above +0.5R, {st_['move_gt1']*100:.1f}% above +1R. Of all {tg['n']:,} target exits, {tg['m60_lt0']*100:.0f}% had a negative 60-minute move and {tg['m60_gt_rgross']*100:.0f}% a move above the booked gross R.
- Lots with a positive move60 ({pm['share']*100:.1f}%): avg LR8 R {pm['r']:+.3f}; {pm['lose']*100:.0f}% of them still lose, {pm['stopped']*100:.0f}% are stopped. Lots with a non-positive move60: avg LR8 R {nm['r']:+.3f}; {nm['win']*100:.0f}% still win, {nm['target']*100:.0f}% hit the target.
- Flatten exits (31% of lots, median hold {fl['hold_med']:.0f} min) are a coin at minute 60 (move60 median {fl['m60_med']:+.2f}R, {fl['m60_pos']*100:.0f}% positive) and book {fl['r']:+.3f}R: their R is made after the label window.

So the geometry does not run one way. It caps the right tail (targets) and the left tail (stops), and "stopped, then
right" lots are outnumbered by "target, then wrong" lots. Net effect on the average, pooled: see section 2 (about
-0.02R per lot), small next to direction and costs.
""")
w("## 2. The unconditional size of things (Live)\n")
w("**All 57 sessions, 47,822 lots** (move labels missing on 2 lots)\n"); tab('all',list(names))
w("**OOS 36 sessions (2026-11-04..12-24)** - this is PREREG section 7's descriptive line\n"); tab('oos',list(names))
d=o['decomp']['all']; b=o['bps']
w(f"""Decomposition of the average LR8 R per lot, all lots (observed means; the +/-3R clipped move in brackets):

| step | R per lot | share of the loss |
|---|---|---|
| mean signed 60-minute move, R units, no costs | {d['m60r']:+.3f} ({d['m60r_clip3']:+.3f}) | {d['m60r']/d['r']*100:.0f}% ({d['m60r_clip3']/d['r']*100:.0f}%) |
| geometry: gross R minus the move (own stop / target / exit timing, incl. everything after minute 60) | {d['r_gross']-d['m60r']:+.3f} ({d['r_gross']-d['m60r_clip3']:+.3f}) | {(d['r_gross']-d['m60r'])/d['r']*100:.0f}% ({(d['r_gross']-d['m60r_clip3'])/d['r']*100:.0f}%) |
| realised gross R | {d['r_gross']:+.3f} | |
| LR8 costs | {-d['cost']:+.3f} | {d['cost']/-d['r']*100:.0f}% |
| realised LR8 R | {d['r']:+.3f} | 100% |

In other units: the mean signed move is {b['move30_bps']['mean']:+.1f} bps at 30 min (day t {b['move30_bps']['day_t']:+.2f}) and {b['move60_bps']['mean']:+.1f} bps at 60 min (day t {b['move60_bps']['day_t']:+.2f}, w/o best day {b['move60_bps']['wo_best']:+.1f}); the LR8 cost is {b['cost_bps']['mean']:.1f} bps = {b['cost_atr']['mean']:.4f} ATR = {d['cost']:.3f}R per lot. The median stop is {o['stop_atr_med']:.2f} ATR, so 1R is about a quarter of an ATR.

**Answer: no.** Before any stop, target or cost, the stock has on average moved AGAINST the lot's side 30 and 60 minutes
after the fill: {d['m60r']/-d['cost']:.1f}x the LR8 cost at 60 minutes. The mean is negative in {100-round(o['uncond']['all']['move30_atr']['green_days']*100)}% of sessions at 30 min and {100-round(o['uncond']['all']['move60_atr']['green_days']*100)}% at 60 min; it is not one bad day
(no single session carries it; every total is negative, so best-day share does not apply).
Caveat that matters for reading this: P_ref is the paper entry FILL (PREREG section 4), so entry slippage / the
half-spread is inside the move. Part of the -0.018 ATR is the cost of getting in, not a wrong direction call; it cannot
be separated here without the quote at entry. For scale, the whole LR8 round-trip cost is 0.011 ATR, so slippage alone
is unlikely to account for all of a -0.018 ATR move. What the data cannot show is a positive pre-cost drift in the
entries' favour: there is none at either horizon.
""")
w("### By side\n")
w("| side | window | lots | move30 ATR (day t) | move60 ATR | day t | w/o best day | w/o top 2 | sessions > 0 | move60 R (median) | SPY-adj move60 ATR (day t) | gross R | LR8 R (day t; w/o best day) | cost R |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for k,nm_,win in [('long','long','all'),('short','short','all'),('oos_long','long','OOS'),('oos_short','short','OOS')]:
    u=o['uncond'][k]; m=u['move60_atr']
    w(f"| {nm_} | {win} | {m['n']:,} | {u['move30_atr']['mean']:+.4f} ({u['move30_atr']['day_t']:+.2f}) | {m['mean']:+.4f} | {m['day_t']:+.2f} | {m['wo_best']:+.4f} | {m['wo_top2']:+.4f} | {m['green_days']*100:.0f}% | {u['move60_r']['mean']:+.3f} ({u['move60_r']['median']:+.3f}) | {u['move60_atr_adj']['mean']:+.4f} ({u['move60_atr_adj']['day_t']:+.2f}) | {u['r_gross']['mean']:+.3f} | {u['r']['mean']:+.3f} ({u['r']['day_t']:+.2f}; {u['r']['wo_best']:+.3f}) | {u['cost']['mean']:.3f} |")
w("")
w("Best-day share is not applicable in any row (every total is negative). Shorts are the weaker side on the move (day t -2.85 raw, -4.83 SPY-adjusted, all sessions); longs are negative but inside noise at 60 minutes (day t -1.16; -1.01 SPY-adjusted).\n")
w("### Rule-change split and sensitivities (all description)\n")
w("| cut | lots | sessions | move30 ATR (day t) | move60 ATR (day t; w/o best day) | move60 R mean / median | SPY-adj move60 ATR (day t) | gross R | LR8 R (day t; w/o best day) | cost R |\n|---|---|---|---|---|---|---|---|---|---|")
for k,t in [('all','all lots'),('pre_arena','before ARENA (to 2026-12-01)'),('arena','ARENA (from 2026-12-02)'),('no_graveyard','Graveyard journal dropped'),('no_split','split_fix = 1 lots dropped (195)'),('no_trunc60','trunc_60 = 1 lots dropped (578)'),('first_per_symdayside','first lot per symbol-day-side only')]:
    u=o['uncond'][k]; m=u['move60_atr']
    w(f"| {t} | {m['n']:,} | {m['days']} | {u['move30_atr']['mean']:+.4f} ({u['move30_atr']['day_t']:+.2f}) | {m['mean']:+.4f} ({m['day_t']:+.2f}; {m['wo_best']:+.4f}) | {u['move60_r']['mean']:+.3f} / {u['move60_r']['median']:+.3f} | {u['move60_atr_adj']['mean']:+.4f} ({u['move60_atr_adj']['day_t']:+.2f}) | {u['r_gross']['mean']:+.3f} | {u['r']['mean']:+.3f} ({u['r']['day_t']:+.2f}; {u['r']['wo_best']:+.3f}) | {u['cost']['mean']:.3f} |")
w("")
w("""Under ARENA (17 sessions, 10,922 lots) the 60-minute move is flat (-0.002 ATR, day t -0.26; median +0.0002) and the
average LR8 R of -0.054 is essentially the LR8 cost (0.041R) plus a small geometry drag; the 30-minute move is still
negative (day t -2.73). Before ARENA the move was clearly negative (-0.023 ATR, day t -3.90). This is a different lot mix
(latch, halt, cost filter, lineup changes), 17 sessions, one market stretch: a description, not evidence that a rule
fixed direction. The split repair and the truncated lots change nothing. Dropping the Graveyard does not improve the
move (-0.022 ATR, day t -3.10): the negative drift is not a Graveyard artefact.
""")
w("### Top 10 families by lot count (listed alphabetically, never ranked; all have >= 15 active days and >= 30 lots; no per-setup or per-family verdict)\n")
w("| family | setups | lots | active days | long share | move30 ATR | move60 ATR | day t | w/o best day | w/o top 2 | best-day share | SPY-adj move60 ATR (day t) | move60 R mean / median | LR8 R | LR8 R day t | LR8 R w/o best day | cost R |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for f,b_ in o['families'].items():
    m=b_['move60_atr']
    w(f"| {f} | {b_['setups']} | {m['n']:,} | {m['days']} | {b_['long_share']*100:.0f}% | {b_['move30_atr']['mean']:+.4f} | {m['mean']:+.4f} | {m['day_t']:+.2f} | {m['wo_best']:+.4f} | {m['wo_top2']:+.4f} | {sh(m)} | {b_['move60_atr_adj']['mean']:+.4f} ({b_['move60_atr_adj']['day_t']:+.2f}) | {b_['move60_r']['mean']:+.3f} / {b_['move60_r']['median']:+.3f} | {b_['r']['mean']:+.3f} | {b_['r']['day_t']:+.2f} | {b_['r']['wo_best']:+.3f} | {b_['cost']['mean']:.3f} |")
w("")
w("""Reading (description only): none of the ten families shows a mean signed 60-minute move above zero that survives
dropping its two best days; nine of ten are negative per lot and the one positive (RW3, +0.013 ATR, day t +0.73, best
day 55% of the total) is within noise and turns negative w/o its top 2 days. Day t is the t of per-session means, so it
can differ in sign from the per-lot mean when a few busy sessions dominate (CWT12; heat_fade_short in R units, where
tiny-stop lots drive the mean: median -0.107R). Several families have a POSITIVE median LR8 R with a negative mean
(CWT12 +0.16, CWT14 +0.17, NM +0.19): more than half the lots win small at the target while the stops are about twice
as large, which is the geometry of section 1 seen from the family side.
""")
w("## 3. The ceiling: a perfect forecast of the move (oracle, Live)\n")
w("Within each session (>= 20 lots), top = lots at or above the session's 0.9 quantile of the TRUE label, rest = below (train.py's decile_gap with the label as the score). Y = realised LR8 R. This uses the future; it is an upper bound for reading the model's bridge, not a result.\n")
w("| oracle ranks by | window | sessions | top-decile lots | top-decile avg LR8 R | day t | w/o best day | w/o top 2 days | best-day share | rest avg R | gap top - rest | gap day t | gap w/o best session | stop / target share in top |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
lab={'move60_atr':'**move60_atr (primary)**','move60_r':'move60_r','move30_atr':'move30_atr','move30_r':'move30_r','move60_atr_adj':'move60_atr_adj (SPY-adjusted)','r':'realised LR8 R itself (absolute ceiling)','move60_atr|top_half':'move60_atr, top HALF instead of top decile','move60_atr|bottom':'move60_atr, BOTTOM decile'}
for win in ['oos','all']:
    for c,t in lab.items():
        v=o['oracle'][f'{win}|{c}']
        w(f"| {t} | {win} | {v['sessions']} | {v['top_n']:,} | {v['top_avg']:+.3f} | {v['top_day_t']:+.1f} | {v['top_wo_best']:+.3f} | {v['top_wo_top2']:+.3f} | {'n/a' if v['best_share'] is None else str(round(v['best_share']*100))+'%'} | {v['rest_avg']:+.3f} | {v['gap']:+.3f} | {v['gap_t']:+.1f} | {v['gap_wo_best']:+.3f} | {v['top_stop']*100:.0f}% / {v['top_target']*100:.0f}% |")
w("")
om=o['oracle']['oos|move60_atr']; orr=o['oracle']['oos|r']; og=o['oracle']['oos|move60_atr|gross']
w(f"""- A perfect move60 forecast (ATR), OOS: top decile books **{om['top_avg']:+.2f}R per lot after LR8 costs** ({og['top_avg']:+.2f}R gross), positive in all 36 sessions, against {om['rest_avg']:+.2f}R for the rest and {o['uncond']['oos']['r']['mean']:+.3f}R for all OOS lots. Even with the direction known perfectly, {om['top_stop']*100:.0f}% of those lots are stopped out.
- The absolute ceiling (ranking by realised R itself) is {orr['top_avg']:+.2f}R, so a perfect 60-minute move forecast reaches about {om['top_avg']/orr['top_avg']*100:.0f}% of it: the rest is exits later than minute 60 and geometry.
- The median top-decile move is only {om['label_med_in_top']:.2f} ATR ({o['oracle']['oos|move60_r']['label_med_in_top']:.2f}R when ranked in R units): the "big" movers after entry are about one stop distance in an hour.
- The oracle also marks the other side: the bottom decile by move60 books {o['oracle']['oos|move60_atr|bottom']['top_avg']:+.2f}R ({o['oracle']['oos|move60_atr|bottom']['top_stop']*100:.0f}% stops), the top half {o['oracle']['oos|move60_atr|top_half']['top_avg']:+.2f}R.
""")
w("**Reading aid for the model result (post-hoc, not pre-registered, decides nothing).** A synthetic score with a chosen rank correlation to the true move60_atr within session (Gaussian copula on the within-session rank, 20 seeds, OOS lots, observed LR8 R, no exits simulated) gives this top-decile avg LR8 R:\n")
w("| per-session Spearman of the score vs move60_atr | top-decile avg LR8 R (20-seed mean; min..max) | gap top - rest |\n|---|---|---|")
for v in o['noisy_oracle_oos']: w(f"| {v['sp_move']:+.2f} | {v['top_avg']:+.3f} ({v['top_lo']:+.3f}..{v['top_hi']:+.3f}) | {v['gap']:+.3f} |")
w("")
w("""Roughly linear: each +0.10 of rank correlation with the move is worth about +0.10R of top-decile-vs-rest gap, and
the top decile only turns positive after LR8 costs somewhere between +0.10 and +0.20 (about +0.14), because it starts
from the pool's -0.13R. The bridge bar's "gap >= +0.10R" corresponds to a move-rank correlation near +0.10 IF the
score's errors are unrelated to geometry (a real score can do better or worse than this noise model). For comparison,
v0's score had +0.015 against R.
""")
w("## 4. SPY-adjusted mean signed move (Live)\n")
w("`move*_atr_adj` = side x [(stock return over the window) - (SPY return over the same window)] x P_ref / ATR$ (beta 1, PREREG section 4).\n")
w("| cut | lots | move30 raw ATR (day t) | move30 SPY-adj ATR | day t | w/o best day | move60 raw ATR (day t) | move60 SPY-adj ATR | day t | w/o best day | w/o top 2 | sessions > 0 |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
for k,t in [('all','all lots'),('oos','OOS'),('long','long'),('short','short'),('oos_long','long, OOS'),('oos_short','short, OOS'),('pre_arena','before ARENA'),('arena','ARENA'),('no_graveyard','Graveyard dropped'),('first_per_symdayside','first lot per symbol-day-side')]:
    u=o['uncond'][k]; a3=u['move30_atr_adj']; a6=u['move60_atr_adj']
    w(f"| {t} | {a6['n']:,} | {u['move30_atr']['mean']:+.4f} ({u['move30_atr']['day_t']:+.2f}) | {a3['mean']:+.4f} | {a3['day_t']:+.2f} | {a3['wo_best']:+.4f} | {u['move60_atr']['mean']:+.4f} ({u['move60_atr']['day_t']:+.2f}) | {a6['mean']:+.4f} | {a6['day_t']:+.2f} | {a6['wo_best']:+.4f} | {a6['wo_top2']:+.4f} | {a6['green_days']*100:.0f}% |")
w("")
sp=o['spy']
w(f"""Best-day share is not applicable in any row (every total is negative).
- The book was close to balanced in lot count ({sp['long_share']*100:.0f}% long) and SPY's average 60-minute return after an entry was {sp['spy60_bps']:+.1f} bps; side x SPY averaged {sp['side_spy60_bps']:+.1f} bps at 60 min ({sp['side_spy30_bps']:+.1f} at 30). The market explains about 1 bp of the {o['bps']['move60_bps']['mean']:+.1f} bps mean move.
- Removing SPY leaves the mean almost unchanged (-0.0181 -> -0.0167 ATR at 60 min) and makes it MORE consistent across sessions (day t -3.64 -> -4.84; positive in 19% of sessions instead of 30%), because the market's day-to-day swing was noise around a stock-level drift against the entries.
- By side: longs lose about a third of their negative move to SPY (-0.0120 -> -0.0075 ATR, day t -1.01: longs were on average entered into a slightly falling tape); shorts do not change (-0.0251 -> -0.0273, day t -4.83).
- The oracle ranked by the SPY-adjusted move still books {o['oracle']['oos|move60_atr_adj']['top_avg']:+.2f}R in the top decile OOS (vs {om['top_avg']:+.2f}R for the raw move): about 70% of the ceiling is stock-level.

## What this means for reading KM-01 (no verdict here)
- **The bridge exists in the labels.** R is a monotone, compressed function of the 60-minute move (Spearman +0.64, a third of the variance). If M2 ranks the move at all, section 3's table says how much R that should buy; if P1 passes and the bridge fails, the place to look is the 10% of top-decile lots that are stopped and the 75% that are capped, not costs.
- **The target is not degenerate.** The mean signed move is small and negative (-0.018 ATR against a per-lot sd near 0.2), so a model cannot pass by predicting a constant or a side; any lift has to come from ranking lots.
- **Hopeful part:** the spread between lots is large next to costs (top oracle decile +0.76R, bottom -0.99R, cost 0.04R), under ARENA the average move is already flat, and the conversion from move to R is orderly. The raw material for a ranking signal is there if the features carry any.
- **Sober part:** averaged over 47,822 Live lots the entries have no positive drift at 30 or 60 minutes, before stop, target and LR8 costs, with or without SPY, on either side and in none of the ten largest families.

## Limits
- Paper fills; the move is measured from the paper entry fill, so entry slippage is inside it. 5-minute closes: the effective horizon is a median 58.7 min (28.7 for move30).
- Lots are a selected sample (only moments a setup fired) and overlap heavily within a session (28,013 distinct symbol-day-side entries); session clustering is the headline everywhere, and the first-lot-per-symbol-day-side row gives the same picture.
- One market stretch, 57 sessions; the ARENA split has 17 sessions. Lot mix changes with latch / halt / burst brake / lineup.
- Graveyard lots are a third of the sample (15,991); they are data here, not a verdict (dropping them changes nothing).
- Pooled deciles in R units: the extreme deciles' MEAN move is driven by tiny-stop lots (43 lots with a stop under 0.1% of price); medians and the ATR-unit table are the safer read.
- Exit-reason breakdowns condition on the outcome; they describe where R and the move part ways, they do not say what a different stop or target would have earned. No exit, stop, target or filter change is proposed; any step that way would need the owner first (rule 26 STOP2; giveback_1119).
""")
open(R+'ANALYST_C.md','w').write('\n'.join(L)+'\n')
print('written')
