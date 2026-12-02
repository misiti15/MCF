"""STEADY-1201 neutral leg, family X: fixed decision times (day-scale residual). At each decision minute tau the stock's
residual vs its hedge ETF (since the open, and including the overnight residual gap) is recorded in units of the prior-20-day
daily residual sigma; every stock-day-tau is an event (filters pick the trades later). Same fills/costs as gen_events.
Exits: stop k x (30-minute residual sd), optional target f x |residual since open| in the trade's favour, time stop T
minutes or the 15:55 open. Educational only - not financial advice."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N
from gen_events import prep_days, sim

TAUS = np.array([14, 29, 59, 89, 119, 179, 239, 299], np.int64)  # signal at the close of 09:44 ... 14:29
KS = np.array([3.0, 6.0]); FS = np.array([1.0, 1e9]); TS = np.array([60, 120, 400], np.int64)  # 400 = to 15:55
FLAT = 385
NV = 2 * len(KS) * len(FS) * len(TS)


def run(sym):
    try:
        return _run(sym)
    except Exception as ex:
        import traceback; traceback.print_exc(); print("FAIL", sym, ex, flush=True); return 0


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
        beta = Rh.beta.values; sig = Rh.sig.values; sigD = Rh.sigD.values
        Rres = a_sC / a_sO[:, :1] - 1 - beta[:, None] * (a_hC / a_hO[:, :1] - 1)
        rh = a_hC / a_hO[:, :1] - 1
        nd = len(dd)
        ed = np.repeat(np.arange(nd), len(TAUS)); et = np.tile(TAUS, nd)
        ok = np.isfinite(sig[ed]) & (sig[ed] > 0) & np.isfinite(sigD[ed])
        ed, et = ed[ok], et[ok]
        dev = Rres[ed, et]; gap = Rh.gap.values[ed]
        u = sig * np.sqrt(30.0)
        G, K, X = sim(ed, et, dev, np.sign(dev + 1e-12), beta, u, a_sO, a_sC, a_hO, a_hC, KS, FS, TS, FLAT)
        cv = np.cumsum(a_sV, axis=1); vp = np.cumsum(np.stack(Rh.vprof.values), axis=1)
        hs = Rh.hsig.values
        dstr = dates[dd[ed]]
        si = spyix.get_indexer(dstr)
        spyr = np.where(si >= 0, spy[2][si, et] / spy[1][si, 0] - 1, np.nan)
        bi = brd.get_indexer(dstr); breadth = np.where(bi >= 0, BRM[np.maximum(bi, 0), et], np.nan)
        last30 = Rres[ed, et] - Rres[ed, np.maximum(et - 30, 0)]
        f = pd.DataFrame(dict(sym=sym, date=dstr, t=et.astype(np.int16),
                              zo=(dev / sigD[ed]).astype(np.float32),                 # residual since open / daily sigma
                              zg=(gap / sigD[ed]).astype(np.float32),                 # overnight residual gap / daily sigma
                              z30=(last30 / (sig[ed] * np.sqrt(30))).astype(np.float32),
                              dev_bps=(1e4 * dev).astype(np.float32),
                              vr=(cv[ed, et] / np.maximum(vp[ed, et], 1)).astype(np.float32),
                              etf_z=(rh[ed, et] / (hs[ed] * np.sqrt(et + 1.0))).astype(np.float32),
                              spy_ret_bps=(1e4 * spyr).astype(np.float32), breadth=breadth.astype(np.float32),
                              rvpct=SD.reindex(dstr).rvpct.values.astype(np.float32),
                              hedge=h, beta=beta[ed].astype(np.float32), r2=Rh.r2.values[ed].astype(np.float32),
                              u_bps=(1e4 * u[ed]).astype(np.float32), sigD_bps=(1e4 * sigD[ed]).astype(np.float32),
                              s30_bps=(1e4 * Rh.ssig.values[ed] * np.sqrt(30)).astype(np.float32),
                              h30_bps=(1e4 * hs[ed] * np.sqrt(30)).astype(np.float32), grp=Rh.grp.values[ed],
                              price=a_sO[ed, 0].astype(np.float32), hprice=a_hO[ed, 0].astype(np.float32),
                              dv=Rh.dv.values[ed].astype(np.float32)))
        f = pd.concat([f, pd.DataFrame((1e4 * G).astype(np.float32), columns=[f"g{v}" for v in range(NV)]),
                       pd.DataFrame(K, columns=[f"k{v}" for v in range(NV)]),
                       pd.DataFrame(X, columns=[f"x{v}" for v in range(NV)])], axis=1)
        out.append(f)
    F = pd.concat(out, ignore_index=True); N.assert_unlocked(F.date.unique())
    F.to_parquet(f"{N.ND}/fx/{sym}.parquet", index=False, compression="zstd")
    return len(F)


if __name__ == "__main__":
    os.makedirs(N.ND + "/fx", exist_ok=True)
    syms = sys.argv[1:] or sorted(pd.read_parquet(N.ND + "/univ.parquet").sym.unique())
    syms = [s for s in syms if not os.path.exists(f"{N.ND}/fx/{s}.parquet")]
    with Pool(int(os.environ.get("NP", "3"))) as p:
        for s, n in zip(syms, p.imap(run, syms)):
            print(s, n, flush=True)
