"""Pre-seat feature table for all 326 seated setups (accel prescreen). Adapted from FAC1218 prelive/build.py.
Uses no labels. Educational only - not financial advice."""
import glob, re, sys, os
import numpy as np, pandas as pd, yaml
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
v = truth.verdicts()[['setup', 'family', 'side', 'first_seat', 'group', 'part']]
_, T = truth.load()
BT = pd.read_csv(H + '/_prior/bt_per_setup.csv')
blocks = {}
for f in sorted(glob.glob(H + '/_code/config/account_*.yaml'), key=lambda f: 'graveyard' in f) + [H + '/_code/config/default.yaml']:
    d = yaml.safe_load(open(f))
    for sec, st in d.items():
        if isinstance(st, dict):
            for k, x in st.items():
                if isinstance(x, dict) and ('module' in x or 'type' in x) and k not in blocks:
                    blocks[k] = x
def fam_group(s, fam):
    if fam == 'GEN' or s.startswith('GEN'): return 'GEN'
    for p in ('CWT', 'NM', 'L3', 'ULT', 'RW', 'MF', 'NS', 'ST'):
        if s.startswith(p): return p
    return 'OTHER'
def hm(x): x = int(x); return (x // 100) * 60 + x % 100 - 570
fd = T.groupby('setup')['date'].min()
T['fg'] = [fam_group(s, f) for s, f in zip(T.setup, T.family)]
grp = dict(zip(v.setup, v.group))
T['group'] = T.setup.map(grp)
rows = []
for _, r in v.iterrows():
    s = r.setup; b = blocks.get(s, {}); gen = b.get('gen') or {}; spec = gen.get('spec') or {}
    tags = [str(t) for t in (b.get('tags') or [])]
    win = b.get('window') or [np.nan, np.nan]
    ctx = set(map(str, b.get('context') or []))
    geom = spec.get('geom') or b.get('geom')
    if not geom:
        m = re.search(r'(holdtr|hold|t1s1|t05s1|t1s05|t05s05)', s); geom = m.group(1) if m else 'other'
    if geom not in ('t1s1', 't05s1', 'hold', 'holdtr'): geom = 'other'
    parent = None
    if isinstance(b.get('workbench'), dict): parent = b['workbench'].get('parent')
    for t in tags:
        if t.startswith('parent:') and not parent: parent = t[7:].strip()
    if not parent:
        for suf in (r'-WB\d+$', r'-FD$', r'-RQa$', r'-R2A$'):
            p2 = re.sub(suf, '', s)
            if p2 != s and p2 in fd.index: parent = p2; break
    first = r.first_seat
    par_n = par_avg = np.nan
    if parent and parent in fd.index:
        pt = T[(T.setup == parent) & (T.date < first)]
        if len(pt): par_n, par_avg = len(pt), pt.r.mean()
    fg = fam_group(s, r.family)
    sib = T[(T.fg == fg) & (T.side == r.side) & (T.group != r.group) & (T.date < first)]
    sc = gen.get('screen') or {}
    w0 = win[0] if win and win[0] == win[0] else None
    rows.append(dict(setup=s, part=r.part, group=r.group, fgroup=fg, side=r.side, has_block=s in blocks, first_seat=first,
        w_lo=hm(w0) if w0 is not None else np.nan, geom=geom, refire=float(bool(b.get('refire'))),
        log_adv=np.log10(float(b.get('min_adv') or 1e6) + 1),
        g_spy=float('spy_fo' in ctx), g_qqq=float('qqq_fo' in ctx), g_breadth=float(bool({'breadth', 'breadth_open'} & ctx)),
        g_prefilter=float(bool(b.get('prefilter')) or bool(b.get('gate'))), time_stop=float(bool(b.get('time_stop_min'))),
        par_n=par_n, par_avg=par_avg, sib_n=len(sib), sib_avg=sib.r.mean() if len(sib) else np.nan,
        scr_avg=(sc.get('all') or {}).get('exp_r', np.nan), scr_valid=(sc.get('valid') or {}).get('exp_r', np.nan),
        scr_t=(sc.get('all') or {}).get('t', np.nan)))
F = pd.DataFrame(rows).merge(BT[['setup', 'bt_n', 'bt_avg', 'bt_avg_2xcost', 'bt_cost']], on='setup', how='left')
F['late'] = (F.w_lo >= 210).astype(float); F['open'] = (F.w_lo <= 60).astype(float)
F.to_csv(H + '/features.csv', index=False)
print(F.shape, 'blocks', F.has_block.sum(), 'bt', F.bt_avg.notna().sum(), 'scr', F.scr_valid.notna().sum(),
      'sib>=100', (F.sib_n >= 100).sum(), 'parent', F.par_n.notna().sum(), 'w_lo', F.w_lo.notna().sum())
print(F.geom.value_counts().to_dict(), F.fgroup.value_counts().to_dict())
