"""Skeptic backtest of Asia-open first-15m-IFVG gold strategy. Educational only - not financial advice."""
import numpy as np, pandas as pd, itertools, json, sys, datetime as dt

D = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/'
OUT = D + 'skeptic/'
TICK = 0.1
COMM = 0.05  # pts per side ($0.50 / $10)
LOCK0, LOCK1 = dt.date(2024, 11, 1), dt.date(2025, 2, 28)


def load(fn):
    df = pd.read_csv(D + 'data/' + fn)
    t = pd.to_datetime(df.ts_et.str[:19])
    df['t'] = t
    df['sess'] = (t + pd.Timedelta(hours=6)).dt.date
    df = df[~df.sess.between(LOCK0, LOCK1)].reset_index(drop=True)
    return df


m15 = load('gold_15m.csv')
m1 = load('gold_1m.csv')
O, H, L, C = (m15[c].values for c in ['open', 'high', 'low', 'close'])
T15 = m15.t.values
tr = np.maximum(H[1:], C[:-1]) - np.minimum(L[1:], C[:-1])
tr = np.r_[H[0] - L[0], tr]
ATR = pd.Series(tr).rolling(14).mean().shift(1).values  # known before bar
o1, h1, l1, c1 = (m1[c].values for c in ['open', 'high', 'low', 'close'])
T1 = m1.t.values
S1 = m1.sess.values

sess15 = m15.sess.values
sessions = sorted(set(sess15))
# index ranges
s15 = {}
for i, s in enumerate(sess15):
    s15.setdefault(s, [i, i])[1] = i
s1i = {}
for i, s in enumerate(S1):
    s1i.setdefault(s, [i, i])[1] = i


def hour_of(t):
    t = pd.Timestamp(t)
    return t.hour + t.minute / 60


def deadline_ts(sess, dl):
    # dl hour ET: 0, 3, 8 -> on session date (sessions start prior evening 18:00)
    return np.datetime64(dt.datetime.combine(sess, dt.time(dl, 0)))


def end_ts(sess):
    return np.datetime64(dt.datetime.combine(sess, dt.time(16, 55)))


def rnd(x):
    return np.round(x / TICK) * TICK


def resolve(sess, i_start, side, entry_sig, stop, extra, optimistic=False, entry_min=False):
    """walk 1m bars from index i_start; return R, outcome, ambiguous flag"""
    risk = abs(entry_sig - stop)
    slip = TICK * (1 + extra)
    fill = entry_sig + side * slip
    tgt = rnd(entry_sig + side * risk)
    e = end_ts(sess)
    a = s1i[sess][1]
    amb = 0
    for k in range(i_start, a + 1):
        if T1[k] > e:
            k -= 1
            break
        hs = (l1[k] <= stop) if side > 0 else (h1[k] >= stop)
        ht = (h1[k] >= tgt + TICK) if side > 0 else (l1[k] <= tgt - TICK)
        if entry_min and k == i_start:
            ht = False
        if hs and ht:
            amb = 1
            if optimistic:
                hs = False
        if hs:
            px = stop - side * slip
            return (side * (px - fill) - 2 * COMM) / risk, 'L', amb
        if ht:
            return (side * (tgt - fill) - 2 * COMM) / risk, 'W', amb
    k = min(k, a)
    px = c1[k] - side * slip
    return (side * (px - fill) - 2 * COMM) / risk, 'T', amb


def find_signal(sess, gap, inv, mg, sel, stp, dl):
    a, b = s15[sess]
    start = a
    # require first bar >= 18:00 prior day (always true by session def)
    dts = deadline_ts(sess, dl)
    gaps = []  # (c3 idx, dir(+1 bull), bottom, top, far_edge)
    first_gap_done = False
    for j in range(start, b + 1):
        if T15[j] + np.timedelta64(15, 'm') > dts:
            return None
        # 1) check inversion of existing gaps on bar j
        if gaps:
            hits = []
            for g in gaps:
                ci, d, far = g[0], g[1], g[4]
                if j <= ci:
                    continue
                if inv == 'close':
                    ok = (C[j] < far) if d > 0 else (C[j] > far)
                else:
                    ok = (L[j] <= far - TICK) if d > 0 else (H[j] >= far + TICK)
                if ok:
                    hits.append(g)
            if hits:
                g = max(hits, key=lambda x: x[0])
                return build(sess, g, j, inv, stp)
        # 2) does bar j complete a new gap?
        if j - 2 < 0 or (sel == 'B' and first_gap_done):
            continue
        i1 = j - 2
        if (T15[j] - T15[i1]) > np.timedelta64(4, 'D'):
            continue
        if gap == 'wick':
            bull = L[j] > H[i1]; bear = H[j] < L[i1]
            lo_b, hi_b = H[i1], L[j]
            lo_s, hi_s = H[j], L[i1]
        else:
            bt1, bb1 = max(O[i1], C[i1]), min(O[i1], C[i1])
            bt3, bb3 = max(O[j], C[j]), min(O[j], C[j])
            bull = bb3 > bt1; bear = bt3 < bb1
            lo_b, hi_b = bt1, bb3
            lo_s, hi_s = bt3, bb1
        thr = mg * ATR[j] if mg > 0 else 0
        if np.isnan(thr):
            thr = 0
        if bull and hi_b - lo_b > thr:
            gaps.append((j, +1, lo_b, hi_b, lo_b, i1))  # far edge for inversion = bottom
            first_gap_done = True
        elif bear and hi_s - lo_s > thr:
            gaps.append((j, -1, lo_s, hi_s, hi_s, i1))
            first_gap_done = True
        if sel == 'B' and first_gap_done:
            gaps = gaps[:1]
    return None


def build(sess, g, j, inv, stp):
    ci, d, far, i1 = g[0], g[1], g[4], g[5]
    side = -d  # inverted bull gap -> short
    rng = slice(i1, j + 1)
    if inv == 'close':
        entry = C[j]
        i_start = np.searchsorted(T1, T15[j] + np.timedelta64(15, 'm'))
        hi_sw = H[rng].max() if stp == 'wick' else np.maximum(O[rng], C[rng]).max()
        lo_sw = L[rng].min() if stp == 'wick' else np.minimum(O[rng], C[rng]).min()
    else:
        entry = rnd(far - d * TICK)
        # find the 1m bar inside 15m bar j that trades through
        k0 = np.searchsorted(T1, T15[j]); k1 = np.searchsorted(T1, T15[j] + np.timedelta64(15, 'm'))
        kk = None
        for k in range(k0, k1):
            if (d > 0 and l1[k] <= entry) or (d < 0 and h1[k] >= entry):
                kk = k; break
        if kk is None:
            return None
        pr = slice(i1, j)
        mx = H[pr].max() if stp == 'wick' else np.maximum(O[pr], C[pr]).max()
        mn = L[pr].min() if stp == 'wick' else np.minimum(O[pr], C[pr]).min()
        if stp == 'wick':
            mx = max(mx, h1[k0:kk + 1].max()); mn = min(mn, l1[k0:kk + 1].min())
        hi_sw, lo_sw = mx, mn
        i_start = kk  # conservative: check entry minute too (stop could be touched same minute)
    if side < 0:
        stop = np.ceil((hi_sw + TICK) / TICK - 1e-9) * TICK
    else:
        stop = np.floor((lo_sw - TICK) / TICK + 1e-9) * TICK
    entry = round(entry, 2)
    if abs(entry - stop) < 2 * TICK:
        return None
    return dict(side=side, entry=entry, stop=stop, i_start=int(i_start), t=pd.Timestamp(T15[j]), em=(inv=='wick'))


def run(cfg, extra=0, optimistic=False):
    rows = []
    for s in sessions:
        sig = find_signal(s, *cfg)
        if sig is None:
            continue
        r, o, amb = resolve(s, sig['i_start'], sig['side'], sig['entry'], sig['stop'], extra, optimistic, sig['em'])
        rows.append(dict(sess=s, side=sig['side'], entry=sig['entry'], stop=sig['stop'],
                         risk=abs(sig['entry'] - sig['stop']), i_start=sig['i_start'], t=sig['t'],
                         R=r, out=o, amb=amb))
    return pd.DataFrame(rows)


def stats(df):
    r = df.R.values
    n = len(r)
    if n < 3:
        return dict(n=n)
    srt = np.sort(r)[::-1]
    eq = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    ls = cur = 0
    for x in r:
        cur = cur + 1 if x < 0 else 0; ls = max(ls, cur)
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    return dict(n=n, avgR=r.mean(), avg_wo_best=srt[1:].mean(), avg_wo_top2=srt[2:].mean(),
                t=r.mean() / r.std(ddof=1) * np.sqrt(n), best_share=srt[0] / r.sum() if r.sum() > 0 else np.nan,
                win=(r > 0).mean(), PF=pos / neg if neg else np.inf, maxDD=dd, lose_streak=ls, totR=r.sum(),
                sd=r.std(ddof=1), amb=int(df.amb.sum()) if 'amb' in df else 0,
                med_risk=df.risk.median() if 'risk' in df else np.nan)


if __name__ == '__main__':
    import pickle
    P = ('wick', 'close', 0.0, 'A', 'wick', 3)
    res = {}
    grid = list(itertools.product(['wick', 'body'], ['close', 'wick'], [0.0, 0.10, 0.25], ['A', 'B'], ['wick', 'body'], [3]))
    grid += [P[:5] + (0,), P[:5] + (8,)]
    trades = {}
    for cfg in grid:
        df = run(cfg)
        trades[cfg] = df
        res[cfg] = stats(df)
        print(cfg, {k: round(v, 3) if isinstance(v, float) else v for k, v in res[cfg].items()}, flush=True)
    pickle.dump(dict(res=res, trades=trades), open(OUT + 'grid.pkl', 'wb'))
