"""FT2 shared dataset: decision-point (k = 15 / 20 live sessions) vetting panel.

Educational only - not financial advice. Research only: no config / rule / setup change, no orders.
Inputs  : f96/shared (features.csv point-in-time, LOCKED full live + shadow lots), Session replay as-live cache rruns/aslive.
Outputs : ft2/shared (see README.md). Locked block 2024-11-01..2025-02-28 never read (no source here touches it).
"""
import sys, os, glob, json, re, math
import numpy as np, pandas as pd

P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad'
F96 = P + '/f96/shared'
O = P + '/ft2/shared'
CODE = P + '/ft2/wt_code'
sys.path.insert(0, CODE)
from mcf.analytics.robust import wo_top_days, day_t
from mcf.config import load_config
from mcf.costs import cost_r_lr8

SEED = 20261220
KS = (15, 20)
WS = (28, 33, 35)
FRAC = 0.35
os.makedirs(O + '/LOCKED', exist_ok=True)

# ------------------------------------------------------------------ lots
L = pd.read_parquet(F96 + '/LOCKED/live_lots_full.parquet')
SH = pd.read_parquet(F96 + '/LOCKED/shadow_lots_full.parquet')
for X in (L, SH):
    X['side'] = X['side'].map({1: 'long', -1: 'short'}).fillna(X['side'].astype(str))
    X['date'] = X['date'].astype(str).str[:10]
L = L.sort_values(['date', 'entry_time']).reset_index(drop=True)

# Session replay (as-live cache, calibrated params_v2, 9 accounts, Graveyard not replayed), 11-17..12-18
cfg = load_config()
rp = []
for f in sorted(glob.glob(P + '/rruns/aslive/*/*/trades.csv.gz')):
    acct = f.split('/')[-3]
    t = pd.read_csv(f)
    if not len(t):
        continue
    t['account'] = acct
    rp.append(t)
RP = pd.concat(rp, ignore_index=True)
RP = RP[RP.exit_time.notna()].copy()
RP['date'] = RP['date'].astype(str).str[:10]
RP['r'] = cost_r_lr8(RP, cfg).astype(float)
RP = RP[RP.r.notna()]
RP['entry_min'] = RP['entry_time'].astype(str).str[:16]
n0 = len(RP)
RP = RP.drop_duplicates(['strategy', 'symbol', 'date', 'entry_min'])
RP['side'] = RP['side'].map({1: 'long', -1: 'short'}).fillna(RP['side'].astype(str))
RP = RP[['strategy', 'symbol', 'side', 'date', 'entry_time', 'exit_time', 'exit_reason', 'r_multiple', 'r', 'mae_r', 'mfe_r', 'account']].reset_index(drop=True)
print('replay lots', n0, 'dedup', len(RP), RP.date.min(), RP.date.max(), 'setups', RP.strategy.nunique())


def rec(g):
    """Record stats for a lot frame (R after LR8 costs). Session = active day."""
    if not len(g):
        return dict(n=0, days=0, avg=np.nan, tot=0.0, wo_best=np.nan, wo_top2=np.nan, day_t=np.nan, best_share=np.nan, green=np.nan)
    d = g.groupby('date').r.agg(['size', 'sum'])
    days = {k: [int(v['size']), float(v['sum'])] for k, v in d.iterrows()}
    n = len(g); tot = float(g.r.sum())
    wo = wo_top_days(days, 1); wo2 = wo_top_days(days, 2)
    return dict(n=n, days=len(d), avg=tot / n, tot=tot,
                wo_best=wo if wo is not None else np.nan, wo_top2=wo2 if wo2 is not None else np.nan,
                day_t=day_t((d['sum'] / d['size']).tolist()) if len(d) > 2 else np.nan,
                best_share=d['sum'].max() / tot if tot > 0 else np.nan, green=(d['sum'] > 0).mean())


def tier(avg, wo):
    """Pre-registered tiers (owner 12-20): REMOVE wo_best <= -0.05; LEVERAGE wo_best > +0.03 and avg > 0; else CONTINUE."""
    if not (wo == wo):
        wo = avg  # 1-session window: no 'without best day' -> use avg (flagged by days column)
    if not (avg == avg):
        return np.nan
    if wo <= -0.05:
        return 'REMOVE'
    if wo > 0.03 and avg > 0:
        return 'LEVERAGE'
    return 'CONTINUE'


def shrunk(n, avg):
    """C3-BAR2 shrunk estimate n/(n+150)*avg + 150/(n+150)*(-0.10)."""
    return n / (n + 150) * avg + 150 / (n + 150) * (-0.10) if n else -0.10


# ------------------------------------------------------------------ groups (f96 rule: twins / copies together)
def group(s):
    if s.startswith('GEN-'):
        m = re.match(r'(GEN-\d{6}-\d+)', s); return m.group(1) if m else s
    b = re.sub(r'(-WB\d+|-FD|-RQa|-R2A|-lowvol)+', '', s.replace('-FD-', '-'))
    tok = b.split('-')[0]
    tok = {'RW6G1': 'RW6', 'NS3V1': 'NS3', 'RW3S': 'RW3'}.get(tok, tok)
    if tok in ('heat_fade_short', 'heat_fade_long', 'exhaustion_short'):
        tok = 'heat'
    return tok


sessions = {s: sorted(g.date.unique()) for s, g in L.groupby('strategy')}
side = L.groupby('strategy').side.agg(lambda x: x.mode()[0])
ntot = pd.Series({s: len(v) for s, v in sessions.items()})

# ------------------------------------------------------------------ labels
lab = []
for s, g in L.groupby('strategy'):
    ds = sessions[s]
    if len(ds) < min(WS):
        continue
    row = dict(setup=s, side=side[s], group=group(s), live_start=ds[0], sessions_total=len(ds), trades_total=len(g),
               panel28=int(len(ds) >= 28), panel33=int(len(ds) >= 33), panel35=int(len(ds) >= 35))
    for k in KS:
        row[f'k{k}_date'] = ds[k - 1]
        for W in WS:
            if len(ds) < W:
                continue
            fut = g[(g.date > ds[k - 1]) & (g.date <= ds[W - 1])]
            full = g[g.date <= ds[W - 1]]
            for nm, fr in (('fut', fut), ('full', full)):
                r = rec(fr)
                p = f'k{k}_w{W}_{nm}_' if nm == 'fut' else f'w{W}_full_'
                if nm == 'full' and k != KS[0]:
                    continue
                for kk in ('n', 'days', 'avg', 'wo_best', 'tot', 'wo_top2', 'day_t', 'best_share', 'green'):
                    row[p + kk] = r[kk]
                row[p + 'tier'] = tier(r['avg'], r['wo_best'])
            row[f'k{k}_w{W}_fut_end'] = ds[W - 1]
    lab.append(row)
LAB = pd.DataFrame(lab).set_index('setup')

# ------------------------------------------------------------------ split (grouped, stratified side x tier, ~35% TEST)
# Stage 1: groups with a >= 33-session setup, stratum = majority side x majority k15->33 future tier of their >=33 members
#          (tie -> rarer tier). Stage 2: remaining groups with a 28-32 setup, stratum by k15->28 tier. Every other group TRAIN.
# Within a stratum, groups already held out in F96 (never open beyond 5 sessions to the earlier swarm) are taken first,
# then seeded-random order; groups are added while the stratum's TEST count stays <= FRAC*n + 0.5, then a largest-
# remainder top-up so the stage reaches round(FRAC*n) when a fitting group exists.
f96split = pd.read_csv(F96 + '/split.csv').set_index('setup')
f96test_groups = set(f96split.group[f96split.split == 'TEST'])
rng = np.random.default_rng(SEED)
assign = {}
RANK = {'LEVERAGE': 0, 'CONTINUE': 1, 'REMOVE': 2}  # rarer first on ties


def stage(mask, tcol):
    P_ = LAB[mask & ~LAB.group.isin(list(assign))]
    rows = []
    for gname, gg in P_.groupby('group'):
        sd = gg.side.value_counts(); sd = sd.index[0] if (len(sd) == 1 or sd.iloc[0] > sd.iloc[1]) else 'short'
        tc = gg[tcol].value_counts()
        top = tc[tc == tc.max()].index.tolist(); tr = sorted(top, key=lambda x: RANK[x])[0]
        rows.append(dict(group=gname, n=len(gg), stratum=f'{sd}|{tr}', f96=int(gname in f96test_groups)))
    G = pd.DataFrame(rows)
    total = G.n.sum(); target_total = int(round(FRAC * total))
    picked = 0; plan = []
    for st, gg in G.groupby('stratum'):
        order = list(gg.sample(frac=1, random_state=int(rng.integers(1e9))).sort_values('f96', ascending=False, kind='stable').itertuples())
        lim = FRAC * gg.n.sum() + 0.5; cum = 0
        for r_ in order:
            if cum + r_.n <= lim:
                assign[r_.group] = 'TEST'; cum += r_.n
            else:
                assign[r_.group] = 'TRAIN'
        picked += cum; plan.append((st, int(gg.n.sum()), cum))
    # top-up to round(FRAC*total): largest remainder (stratum with the biggest deficit vs FRAC*n first), group must fit
    while picked < target_total:
        cand = G[(G.group.map(assign) == 'TRAIN') & (G.n <= target_total - picked)]
        if not len(cand):
            break
        Gi = G.set_index('group')
        deficit = {st: FRAC * tot - sum(Gi.n[g_] for g_ in Gi.index if Gi.stratum[g_] == st and assign[g_] == 'TEST')
                   for st, tot in G.groupby('stratum').n.sum().items()}
        cand = cand.assign(dfc=cand.stratum.map(deficit)).sort_values(['dfc', 'f96'], ascending=[False, False], kind='stable')
        g0 = cand.iloc[0]; assign[g0.group] = 'TEST'; picked += g0.n
    return G, plan, total, picked


G1, plan1, tot1, pick1 = stage(LAB.panel33 == 1, 'k15_w33_fut_tier')
G2, plan2, tot2, pick2 = stage(LAB.panel28 == 1, 'k15_w28_fut_tier')
LAB['split'] = [assign.get(g, 'TRAIN') for g in LAB.group]
test_groups = sorted(g for g, v in assign.items() if v == 'TEST')
print('stage1', plan1, tot1, pick1); print('stage2', plan2, tot2, pick2); print('TEST groups', test_groups)

# ------------------------------------------------------------------ inputs at k (point-in-time)
FEAT = pd.read_csv(F96 + '/features.csv').set_index('setup')
FEAT = FEAT.drop(columns=[c for c in ('group',) if c in FEAT])
allsetups = sorted(sessions)
group_of = {s: group(s) for s in allsetups}
split_of = {s: ('TEST' if group_of[s] in test_groups else 'TRAIN') for s in allsetups}


def early(g, ds, k):
    dk = ds[k - 1]; h = g[g.date <= dk]; r = rec(h); out = {}
    for kk in ('n', 'days', 'avg', 'tot', 'wo_best', 'wo_top2', 'day_t', 'best_share', 'green'):
        out[f'lv_{kk}'] = r[kk]
    out['lv_tps'] = r['n'] / k
    out['lv_win'] = (h.r > 0).mean()
    out['lv_mae'] = h.mae_r.mean(); out['lv_mfe'] = h.mfe_r.mean()
    out['lv_gross_avg'] = h.r_multiple.mean(); out['lv_cost_r'] = (h.r_multiple - h.r).mean()
    out['lv_slip_bps_med'] = h.slip_bps.median(); out['lv_spread_bps_med'] = h.spread_bps.median()
    er = h.exit_reason.astype(str)
    out['lv_target_share'] = er.str.contains('target').mean(); out['lv_stop_share'] = er.str.contains('stop').mean()
    out['lv_cal_days'] = (pd.Timestamp(dk) - pd.Timestamp(ds[0])).days
    half = ds[(k // 2) - 1]
    a1 = h[h.date <= half]; a2 = h[h.date > half]
    out['lv_avg_first_half'] = a1.r.mean() if len(a1) else np.nan
    out['lv_avg_second_half'] = a2.r.mean() if len(a2) else np.nan
    l5 = h[h.date > ds[k - 6]] if k > 5 else h
    out['lv_avg_last5'] = l5.r.mean() if len(l5) else np.nan
    dm = h.groupby('date').r.mean()
    out['lv_day_sd'] = dm.std(); out['lv_worst_day_r'] = h.groupby('date').r.sum().min(); out['lv_best_day_r'] = h.groupby('date').r.sum().max()
    out['lv_n_accounts'] = h.account.nunique()
    out['lv_share_after_1202'] = np.mean([d >= '2026-12-02' for d in ds[:k]])  # ARENA-U2 (-2R per-setup stop) sessions
    # baselines
    out['b1_tier'] = tier(r['avg'], r['wo_best'])
    out['b1_pred_avg'] = r['avg']
    sh = shrunk(r['n'], r['avg'])
    out['b3_shrunk'] = sh
    out['b3_tier'] = 'REMOVE' if sh <= -0.05 else ('LEVERAGE' if (sh > 0.03 and r['avg'] > 0) else 'CONTINUE')
    out['b3_pred_avg'] = sh
    return out


RPg = dict(tuple(RP.groupby('strategy'))); SHg = dict(tuple(SH.groupby('strategy')))
cuts = {}
for k in KS:
    rows = []
    for s in allsetups:
        ds = sessions[s]
        if len(ds) < k:
            continue
        g = L[L.strategy == s]; dk = ds[k - 1]
        row = dict(setup=s, k=k, k_date=dk, split=split_of[s], group=group_of[s], sessions_total_ge28=int(len(ds) >= 28),
                   panel33=int(len(ds) >= 33), panel35=int(len(ds) >= 35))
        row.update(early(g, ds, k))
        for X, pre, D in ((RP, 'rp', RPg), (SH, 'sh', SHg)):
            h = D.get(s, X.iloc[0:0]); h = h[h.date <= dk]; r = rec(h)
            row.update({f'{pre}_n': r['n'], f'{pre}_days': r['days'], f'{pre}_avg': r['avg'], f'{pre}_wo_best': r['wo_best'],
                        f'{pre}_tot': r['tot'], f'{pre}_first': h.date.min() if len(h) else np.nan})
            # same-session comparison with live (sessions on/before day k where both traded)
            if len(h):
                both = sorted(set(h.date) & set(ds[:k]))
                lv = g[g.date.isin(both)]; hh = h[h.date.isin(both)]
                row[f'{pre}_same_days'] = len(both)
                row[f'{pre}_same_live_n'] = len(lv); row[f'{pre}_same_n'] = len(hh)
                row[f'{pre}_same_live_avg'] = lv.r.mean() if len(lv) else np.nan
                row[f'{pre}_same_avg'] = hh.r.mean() if len(hh) else np.nan
        rows.append(row)
    I = pd.DataFrame(rows).set_index('setup')
    # rename the sessions_total flag: inputs must not carry the label horizon beyond panel membership flags
    I = I.rename(columns={'sessions_total_ge28': 'panel28'})
    I = I.join(FEAT.drop(columns=[c for c in FEAT.columns if c in I.columns]), how='left')
    I.to_csv(O + f'/inputs_k{k}.csv')
    cuts[k] = I['k_date']
    print('inputs', k, I.shape, 'panel33', int(I.panel33.sum()), 'rp coverage panel33', int(((I.panel33 == 1) & (I.rp_n > 0)).sum()),
          'sh coverage panel33', int(((I.panel33 == 1) & (I.sh_n > 0)).sum()))

# ------------------------------------------------------------------ open lots (k-specific): TEST-group setups cut
for k in KS:
    # each TEST-group setup: own k-th live date if it has >= k sessions; members with < k sessions: group's earliest TEST k-date
    gmin = {}
    for s in allsetups:
        if split_of[s] == 'TEST' and len(sessions[s]) >= k:
            gmin[group_of[s]] = min(gmin.get(group_of[s], '9999'), sessions[s][k - 1])
    def cut_of(s):
        if split_of[s] != 'TEST':
            return '9999'
        if len(sessions.get(s, [])) >= k:
            return sessions[s][k - 1]
        return gmin.get(group_of.get(s, group(s)), '0000')
    for X, nm in ((L, 'live'), (SH, 'shadow'), (RP, 'replay')):
        c = X.strategy.map(lambda s: cut_of(s) if s in split_of else ('9999' if group(s) not in test_groups else gmin.get(group(s), '0000')))
        X[X.date <= c].to_parquet(O + f'/{nm}_lots_open_k{k}.parquet', index=False)
L.to_parquet(O + '/LOCKED/live_lots_full.parquet', index=False)
SH.to_parquet(O + '/LOCKED/shadow_lots_full.parquet', index=False)
RP.to_parquet(O + '/LOCKED/replay_lots_full.parquet', index=False)

# ------------------------------------------------------------------ labels out
LAB.index.name = 'setup'
lc = [c for c in LAB.columns if c not in ('panel28',)] + ['panel28']
LAB[LAB.split == 'TRAIN'][lc].to_csv(O + '/labels_train.csv')
LAB[LAB.split == 'TEST'][lc].to_csv(O + '/LOCKED/labels_test.csv')
pd.DataFrame({'setup': allsetups, 'group': [group_of[s] for s in allsetups], 'split': [split_of[s] for s in allsetups],
              'panel28': [int(len(sessions[s]) >= 28) for s in allsetups], 'panel33': [int(len(sessions[s]) >= 33) for s in allsetups],
              'panel35': [int(len(sessions[s]) >= 35) for s in allsetups]}).to_csv(O + '/split.csv', index=False)

# ------------------------------------------------------------------ summary + baselines (TRAIN in the open, TEST locked)
I15 = pd.read_csv(O + '/inputs_k15.csv').set_index('setup'); I20 = pd.read_csv(O + '/inputs_k20.csv').set_index('setup')
INP = {15: I15, 20: I20}
summ = dict(built='2026-12-20', lots_live=len(L), lots_shadow=len(SH), lots_replay=len(RP), setups=len(allsetups),
            test_groups=test_groups, seed=SEED)
for W in WS:
    p = LAB[LAB[f'panel{W}'] == 1]
    summ[f'n_ge{W}'] = len(p); summ[f'split_ge{W}'] = p.split.value_counts().to_dict()
    summ[f'side_ge{W}'] = {f'{a}|{b}': int(v) for (a, b), v in p.groupby(['split', 'side']).size().items()}
    for k in KS:
        summ[f'tiers_k{k}_w{W}_all'] = p[f'k{k}_w{W}_fut_tier'].value_counts().to_dict()
        summ[f'tiers_k{k}_w{W}_train'] = p[p.split == 'TRAIN'][f'k{k}_w{W}_fut_tier'].value_counts().to_dict()
    summ[f'tiers_full_w{W}_all'] = p[f'w{W}_full_tier'].value_counts().to_dict()
json.dump(summ, open(O + '/summary.json', 'w'), indent=1, default=str)
print(json.dumps(summ, indent=1, default=str))
