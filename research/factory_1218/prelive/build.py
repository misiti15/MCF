"""FAC1218 prelive: pre-live feature table for every setup with >= 30 live trades (report only).
Live targets from bt_vs_live/live_per_setup.csv (all 10 accounts, run 1, LR8 R, identical signals once).
Educational only - not financial advice."""
import glob, re, sys
import numpy as np, pandas as pd, yaml

S = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218'
C, W = S + '/code', S + '/work'
L = pd.read_csv(W + '/bt_vs_live/live_per_setup.csv')
T = pd.read_parquet(W + '/bt_vs_live/live_trades.parquet')
BT = pd.read_csv(W + '/bt_vs_live/bt_per_setup.csv')
SC = pd.read_csv(W + '/bt_vs_live/screen_src.csv')

# ---- config blocks (first full block found; prefer non-graveyard)
blocks = {}
files = sorted(glob.glob(C + '/config/account_*.yaml'), key=lambda f: 'graveyard' in f) + [C + '/config/default.yaml']
for f in files:
    d = yaml.safe_load(open(f))
    for sec, st in d.items():
        if isinstance(st, dict):
            for k, v in st.items():
                if isinstance(v, dict) and ('module' in v or 'type' in v) and k not in blocks:
                    blocks[k] = v
names = yaml.safe_load(open(C + '/config/setup_names.yaml')) or {}

def fam_group(s, fam):
    if fam == 'GEN': return 'GEN'
    for p in ('CWT', 'NM', 'L3', 'ULT', 'RW', 'MF', 'NS', 'ST'):
        if s.startswith(p): return p
    return 'OTHER'  # heat / exhaustion / orb / momentum / LIQ / SR

def hhmm2min(x):
    x = int(x); return (x // 100) * 60 + x % 100 - 570

KW = {
    'mech_fail': r'fail|ORBfail',
    'mech_gap': r'gap|Gap',
    'mech_vwap': r'vwap|VWAP',
    'mech_revert': r'dip|oversold|bounce|flush|fade|exhaust|heat|rsi5pop|rsi5hi|pop|RSI2le|RSI14le|BearDiv|UpWick|stretch|reclaim',
    'mech_mom': r'NewHOD|NewLOD|brk|break|mom|up3|slope|MACD|EMA|Ret15m|pdbrk|orb20',
    'mech_flow': r'flowsell|flow',
}

rows = []
fd = T.groupby('strategy')['date'].min()
for _, r in L.iterrows():
    s = r.setup; b = blocks.get(s, {}); gen = b.get('gen') or {}; spec = gen.get('spec') or {}
    what = str((names.get(s) or {}).get('what', '')) if isinstance(names.get(s), dict) else ''
    txt = s + ' ' + what
    tags = [str(t) for t in (b.get('tags') or [])]
    win = b.get('window') or [np.nan, np.nan]
    ctx = set(map(str, b.get('context') or []))
    geom = spec.get('geom') or b.get('geom')
    if not geom:
        m = re.search(r'(holdtr|hold|t1s1|t05s1|t1s05|t05s05)', s)
        geom = m.group(1) if m else 'other'
    if geom not in ('t1s1', 't05s1', 'hold', 'holdtr'): geom = 'other'
    # parent
    parent = None
    if isinstance(b.get('workbench'), dict): parent = b['workbench'].get('parent')
    for t in tags:
        if t.startswith('parent:') and not parent: parent = t[7:].strip()
    if not parent:
        for suf in (r'-WB\d+$', r'-FD$', r'-RQa$', r'-R2A$'):
            p2 = re.sub(suf, '', s)
            if p2 != s and p2 in fd.index: parent = p2; break
    is_wb = bool(re.search(r'-WB\d+', s)) or 'workbench' in b
    is_fd = s.endswith('-FD') or '-FD-' in s
    route = ('GEN' if (r.family == 'GEN' and not is_wb) else 'WB' if is_wb else 'FD' if is_fd else
             'LEGACY' if b.get('type') in ('heat', 'classic') or s in ('orb20_a', 'intraday_momentum') else 'LAB')
    # parent live record strictly before this setup's first live day (pre-live knowable)
    par_n = par_avg = np.nan
    if parent and parent in fd.index:
        pt = T[(T.strategy == parent) & (T.date < fd[s])]
        if len(pt):
            par_n = len(pt); par_avg = pt.r.mean()
    gate_txt = s
    row = dict(setup=s, family=r.family, fgroup=fam_group(s, r.family), side=r.side, route=route,
               live_n=r.live_n, live_days=r.live_days, live_avg=r.live_avg, live_wo_best=r.live_wo_best,
               live_day_t=r.live_day_t, first=r['first'],
               w_lo=hhmm2min(win[0]) if win[0] == win[0] else np.nan,
               w_len=(hhmm2min(win[1]) - hhmm2min(win[0])) if win[0] == win[0] else np.nan,
               geom=geom, refire=float(bool(b.get('refire'))),
               log_adv=np.log10(float(b.get('min_adv') or 1e6) + 1),
               g_spy=float('spy_fo' in ctx or bool(re.search(r'SPY(gt|lt|up|dn)', s))),
               g_qqq=float('qqq_fo' in ctx or bool(re.search(r'QQQ(gt|lt|up|dn)', s))),
               g_breadth=float(bool({'breadth', 'breadth_open'} & ctx) or bool(re.search(r'BR(vw|op)', s))),
               g_prefilter=float(bool(b.get('prefilter')) or bool(b.get('gate'))),
               time_stop=float(bool(b.get('time_stop_min'))),
               symbols_list=float(bool(b.get('symbols') or b.get('pin_symbols'))),
               has_parent=float(par_n == par_n), par_n=par_n, par_avg=par_avg,
               debatable=float('debatable' in tags))
    for k, pat in KW.items(): row[k] = float(bool(re.search(pat, txt, re.I if k != 'mech_gap' else 0)))
    sc = (gen.get('screen') or {})
    row.update(scr_avg=(sc.get('all') or {}).get('exp_r', np.nan), scr_t=(sc.get('all') or {}).get('t', np.nan),
               scr_valid=(sc.get('valid') or {}).get('exp_r', np.nan), scr_tier1=float(bool(sc.get('tier1'))) if sc else np.nan,
               scr_score=sc.get('score', np.nan), scr_overlap=sc.get('max_overlap', np.nan),
               scr_per_day=sc.get('per_day', np.nan), scr_excess=sc.get('excess_valid', np.nan),
               scr_ntried=sc.get('n_tried_in_run', np.nan))
    rows.append(row)
F = pd.DataFrame(rows)
F = F.merge(BT[['setup', 'bt_n', 'bt_avg', 'bt_avg_2xcost', 'bt_wo_best', 'bt_cost', 'bt_per_day', 'bt_t']], on='setup', how='left')
F['pre_freq'] = F['bt_per_day'].fillna(F['scr_per_day'])
F.to_csv(W + '/prelive/features.csv', index=False)
print(F.shape); print(F.route.value_counts()); print(F.fgroup.value_counts()); print(F.geom.value_counts())
print(F[['g_spy', 'g_qqq', 'g_breadth', 'has_parent', 'debatable'] + list(KW)].mean().round(2))
print('bt cover', F.bt_avg.notna().sum(), 'scr cover', F.scr_avg.notna().sum(), 'freq cover', F.pre_freq.notna().sum(),
      'win cover', F.w_lo.notna().sum(), 'blocks missing', (~F.setup.isin(blocks)).sum())
