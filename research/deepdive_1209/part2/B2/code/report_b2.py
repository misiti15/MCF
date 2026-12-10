import pandas as pd, numpy as np, json
R = pd.read_csv('scored.csv'); C = pd.read_csv('fit_all_configs.csv')
def f(x, d=3):
    return '' if pd.isna(x) else (f'{x:+.{d}f}' if isinstance(x, float) else str(x))
def blk(r, s, b):
    k = f'{s}_{b}_'
    if pd.isna(r.get(k + 'n')): return 'n/a'
    return f"n {int(r[k+'n'])} / {f(r[k+'avg_r'])} / {f(r[k+'wob'])} / {'' if pd.isna(r[k+'bds']) else round(r[k+'bds'],2)} / {f(r[k+'wo2'])} / t {'' if pd.isna(r[k+'day_t']) else r[k+'day_t']} / worst {r[k+'worst_day']}"
L = []
w = L.append
w('# P2-B2 per-setup entry conditions: second half of the study set (29 setups) - RESULTS')
w('*2026-12-10. Educational only - not financial advice. Read-only research: no config, no orders, no PR.*\n')
w('## Method (pre-registered per setup in `<id>.md` + `FROZEN.json` BEFORE VALIDATE / Live were scored)')
w('- Study rows 30-58 of `p2/pack/setups.csv` by live trades desc (ST7 ... GEN-261202-03). 28 of 29 backtestable (orb20_a is not: production 1-minute engine, no lab module, no data/cache_hist).')
w('- Source A: **2-year backtest (5-min lab engine)**, book-proxy rows, LR8 costs (+1.2 bp short borrow). FIT = 2024-10 + 2025-03..08 (fit here only); VALIDATE = 2025-09-01..2026-10-31 (unseen, verdict). Locked block 2024-11-01..2025-02-28 never read (asserted).')
w('- Source B: **Live** LIVE_OOS 11-02..12-08, dedup `dup_first`, r_lr8 (check only, never fitted). Rule changes inside it: LR8 11-12, C3-NS5 11-19, foot race + burst brake 11-20, ARENA epoch 4 12-02 (1R = 0.125%, -2R per-setup stop), HALT-SCALE 12-03. ROT-B5 12-09 is outside the window. The 11-20 cluster sits inside.')
w('- Candidate features (same 9 for every setup, all known at the decision bar): tod, gap_pct, atrp (= atr_d/price x 100; the pack `atr_pct` column has different units in backtest vs live, so it was not used), adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20.')
w('- Configs per setup: each feature x {drop bottom FIT tertile, drop top FIT tertile} (18; fewer when a feature is constant) + up to 2 AND pairs of the best eligible singles on different features. Cap 20.')
w('- FIT selection: gated n >= 40 and >= 10 sessions, gated avg R > base, better in BOTH FIT halves, objective = gain in avg R w/o best day; pair only if >= +0.01R over best single.')
w('- PASS bar (VALIDATE): d avg R >= +0.01, d avg R w/o best day >= +0.01, worst day not worse by > 10%, gated avg R > 0 and w/o best day > 0, gated n >= 30; Live gated avg R >= Live base - 0.02 (if Live gated n >= 15). NEAR = 3 improvement bars met but a positivity / Live bar missed, or 2 of 3 met with gated w/o best day > 0.')
w(f'\n## Configurations tried: **{len(C)}** in total (per setup in the table; {int(R.finalist.notna().sum())} setups had a FIT finalist; 2 had none + orb20_a not backtestable).')
vc = R.verdict.value_counts().to_dict(); w(f'Verdicts: {vc}\n')
w('## Remedies count (each setup with a frozen finalist, gated vs base)')
for sp, col, tc in (('VALIDATE (2-year backtest)', 'd_val_avg', 'd_val_total'), ('Live', 'd_live_avg', 'd_live_total')):
    z = R[R[col].notna()]
    w(f'- {sp}: avg R improved {(z[col]>0).sum()} / worse {(z[col]<0).sum()} of {len(z)}; mean gain where improved {z[col][z[col]>0].mean():+.4f}R/trade, mean loss where worse {z[col][z[col]<0].mean():+.4f}R/trade; '
      f'total R change summed over improved setups {z[tc][z[tc]>0].sum():+.1f}R, over worse setups {z[tc][z[tc]<0].sum():+.1f}R (fewer trades: a gate on a negative base raises total R mechanically).')
w('\n## Per-setup table (every finalist). Cells: n / avg R / avg R w/o best day / best-day share / avg R w/o top-2 days / day t / worst day R')
w('| # | setup | configs | frozen finalist (keep entry when ...) | FIT base -> gated | VALIDATE base -> gated | Live base -> gated | verdict |')
w('|---|---|---|---|---|---|---|---|')
for i, r in R.iterrows():
    w(f"| {i+1} | {r.setup} | {r.n_configs} | {r.finalist if isinstance(r.finalist,str) else 'none eligible on FIT'} | {blk(r,'FIT','base')} -> {blk(r,'FIT','gate')} | {blk(r,'VAL','base')} -> {blk(r,'VAL','gate')} (kept {r.get('VAL_kept','')}) | {blk(r,'LIVE','base')} -> {blk(r,'LIVE','gate')} (kept {r.get('LIVE_kept','')}) | **{r.verdict}** |")
open('RESULTS_table.md', 'w').write('\n'.join(L))
