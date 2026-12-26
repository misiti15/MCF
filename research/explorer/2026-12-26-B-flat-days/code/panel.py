"""B14 panel (definitions = PREREG.md). Bars of a 5-minute day are numbered by START time: b = (minutes - 570) / 5, so 09:30 = 0, 09:50 = 4, 15:55 = 77.
Decision slot c with kc = its bar number: only bars < kc are known; entry = open of bar kc+1 (c+5 min); exits = open of bar kc+13 (60 min) and of bar 77.
Writes to B14_DATA: cube_<rg>_{o,h,l,c,v}.npy [symbol, day, bar], meta_<rg>.pkl, sig_<rg>.npz (known at the decision) and out_<rg>.npz (OUTCOMES, kept apart on purpose).
B14_DATA=<scratch> python panel.py cube|sig old|new . Educational only - not financial advice."""
import os, pickle, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve(); ROOT = HERE.parents[4]; D = Path(os.environ["B14_DATA"]); NB = 78
HALF = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
BAD = {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}
SLOT = ["10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30"]; KC = np.array([(int(s[:2]) * 60 + int(s[3:]) - 570) // 5 for s in SLOT])
W, MINW = 60, 50

def symbols():
    k = pd.read_csv(ROOT / "research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv", keep_default_na=False)
    k = k[k.kind == "STOCK"]; return ["SPY"] + [s for s in k.symbol if s != "SPY"], dict(zip(k.symbol, k.etb.astype(str) == "True"))

def one(a):
    s, rg, days = a; f = D / f"5Min_{rg}" / f"{s.replace('/', '_')}.parquet"
    if not f.exists(): return None
    d = pd.read_parquet(f).drop_duplicates("ts"); t = d.ts.dt.tz_convert("America/New_York"); u, q = np.unique(t.dt.tz_localize(None).to_numpy().astype("datetime64[D]"), return_inverse=True); ds = u.astype(str)[q]; b = ((t.dt.hour * 60 + t.dt.minute - 570) // 5).to_numpy()
    assert not ((ds >= "2024-11-01") & (ds <= "2025-02-28")).any(), "locked block"
    i = pd.Index(days).get_indexer(ds); k = (i >= 0) & (b >= 0) & (b < NB); o = np.full((5, len(days), NB), np.nan, np.float32); o[4] = 0
    for j, n in enumerate(("open", "high", "low", "close", "volume")): o[j, i[k], b[k]] = d[n].to_numpy()[k]
    return o

def cube(rg):
    S, etb = symbols(); spy = pd.read_parquet(D / f"5Min_{rg}/SPY.parquet"); days = sorted(spy.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").unique()); days = [x for x in days if x <= "2026-12-23"]
    A = {n: np.lib.format.open_memmap(D / f"cube_{rg}_{n}.npy", "w+", np.float32, (len(S), len(days), NB)) for n in "ohlcv"}; have = np.zeros(len(S), bool)
    with Pool(4) as p:
        for i, r in enumerate(p.imap(one, [(s, rg, days) for s in S], chunksize=8)):
            if r is None:
                for n in "ohlc": A[n][i] = np.nan
                A["v"][i] = 0; continue
            have[i] = True
            for j, n in enumerate("ohlcv"): A[n][i] = r[j]
    f = pd.read_parquet(D / "factor.parquet"); f = f[f.date.isin(days) & f.symbol.isin(S)].pivot(index="symbol", columns="date", values="f").reindex(index=S, columns=days).to_numpy(np.float32)
    pickle.dump(dict(sym=S, etb=np.array([etb.get(s, False) or s == "SPY" for s in S]), days=days, f=f, have=have), open(D / f"meta_{rg}.pkl", "wb")); print(rg, len(S), "symbols", have.sum(), "with bars", len(days), "days", days[0], days[-1])

def ffill(x):
    """carry the last value forward along the last axis"""
    i = np.where(np.isfinite(x), np.arange(x.shape[-1]), 0); np.maximum.accumulate(i, axis=-1, out=i); return np.take_along_axis(x, i, -1)
def roll(x, w, mn):
    """sum over the w usable sessions BEFORE each day (axis 1) and the number of valid ones; nan where fewer than mn"""
    k = np.isfinite(x); c = np.concatenate([np.zeros_like(x[:, :1], np.float64), np.cumsum(np.where(k, x, 0), 1, dtype=np.float64)], 1); n = np.concatenate([np.zeros_like(x[:, :1], np.int32), np.cumsum(k, 1, dtype=np.int32)], 1)
    T = x.shape[1]; hi = np.arange(T); lo = np.maximum(hi - w, 0); s = c[:, hi] - c[:, lo]; m = n[:, hi] - n[:, lo]; return np.where(m >= mn, s, np.nan), m

def sig(rg):
    M = pickle.load(open(D / f"meta_{rg}.pkl", "rb")); alld = np.array(M["days"]); o, h, l, c, v = (np.load(D / f"cube_{rg}_{n}.npy", mmap_mode="r") for n in "ohlcv"); S = len(M["sym"])
    use = np.array([x not in HALF | BAD for x in alld]); U = np.flatnonzero(use); days = alld[U]; T = len(U)
    # daily numbers on the full calendar (half days: bars before 13:00 only), then usable days
    cc = np.array(c); hd = np.array([x in HALF for x in alld]); cc[:, hd, 42:] = np.nan; dc = ffill(cc)[:, :, -1]; pc = np.full_like(dc, np.nan); pc[:, 1:] = dc[:, :-1]
    H = np.array(h); L = np.array(l); H[:, hd, 42:] = np.nan; L[:, hd, 42:] = np.nan; dh, dl = np.nanmax(H, 2), np.nanmin(L, 2); del H, L
    tr = np.maximum(dh, np.where(np.isfinite(pc), pc, dh)) - np.minimum(dl, np.where(np.isfinite(pc), pc, dl)); jump = np.abs(np.array(o[:, :, 0]) / pc - 1); tr[jump > .4] = np.nan
    fac = M["f"]; pf = np.full_like(fac, np.nan); pf[:, 1:] = fac[:, :-1]; rawp = pc * pf
    dv = np.nansum(np.array(c, np.float64) * np.array(v, np.float64), 2); dv[dv <= 0] = np.nan
    pc, tr, jump, dv, rawp, gap = (x[:, U] for x in (pc, tr, jump, dv, rawp, np.array(o[:, :, 0]) / pc - 1))
    atr = roll(tr, 20, 20)[0] / 20; adv = roll(dv, 20, 20)[0] / 20
    r9, r950 = np.isfinite(o[:, U, 0]), np.isfinite(o[:, U, 4]); del cc
    C = ffill(np.array(c[:, U])); O = np.array(o[:, U]); o9 = O[:, :, 0]; o950 = O[:, :, 4]
    elig = np.isfinite(rawp) & (rawp >= 5) & (adv >= 50e6) & (atr / pc >= .015) & (atr / pc <= .12) & r9 & r950 & (jump <= .4); elig[0] = False
    # beta from 5-minute returns (first return = 09:30 open to close)
    prev = np.concatenate([o9[:, :, None], C[:, :, :-1]], 2); r5 = C / prev - 1; r5[(jump > .4) | ~r9] = np.nan; m5 = r5[0]
    xy = roll((r5 * m5).sum(2), W, MINW)[0]; xx = roll(np.where(np.isfinite(r5).all(2), (m5 ** 2).sum(1)[None], np.nan), W, MINW)[0]; beta = np.clip(xy / xx, .2, 2.5); beta[0] = 1.
    # 30-minute returns for peers
    e30 = np.concatenate([o9[:, :, None], C[:, :, 5::6]], 2); r30 = (e30[:, :, 1:] / e30[:, :, :-1] - 1); r30[(jump > .4) | ~r9] = np.nan
    # windows ending at c: A = 09:50 open -> c ; P = last 60 minutes (12 bars) -> c
    ec = C[:, :, KC - 1]; ra = ec / o950[:, :, None] - 1; st = np.where((KC - 13)[None, None, :] >= 0, C[:, :, np.maximum(KC - 13, 0)], o9[:, :, None]); rp = ec / st - 1
    bad = (jump > .4) | ~r9 | ~r950; ra[bad] = np.nan; rp[bad] = np.nan
    def z(r, b, m):
        """residual with today's beta over the root mean square of the same clock window on the prior 60 sessions, also with today's beta"""
        mm = np.where(np.isfinite(r), m[None], np.nan); a, n = roll(r * r, W, MINW); q = roll(r * mm, W, MINW)[0]; w = roll(mm * mm, W, MINW)[0]; bb = b[:, :, None]; return r - bb * m[None], (r - bb * m[None]) / np.sqrt((a - 2 * bb * q + bb ** 2 * w) / n)
    resA, zA = z(ra, beta, ra[0]); resP, zP = z(rp, beta, rp[0])
    # peers: refreshed on the first usable session of each month
    ps = np.full_like(zP, np.nan); mon = np.array([x[:7] for x in days]); first = np.flatnonzero(np.r_[True, mon[1:] != mon[:-1]]); PEER = {}
    for q, t0 in enumerate(first):
        t1 = first[q + 1] if q + 1 < len(first) else T
        if t0 < W: continue
        ok = np.flatnonzero(elig[:, t0] & np.isfinite(beta[:, t0]) & (np.isfinite(r30[:, t0 - W:t0]).all(2).sum(1) >= MINW))
        X = r30[ok, t0 - W:t0] - beta[ok, t0][:, None, None] * r30[0, t0 - W:t0][None]; X = X.reshape(len(ok), -1); X = np.where(np.isfinite(X), X, 0); X -= X.mean(1, keepdims=True); X /= np.linalg.norm(X, axis=1, keepdims=True)
        G = X @ X.T; np.fill_diagonal(G, -9); top = np.argsort(-G, 1)[:, :10]; pr = ok[top]; PEER[str(days[t0])] = (ok, pr, np.take_along_axis(G, top, 1).mean(1))
        a = t0 - W; R = np.nanmean(np.where((np.isfinite(rp[pr, a:t1]).sum(1, keepdims=True) >= 7), rp[pr, a:t1], np.nan), 1)        # composite raw 60-minute return of the 10 peers, all with >= 7 present
        B = np.full((len(ok), t1 - a), np.nan); B[:, W:] = np.nanmean(beta[pr, t0:t1], 1); ps[ok, t0:t1] = z(R, B, rp[0, a:t1])[1][:, W:]
    # range state, relative volume
    hh = np.fmax.accumulate(np.where(np.arange(NB) >= 4, np.array(h[:, U]), np.nan), 2)[:, :, KC - 1]; ll = np.fmin.accumulate(np.where(np.arange(NB) >= 4, np.array(l[:, U]), np.nan), 2)[:, :, KC - 1]
    rng = (hh - ll) / atr[:, :, None]; pos = (ec - ll) / (hh - ll); cv = np.cumsum(np.array(v[:, U], np.float64), 2)[:, :, KC - 1]; cv[bad] = np.nan; rvol = cv / (roll(cv, 20, 18)[0] / roll(np.ones_like(cv) * np.where(np.isfinite(cv), 1, np.nan), 20, 18)[0])
    # quiet tape (SPY)
    mv = np.abs(ra[0]); sr = (hh[0] - ll[0]) / o950[0][:, None]
    def med(x): return np.array([np.nanmedian(x[t - W:t], 0) if t >= W else np.full(9, np.nan) for t in range(T)])
    qm, qr = med(mv), med(sr); tape = np.where(~np.isfinite(qm), -1, np.where((mv <= qm) & (sr <= qr), 0, np.where((mv > qm) & (sr > qr), 2, 1))).astype(np.int8)     # 0 quiet, 1 mixed, 2 loud
    last = lambda n: np.isfinite(np.array(c[:, U])[:, :, n - 3:n]).any(2)                                      # a print in the last 15 minutes before c
    live = np.stack([last(k) for k in KC], 2); E = O[:, :, KC + 1]; X60 = O[:, :, KC + 13]; X55 = np.repeat(np.where(np.isfinite(O[:, :, 77]), O[:, :, 77], C[:, :, 76])[:, :, None], 9, 2)
    np.savez(D / f"sig_{rg}.npz", days=days, elig=elig[:, :, None] & live & np.isfinite(beta)[:, :, None], tape=tape, zA=zA.astype("f4"), zP=zP.astype("f4"), peer=ps.astype("f4"), rng=rng.astype("f4"), pos=pos.astype("f4"), rvol=rvol.astype("f4"), beta=beta.astype("f4"), atr=atr.astype("f4"),
             pc=pc.astype("f4"), rawp=rawp.astype("f4"), pf=pf[:, U].astype("f4"), gap=gap.astype("f4"), adv=adv.astype("f4"), spy_mv=mv, spy_rng=sr, U=U)
    np.savez(D / f"out_{rg}.npz", days=days, entry=E.astype("f4"), r60=(X60 / E - 1).astype("f4"), r55=(X55 / E - 1).astype("f4"), spy_950_close=C[0, :, 77] / o950[0] - 1)
    pickle.dump(PEER, open(D / f"peers_{rg}.pkl", "wb")); print(rg, "days", T, "eligible per day", elig[:, W:].sum(0).mean(), "tape share", [(tape[W:] == k).mean().round(3) for k in (0, 1, 2)])
if __name__ == "__main__": {"cube": cube, "sig": sig}[sys.argv[1]](sys.argv[2])
