"""STEADY-1201 neutral leg: residual (stock vs sector ETF x beta) events + exit simulation for every universe stock-month.
Everything the signal uses is point-in-time: universe from prior-60-day data (univ.py), hedge ETF chosen by prior-40-day
R^2, beta and residual sigma from the prior 20 sessions, volume profile from the prior 20 sessions.
Signal on the close of minute t; both legs fill at the open of t+1; exits trigger on a minute close and fill at the next
open; flat at the 15:55 open. Output: one parquet per stock in NDATA/ev/. Educational only - not financial advice."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N
from mats import mats

LS = np.array([15, 30, 60, 0], np.int64)          # 0 = anchored at the session open
ZS = np.array([2.5, 3.5])
KS = np.array([1.5, 3.0])                          # stop = k x (30-minute residual sd)
FS = np.array([0.5, 1.0, 1e9])                     # target = f x |signal deviation| in the trade's favour
TS = np.array([30, 60, 90], np.int64)
T0, TLAST, FLAT = 15, 360, 385                     # first signal close 09:45, last 15:30, flat at the 15:55 open
NV = 2 * len(KS) * len(FS) * len(TS)


def r5(Cm):
    c = Cm[:, 4::5].astype(np.float64)
    return c[:, 1:] / c[:, :-1] - 1


@njit(cache=True)
def detect(R, sig, LS, ZS, T0, TLAST):
    """Crossing events of |z| >= Z (re-armed after |z| < 1) for each lookback; R = cumulative residual since open."""
    D = R.shape[0]
    out = []
    for d in range(D):
        if not (sig[d] > 0):
            continue
        for li in range(len(LS)):
            L = LS[li]
            for zi in range(len(ZS)):
                armed = True
                for t in range(T0, TLAST + 1):
                    if L == 0:
                        dev = R[d, t]; z = dev / (sig[d] * np.sqrt(t + 1.0))
                    else:
                        if t < L:
                            continue
                        dev = R[d, t] - R[d, t - L]; z = dev / (sig[d] * np.sqrt(L * 1.0))
                    if armed and abs(z) >= ZS[zi]:
                        out.append((d, t, li, zi, z, dev)); armed = False
                    elif (not armed) and abs(z) < 1.0:
                        armed = True
    return out


@njit(cache=True)
def sim(ev_d, ev_t, ev_dev, ev_s, beta, u, sO, sC, hO, hC, KS, FS, TS, FLAT):
    n = len(ev_d); nv = 2 * len(KS) * len(FS) * len(TS)
    G = np.zeros((n, nv), np.float32); K = np.zeros((n, nv), np.int8); X = np.zeros((n, nv), np.int16)
    for i in range(n):
        d = ev_d[i]; e = ev_t[i] + 1; b = beta[d]
        s0 = sO[d, e]; h0 = hO[d, e]; dv = abs(ev_dev[i])
        v = 0
        for di in range(2):
            sg = -ev_s[i] if di == 0 else ev_s[i]      # di 0 = reversion (against the residual move), 1 = continuation
            for ki in range(len(KS)):
                stop = KS[ki] * u[d]
                for fi in range(len(FS)):
                    tgt = FS[fi] * dv
                    for ti in range(len(TS)):
                        xend = min(e + TS[ti], FLAT); x = xend; kind = 0
                        for j in range(e, xend):
                            m = sg * ((sC[d, j] / s0 - 1) - b * (hC[d, j] / h0 - 1))
                            if m <= -stop:
                                x = min(j + 1, FLAT); kind = 1; break
                            if m >= tgt:
                                x = min(j + 1, FLAT); kind = 2; break
                        G[i, v] = sg * ((sO[d, x] / s0 - 1) - b * (hO[d, x] / h0 - 1)) if x < 390 else 0.0
                        K[i, v] = kind; X[i, v] = x; v += 1
    return G, K, X


def run(sym):
    try:
        return _run(sym)
    except Exception as ex:
        import traceback; traceback.print_exc(); print("FAIL", sym, ex, flush=True); return 0


def prep_days(sym):
    """Per stock-day point-in-time inputs: hedge (month), beta, residual sigmas, volume profile, residual gap."""
    U = pd.read_parquet(N.ND + "/univ.parquet"); U = U[U.sym == sym]
    m = mats(sym, cache=False)
    if m is None or U.empty:
        return (None,) + (None,) * 10
    dates, sO, sC, sV = m; dates = np.array(dates)
    E = {h: mats(h) for h in N.HEDGES}
    E = {h: v for h, v in E.items() if v is not None}
    spy = E["SPY"]; spyix = pd.Index(spy[0])
    BR = np.load(N.ND + "/breadth.npz"); brd = pd.Index(BR["dates"]); BRM = BR["B"]
    SD = pd.read_parquet(N.ND + "/spy_daily.parquet").set_index("date")
    sr5 = r5(sC); sr1 = np.diff(sC.astype(np.float64), axis=1) / sC[:, :-1]
    rows = []
    for _, mrow in U.iterrows():
        mon = mrow.month
        prior = np.where(dates < mon + "-01")[0][-40:]
        cur = np.where((pd.Series(dates).str[:7] == mon).values)[0]
        if len(prior) < 30 or not len(cur):
            continue
        best, bh = -1, None
        for h, (hd, hOm, hCm, hVm) in E.items():
            ix = pd.Index(hd).get_indexer(dates[prior]); ok = ix >= 0
            if ok.sum() < 30:
                continue
            x = r5(hCm[ix[ok]]).ravel(); y = sr5[prior[ok]].ravel()
            g = np.isfinite(x) & np.isfinite(y)
            if g.sum() < 500:
                continue
            r2 = np.corrcoef(x[g], y[g])[0, 1] ** 2
            if r2 > best:
                best, bh = r2, h
        if bh is None:
            continue
        hd, hOm, hCm, hVm = E[bh]; hix = pd.Index(hd)
        hr5 = None
        for d in cur:
            ix_h = hix.get_indexer([dates[d]])[0]
            p20 = np.arange(max(0, d - 20), d)
            ph = hix.get_indexer(dates[p20]); okp = ph >= 0
            if ix_h < 0 or okp.sum() < 15 or d < 1:
                continue
            x = r5(hCm[ph[okp]]).ravel(); y = sr5[p20[okp]].ravel(); g = np.isfinite(x) & np.isfinite(y)
            beta = float(np.clip(np.dot(x[g], y[g]) / np.dot(x[g], x[g]), 0.2, 3.0))
            hr1 = np.diff(hCm[ph[okp]].astype(np.float64), axis=1) / hCm[ph[okp]][:, :-1]
            e1 = (sr1[p20[okp]] - beta * hr1)[:, 5:]
            sig = float(np.nanstd(e1)); ssig = float(np.nanstd(sr1[p20[okp]][:, 5:])); hsig = float(np.nanstd(hr1[:, 5:]))
            vprof = sV[p20].mean(0)
            q = p20[p20 >= 1]; hq = hix.get_indexer(dates[q]); hq1 = hix.get_indexer(dates[q - 1])
            okq = (hq >= 1) & (hq1 == hq - 1)
            dres = (sC[q[okq], -1] / sC[q[okq] - 1, -1] - 1) - beta * (hCm[hq[okq], -1] / hCm[hq[okq] - 1, -1] - 1)
            sigD = float(np.std(dres)) if okq.sum() >= 10 else np.nan
            rows.append(dict(d=d, ih=ix_h, beta=beta, sig=sig, ssig=ssig, hsig=hsig, hedge=bh, r2=best, sigD=sigD,
                             grp=mrow.grp, price=mrow.price, dv=mrow.dv, vprof=vprof,
                             gap=(sO[d, 0] / sC[d - 1, -1] - 1) - beta * (hOm[ix_h, 0] / hCm[ix_h - 1, -1] - 1)
                             if ix_h >= 1 and dates[d - 1] == hd[ix_h - 1] else np.nan))
    return (pd.DataFrame(rows) if rows else None), dates, sO, sC, sV, E, spy, spyix, brd, BRM, SD


def _run(sym):
    R, dates, sO, sC, sV, E, spy, spyix, brd, BRM, SD = prep_days(sym)
    if R is None:
        return 0
    out = []
    for h, Rh in R.groupby("hedge"):
        hd, hOm, hCm, hVm = E[h]
        dd = Rh.d.values; ih = Rh.ih.values
        a_sO, a_sC, a_sV = sO[dd].astype(np.float64), sC[dd].astype(np.float64), sV[dd]
        a_hO, a_hC = hOm[ih].astype(np.float64), hCm[ih].astype(np.float64)
        beta = Rh.beta.values; sig = Rh.sig.values
        # cumulative residual since the open (open of 09:30 -> close of minute t)
        rs = a_sC / a_sO[:, :1] - 1; rh = a_hC / a_hO[:, :1] - 1
        Rres = rs - beta[:, None] * rh
        ev = detect(Rres, sig, LS, ZS, T0, TLAST)
        if not len(ev):
            continue
        ev = np.array(ev)
        ed, et, eli, ezi = ev[:, 0].astype(np.int64), ev[:, 1].astype(np.int64), ev[:, 2].astype(np.int64), ev[:, 3].astype(np.int64)
        ez, edev = ev[:, 4], ev[:, 5]
        u = sig * np.sqrt(30.0)
        G, K, X = sim(ed, et, edev, np.sign(ez), beta, u, a_sO, a_sC, a_hO, a_hC, KS, FS, TS, FLAT)
        # features at the decision minute t
        inc = np.diff(Rres, axis=1, prepend=0.0)
        rsi = np.full(len(ed), np.nan)
        for i in range(len(ed)):
            w = inc[ed[i], max(0, et[i] - 13): et[i] + 1]; up = w[w > 0].sum(); dn = -w[w < 0].sum()
            rsi[i] = 100 * up / (up + dn) if up + dn > 0 else 50
        Lv = LS[eli]; lo = np.where(Lv == 0, 0, et - Lv + 1)
        cv = np.cumsum(a_sV, axis=1); vp = np.cumsum(np.stack(Rh.vprof.values), axis=1)
        num = cv[ed, et] - np.where(lo > 0, cv[ed, np.maximum(lo - 1, 0)], 0)
        den = vp[ed, et] - np.where(lo > 0, vp[ed, np.maximum(lo - 1, 0)], 0)
        hs = Rh.hsig.values
        etf_z = rh[ed, et] / (hs[ed] * np.sqrt(et + 1.0))
        dstr = dates[dd[ed]]
        si = spyix.get_indexer(dstr)
        spy_z = np.where(si >= 0, spy[2][si, et] / spy[1][si, 0] - 1, np.nan)
        bi = brd.get_indexer(dstr); breadth = np.where(bi >= 0, BRM[np.maximum(bi, 0), et], np.nan)
        rv = SD.reindex(dstr).rvpct.values
        f = pd.DataFrame(dict(sym=sym, date=dstr, t=et.astype(np.int16), L=Lv.astype(np.int16), Z=ZS[ezi].astype(np.float32),
                              z=ez.astype(np.float32), dev_bps=(1e4 * edev).astype(np.float32), rsi=rsi.astype(np.float32),
                              vr=(num / np.maximum(den, 1)).astype(np.float32), etf_z=etf_z.astype(np.float32),
                              spy_ret_bps=(1e4 * spy_z).astype(np.float32), breadth=breadth.astype(np.float32),
                              rvpct=rv.astype(np.float32), gap_u=(Rh.gap.values[ed] / (sig[ed] * np.sqrt(390))).astype(np.float32),
                              hedge=h, beta=beta[ed].astype(np.float32), r2=Rh.r2.values[ed].astype(np.float32),
                              u_bps=(1e4 * u[ed]).astype(np.float32), s30_bps=(1e4 * Rh.ssig.values[ed] * np.sqrt(30)).astype(np.float32),
                              h30_bps=(1e4 * hs[ed] * np.sqrt(30)).astype(np.float32), grp=Rh.grp.values[ed],
                              price=a_sO[ed, 0].astype(np.float32), hprice=a_hO[ed, 0].astype(np.float32),
                              dv=Rh.dv.values[ed].astype(np.float32)))
        f = pd.concat([f, pd.DataFrame((1e4 * G).astype(np.float32), columns=[f"g{v}" for v in range(NV)]),
                       pd.DataFrame(K, columns=[f"k{v}" for v in range(NV)]),
                       pd.DataFrame(X, columns=[f"x{v}" for v in range(NV)])], axis=1)
        out.append(f)
    if not out:
        return 0
    F = pd.concat(out, ignore_index=True); N.assert_unlocked(F.date.unique())
    F.to_parquet(f"{N.ND}/ev/{sym}.parquet", index=False, compression="zstd")
    return len(F)


if __name__ == "__main__":
    os.makedirs(N.ND + "/ev", exist_ok=True)
    syms = sys.argv[1:] or sorted(pd.read_parquet(N.ND + "/univ.parquet").sym.unique())
    syms = [s for s in syms if not os.path.exists(f"{N.ND}/ev/{s}.parquet")]
    with Pool(int(os.environ.get("NP", "3"))) as p:
        for s, n in zip(syms, p.imap(run, syms)):
            print(s, n, flush=True)
