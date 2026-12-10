import json, pandas as pd, numpy as np
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3'
R1 = pd.read_csv(O + '/verdicts.csv').set_index('setup'); R2 = pd.read_csv(O + '/verdicts_R2.csv').set_index('setup')
cfgs = json.load(open(O + '/configs.json')); N = pd.read_csv(O + '/notional_check.csv').set_index('setup')
FINAL = {s: R2.at[s, 'verdict'] for s in R2.index}
OVR = {'ULT-05-withgap-cont-short': ('NEAR', 'pre-registered bars met (PASS), downgraded here: +0.002R, still negative (VALIDATE -0.035), Live 0.000; adds a 1R target to a gap-down short = STOP2-class earlier exit with no stated mechanism')}
def f(x, d=3):
    return '' if x != x else (f'{x:+.{d}f}' if isinstance(x, (float, np.floating)) else str(x))
def short(s): return s if len(s) <= 46 else s[:43] + '...'
L = []
L.append('# P2-B3 per-setup exits / stops / hold - RESULTS\n')
L.append('*Built 2026-12-10. Educational only - not financial advice. Research only: no config, no PR, no orders.*\n')
L.append('''## Bottom line
- **855 configurations** simulated on FIT (57 backtestable setups x 15; orb20_a not backtestable = 0), scored under two
  selection units (R1 own-stop unit, R2 base unit); **42 frozen finalists** simulated on VALIDATE (35 R1 + 7 new in R2).
- **Final: 1 PASS, 1 NEAR, 55 FAIL, 1 n/a** (orb20_a).
  - PASS: `GEN-261021-01-BearDiv...t1s1-short`, target 1R -> 2R (one change). The gain depends on big days: w/o top-2 days
    falls from +0.011 to -0.011 and the best-day share rises from 51% to 63% on VALIDATE. GEN = screen-contaminated backtest.
  - NEAR: `ULT-05-withgap-cont-short` (k=2 stop + 1R target). It met the pre-registered bars but is downgraded here
    (see the table).
- Round 1 had 7 PASS and 2 NEAR. Five of those PASSes (RW3, RW3-WB4, RW5, RW5-WB4, RW7, all "wider stop") were a
  **unit artifact**. Measured at equal notional (base R unit), each one is *worse* (notional_check.csv). Rule 26 already
  warns against such fixes for these gap-down shorts.
- Exit changes chosen from the Live MFE/MAE profile mostly **hurt on unseen data**. Of 31 R2 finalists, 5 improved
  VALIDATE avg R (sum +0.051R per trade across setups) and 26 got worse (sum -0.858R). In VALIDATE total R at base unit
  that is +28.2R improved vs -910.3R worse. Time stops were 2 better / 11 worse, trails 0 / 4, targets 1 / 5, stop scale
  2 / 6. This repeats the giveback programme's lesson ("holding beats cutting") per setup.
- Live (+ 5-min counterfactual exit) disagreed often: 16 of 31 R2 finalists up on Live, 15 down. Live is n = 20-850 lots
  per setup over 10 sessions with rule changes inside (LR8 11-12, C3-NS5 11-19, foot race + burst brake 11-20, ARENA
  12-02, HALT-SCALE 12-03), so it is a contradiction check only.
''')
L.append('''## Method (pre-registered)
- Lever TYPE per setup chosen by a fixed rule from its own Live profile, all Live dup_first lots 10-06..12-09
  (code/select.py). Inputs: MFE >= 1R share, give-back, winners' MAE, stop / target exit shares, hold-time vs R. The
  VALUES come from a fixed menu. Each setup has <= 2 levers and 3 + 3 + 9 = 15 configurations.
- Each setup's `<id>.md` file in this folder was written before any variant was simulated.
- Gap-down short fades (shorts with >= 90% of signals on a gap-down day; 15 setups) never got TRAIL, TIME or tighter
  STOP, per rule 26 STOP2 (3). **Slip, disclosed:** an added target on a no-target gap-down short is also an earlier exit.
  It was tested on CWT09, ULT-05-short and GEN-261022-10 without a stated mechanism. None of them passes.
- Engine is the **2-year backtest (5-min lab engine)**: the pack's signal rows (bench10 signal stage) and the same path
  simulator `mcf.research.generator.data.sim`. Changes go in only through sim's own inputs: stop scale, target, trail
  trr/tra, and the path cut for time stops. There is no new simulator.
- Base reproduces pack r_lr8 exactly except on t1s05 shorts, off by <= 0.037R. The pack charges short borrow per
  |entry - stop| instead of per R unit; base and variants here use the corrected borrow consistently.
- Costs: LR8 research basis + 1.2 bp borrow. Book-proxy rows only, with the base entry set kept. A wider stop would also
  change the 0.15R cost-filter pass set; that is not modelled. The locked block is never read (asserted).
- FIT = 2024-10 + 2025-03..08. Finalist = highest FIT avg R with avg R >= base + 0.01, avg R w/o best day > base, and
  worst day not more than 10% worse. VALIDATE = 2025-09..2026-10, frozen finalist only.
- PASS = VALIDATE avg R up, w/o best day up, worst day not more than 10% worse, and Live not contradicting
  (d avg R >= -0.02 or n < 20).
- **Live + 5-min counterfactual exit:** on each LIVE_OOS_1102_1208 dup_first lot, sim runs on Alpaca SIP 5-min bars from
  the decision bar, base vs variant. alt R = r_lr8/k + sim_var - sim_base/k. Correlation of actual R with sim base is 0.91.
- R2 (PREREG_R2.md) uses the same sims and rule in the base R unit. It is the headline, because R1 rewards shrinking a
  losing setup.
''')
L.append('## Verdict per setup (all 57 + orb20_a)\n')
L.append('| setup | levers (Live profile) | R1 finalist | R1 verdict | R2 finalist (headline) | VAL avg R base -> var | VAL w/o best day base -> var | VAL worst day base -> var | Live avg R base -> var (n) | FINAL | note |')
L.append('|---|---|---|---|---|---|---|---|---|---|---|')
for s in sorted(cfgs):
    a, b = R1.loc[s], R2.loc[s]
    fin = FINAL[s]; note = b.reason
    if s in OVR: fin, note = OVR[s]
    if a.verdict in ('PASS', 'NEAR') and s in N.index and N.at[s, 'notional_check'] == 'fails': note += f'; R1 {a.verdict} = unit artifact (fails at equal notional)'
    if b.cfg == '-':
        L.append(f'| {short(s)} | {b.levers} | {a.cfg} {a.change if a.cfg != '-' else ''} | {a.verdict} | none | | | | | {fin} | {note} |'); continue
    L.append(f"| {short(s)} | {b.levers} | {a.cfg} {a.change if a.cfg != '-' else ''} | {a.verdict} | {b.cfg} {b.change} | {f(b.VAL_base_avg_r)} -> {f(b.VAL_var_avg_r)} | {f(b.VAL_base_wob)} -> {f(b.VAL_var_wob)} | {f(b.VAL_base_worst_day,1)} -> {f(b.VAL_var_worst_day,1)} | {f(b.LIVE_base_avg_r)} -> {f(b.LIVE_var_avg_r)} ({int(b.LIVE_base_n)}) | {fin} | {note} |")
L.append('| orb20_a | - | - | n/a | not backtestable (1-minute production engine, no lab module) | | | | | n/a | 0 configs |\n')
L.append('## Every finalist (R2, base R unit): FIT / VALIDATE / Live, n, avg R, w/o best day, best-day share, w/o top-2 days, day t, worst day\n')
L.append('Sources: FIT and VALIDATE = 2-year backtest (5-min lab engine, book-proxy rows). Live = Live + 5-min counterfactual exit (LIVE_OOS_1102_1208, dup_first). They are never pooled.\n')
L.append('| setup | change | split | n | avg R base -> var | w/o best base -> var | best-day share base -> var | w/o top-2 base -> var | day t base -> var | worst day base -> var | VAL days better / worse (R) |')
L.append('|---|---|---|---|---|---|---|---|---|---|---|')
for s in sorted(cfgs):
    b = R2.loc[s]
    if b.cfg == '-': continue
    for sp in ('FIT', 'VAL', 'LIVE'):
        g = lambda k, d=3: f"{f(b[f'{sp}_base_{k}'], d)} -> {f(b[f'{sp}_var_{k}'], d)}"
        ext = f"{int(b.VAL_days_better)} / {int(b.VAL_days_worse)} ({b.VAL_R_on_better_days:+.1f} / {b.VAL_R_on_worse_days:+.1f})" if sp == 'VAL' else ''
        L.append(f"| {short(s) if sp == 'FIT' else ''} | {b.change if sp == 'FIT' else ''} | {sp} | {int(b[f'{sp}_base_n'])} | {g('avg_r')} | {g('wob')} | {g('bds')} | {g('wo2')} | {g('day_t',2)} | {g('worst_day',1)} | {ext} |")
L.append('\n## Round-1 finalists that used a stop scale: equal-notional check (notional_check.csv)\n')
L.append('| setup | k | VAL avg R base -> var (base unit) | VAL w/o best | VAL worst day | Live avg R | check |'); L.append('|---|---|---|---|---|---|---|')
for s, r in N.iterrows():
    L.append(f"| {short(s)} | {r.k} | {f(r.VAL_base_avg_r)} -> {f(r.VAL_varN_avg_r)} | {f(r.VAL_base_wob)} -> {f(r.VAL_varN_wob)} | {f(r.VAL_base_worst_day,1)} -> {f(r.VAL_varN_worst_day,1)} | {f(r.LIVE_base_avg_r)} -> {f(r.LIVE_varN_avg_r)} | {r.notional_check} |")
L.append('''
## Workbench copy spec (PASS only)
- **`GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short-WB<n>`** (next free n). One change:
  target 1R -> **2R**, i.e. geometry t1s1 -> "t2s1". Stop, entry, window and filters are unchanged.
  - VALIDATE (2-year backtest): avg R +0.068 -> +0.091 (n 274, 71 sessions); w/o best day +0.0346 -> +0.0350; worst day
    -5.91 -> -5.85.
  - Caveats: w/o top-2 days falls +0.011 -> -0.011, best-day share rises 51% -> 63%, and day t is negative in both
    (-0.96 -> -0.49).
  - Live counterfactual: +0.304 -> +0.436 (n 40, 10 sessions).
  - The GEN backtest is screen-contaminated (the generator searched this history).
  - Workbench RULES still require the parent-vs-copy tests (live-session replay + 2-year) and the copy's own live record.
    Promotion hold, rule 26 and the owner's admission rules apply.
  - Under the one-big-day check this is a weak pass: the extra R comes from the right tail, not from better typical days.
- No other setup earns a copy. ULT-05-short (NEAR) is not recommended, because a still-negative setup made 0.002R less
  negative is not progress.

## What this says about Part 2
- The leaders' slide (Part 1: selection / regression to the mean + the 11-20 cluster) is **not fixed by per-setup exit
  tuning**. Profile-chosen exits fit FIT, then lose on VALIDATE in 26 of 31 setups. Same pattern as w4_conditions (0/31)
  and the giveback programme.
- The most consistent harm came from time stops and trails on hold/holdtr GEN shorts. VALIDATE avg R fell on 11 of 13
  time-stop finalists.

## Files
- `<id>.md`: per-setup pre-registration (58 files; orb20_a = n/a).
- `configs.json`: all 855 configs.
- `FROZEN.json` / `FROZEN_SHA256.txt` (R1) and `FROZEN_R2.json` / `FROZEN_R2_SHA256.txt` / `PREREG_R2.md` (R2).
- `fit_all_configs.csv` / `fit_all_configs_R2_notional.csv`: every config scored on FIT.
- `verdicts.csv` / `verdicts_R2.csv`: VALIDATE + Live per finalist. `notional_check.csv`.
- `code/`: select.py, b3_sim.py, b3_fit.py, b3_fit2.py, b3_live.py, b3_verdict.py, b3_verdict2.py, b3_notional.py, report.py.
- `work/`: the sims.
''')
open(O + '/RESULTS.md', 'w').write('\n'.join(L) + '\n')
print('ok', sum(1 for _ in L))
