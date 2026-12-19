"""Never-live Session replay (pre-admission sessions) vs first live trades. LR8 R on replay fills (research/replay_cal/score.lots).
Educational only - not financial advice."""
import json, sys, glob
import numpy as np, pandas as pd, scipy.stats as st
sys.path.insert(0, 'research/replay_cal')
import score
W = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/replay/'
pre = json.load(open(W + 'pre_windows.json'))
done = {}
for S in 'AB':
    m = json.load(open(W + f'day_setups_{S}.json'))
    for d, ss in m.items():
        p = f'{W}runs_{S}/{d}'
        try:
            tr = pd.read_csv(p + '/trades.csv.gz')
        except FileNotFoundError:
            continue
        except pd.errors.EmptyDataError:
            tr = pd.DataFrame()
        try:
            open(p + '/stats.json')
        except FileNotFoundError:
            continue
        lt = score.lots(tr) if len(tr) else pd.DataFrame(columns=['setup', 'day', 'r'])
        for s in ss:
            done.setdefault(s, []).append((d, lt[lt.setup == s]))
t = pd.read_parquet(W + 'live_lots.parquet').sort_values(['strategy', 'date', 'entry_time'])
rows = []
for s, parts in done.items():
    x = pd.concat([p for _, p in parts]) if parts else pd.DataFrame(columns=['r', 'day'])
    lv = t[t.strategy == s]
    f30 = lv.head(30)
    later = lv[~lv.date.isin(set(f30.date))]
    dr = x.groupby('day').r.sum() if len(x) else pd.Series(dtype=float)
    rows.append(dict(setup=s, family=('GEN' if s.startswith('GEN') else s.split('-')[0]), first_live=lv.date.min(),
                     rep_sessions=len(parts), rep_active_days=int((x.groupby('day').size() > 0).sum()) if len(x) else 0,
                     rep_n=len(x), rep_avg=x.r.mean() if len(x) else np.nan,
                     rep_wob=((x.r.sum() - dr.max()) / len(x)) if len(x) > 1 else np.nan,
                     rep_per_sess=len(x) / max(1, len(parts)),
                     live_first30_n=len(f30), live_first30_avg=f30.r.mean(), live_first30_days=f30.date.nunique(),
                     live_all_n=len(lv), live_all_avg=lv.r.mean(), live_later_n=len(later), live_later_avg=later.r.mean() if len(later) else np.nan,
                     live_per_sess=len(lv) / max(1, t[(t.date >= lv.date.min())].date.nunique())))
R = pd.DataFrame(rows)
R.to_csv(W + 'neverlive_vs_live.csv', index=False)
print(R[['setup', 'rep_sessions', 'rep_n', 'rep_avg', 'live_first30_avg', 'live_all_avg', 'live_all_n']].round(3).to_string())
def stats(df, a, b, label):
    df = df[[a, b]].dropna()
    if len(df) < 5:
        print(label, 'n', len(df)); return {}
    rho = st.spearmanr(df[a], df[b])[0]
    bs = [st.spearmanr(*df.sample(len(df), replace=True, random_state=i).T.values)[0] for i in range(1000)]
    out = dict(compare=label, setups=len(df), spearman=round(rho, 3), ci=(round(np.nanpercentile(bs, 2.5), 2), round(np.nanpercentile(bs, 97.5), 2)),
               sign_hit=round(((df[a] > 0) == (df[b] > 0)).mean(), 3), naive_neg=round((df[b] <= 0).mean(), 3),
               mean_src=round(df[a].mean(), 3), mean_live=round(df[b].mean(), 3), bias=round((df[a] - df[b]).mean(), 3),
               mae=round((df[a] - df[b]).abs().mean(), 3), mae_flat_prior=round((-0.10 - df[b]).abs().mean(), 3))
    print(out); return out
q = R[R.rep_n >= 10]
res = [stats(q, 'rep_avg', 'live_first30_avg', 'replay pre-admission vs live first 30'),
       stats(q, 'rep_avg', 'live_all_avg', 'replay pre-admission vs live all to date'),
       stats(q[q.live_later_n >= 20], 'rep_avg', 'live_later_avg', 'replay pre-admission vs live after first 30'),
       stats(q[q.live_later_n >= 20], 'live_first30_avg', 'live_later_avg', 'live first 30 vs live after first 30 (same setups)')]
R['clean'] = R.setup.str.startswith('GEN-2611') | R.setup.str.startswith('GEN-2612') | R.setup.str.startswith('GEN-POD') | (R.setup.str.startswith('GEN-2610') & ~R.setup.str.contains('-WB'))
for lab, sub in [('GEN new (selection data ends 2026-10-07: clean forward test)', q[q.setup.isin(R[R.clean].setup)]), ('tuned copies WB/RQa/ULT (selection may overlap replayed sessions)', q[q.setup.isin(R[~R.clean].setup)])]:
    res.append(stats(sub, 'rep_avg', 'live_first30_avg', lab + ': vs live first 30'))
    res.append(stats(sub, 'rep_avg', 'live_all_avg', lab + ': vs live all'))
R.to_csv(W + 'neverlive_vs_live.csv', index=False)
f = R[['rep_per_sess', 'live_per_sess']].dropna()
print('activity spearman (trades/session replay vs live)', round(st.spearmanr(f.rep_per_sess, f.live_per_sess)[0], 3), len(f))
json.dump([r for r in res if r], open(W + 'neverlive_summary.json', 'w'), indent=1, default=str)
