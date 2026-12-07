"""Lane F: build the signal table (bench T3/T2/X + LIVE) with point-in-time features and outcomes.
python build.py SRC   (SRC in T3 T2 X LIVE). Writes $SCR/F_signal/sig_<SRC>.parquet.
Features use 1-minute bars that START before the signal minute k; outcomes use bars from k on.
Locked block 2024-11-01..2025-02-28 never read (harness load_1min filters it; signal dates filtered first).
Educational only - not financial advice."""
import json, os, sys, glob, sqlite3, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
WT = HERE.parents[3]
sys.path.insert(0, str(WT / "research/swarm_1207/harness"))
import swarmlib as S  # noqa
SCR = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/F_signal")
PK = Path("/tmp/claude-0/s/804116598332/scratchpad/pk/bench")
SECT = json.load(open("/home/user/MCF/research/steady_1201/round4/out/sectormap.json"))["map"]
ETFS = ["XLK", "XLY", "XLC", "XLV", "XLF", "XLP", "XLE", "XLI", "XLB", "XLU", "XLRE"]
NM = 390
LAST = 385  # 15:55 bar index


def locked(d):
    d = pd.Series(np.asarray(d).astype(str))
    return ((d >= "2024-11-01") & (d <= "2025-02-28")).to_numpy()


def bench(src):
    f = {"T3": "feat_T3", "T2": "feat_T2", "X": "feat_T1"}[src]
    cols = ["setup", "symbol", "date", "k", "side", "entry", "risk", "r8", "rl", "kname", "xm"]
    t = pd.read_parquet(PK / f"{f}.parquet", columns=cols)
    t["date"] = t.date.astype(str)
    t = t[~locked(t.date)]
    lo, hi = {"T3": ("2021-01-04", "2022-12-30"), "T2": ("2023-01-03", "2024-09-13"), "X": ("2024-09-16", "2026-10-08")}[src]
    t = t[(t.date >= lo) & (t.date <= hi)]
    t["xk"] = t.xm - 570
    return t.drop(columns="xm").reset_index(drop=True)


def live():
    sys.path.insert(0, "/home/user/MCF")
    sys.path.insert(0, str(WT / "research/pyramid_1124/round4_1204"))
    import yaml
    from mcf.costs import with_cost_r
    import r4lib as L4
    cfg = yaml.safe_load(open("/home/user/MCF/config/default.yaml"))
    fr = []
    for p in sorted(glob.glob(str(SCR / "j/*.db"))):
        c = sqlite3.connect(p)
        t = pd.read_sql("select t.* from trades t join runs r on t.run_id=r.id where r.kind='paper'", c)
        t["acct"] = os.path.basename(p)[:-3]
        fr.append(t)
    T = pd.concat(fr, ignore_index=True)
    T["date"] = T.date.astype(str).str[:10]
    T = T[~T.meta.fillna("").str.contains("status=skipped")]
    T = T[(T.date >= "2026-10-06") & (T.date <= "2026-12-03")]
    T = T[T.exit.notna() & T.r_multiple.notna() & T.entry_time.notna()]
    T = with_cost_r(T, cfg); T["r8"] = T.r_multiple
    risk = (T.entry - T.stop).abs(); T = T[risk > 0].copy(); T["risk"] = (T.entry - T.stop).abs()
    er = T.exit_reason.fillna("").str
    kind = np.where(er.contains("target"), "target", np.where(er.contains("stop") & ~er.contains("timestop"), "stop", "market"))
    wbps = T.risk / T.entry * 1e4
    bor = np.where(T.side < 0, 1.2e-4 * T.entry / T.risk, 0.0)
    T["kname"] = kind
    T["rl"] = T.r_raw - L4.livel_cost(T.entry.to_numpy(float), wbps.to_numpy(float), kind) - bor

    def to_et(s):
        s = s.astype(str)
        naive = ~s.str.contains(r"[+Z]|-\d\d:\d\d$", regex=True)
        out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns, America/New_York]")
        if (~naive).any():
            out[~naive] = pd.to_datetime(s[~naive], utc=True, format="mixed").dt.tz_convert("America/New_York")
        if naive.any():
            x = pd.to_datetime(s[naive], format="mixed").dt.tz_localize("America/New_York")
            out[naive] = x
        return out, int(naive.sum())
    et, nn = to_et(T.entry_time); xt, nx = to_et(T.exit_time.fillna(T.entry_time))
    print("naive stamps entry/exit", nn, nx)
    T["k"] = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
    T["xk"] = (xt.dt.hour * 60 + xt.dt.minute - 570).to_numpy()
    ok = (et.dt.strftime("%Y-%m-%d") == T.date) & (T.k >= 0) & (T.k < NM)
    print("live rows", len(T), "time ok", int(ok.sum()))
    T = T[ok]

    def mj(s):
        try:
            return json.loads(s.split(";")[0])
        except Exception:
            return {}
    T["spread_bps"] = T.meta.fillna("").map(mj).map(lambda d: d.get("spread_bps"))
    T = T.rename(columns={"strategy": "setup"})
    return T[["setup", "symbol", "date", "k", "side", "entry", "risk", "r8", "rl", "kname", "xk", "acct", "spread_bps"]].reset_index(drop=True)


def ds(ix):
    return ix.tz_localize(None).values.astype("datetime64[D]").astype(str)


def ffill(a):
    m = np.isnan(a); idx = np.where(~m, np.arange(a.shape[1]), 0); np.maximum.accumulate(idx, axis=1, out=idx)
    return a[np.arange(a.shape[0])[:, None], idx]


def mats(x):
    d = ds(x.index); k = (x.index.hour * 60 + x.index.minute - 570).to_numpy()
    days, di = np.unique(d, return_inverse=True)
    M = {"days": days}
    for c in ("open", "high", "low", "close", "volume"):
        a = np.full((len(days), NM), np.nan); a[di, k] = x[c].to_numpy(float); M[c] = a
    v = np.nan_to_num(M["volume"]); M["cumv"] = np.cumsum(v, 1)
    tp = (M["high"] + M["low"] + M["close"]) / 3
    M["cumpv"] = np.cumsum(np.nan_to_num(tp) * v, 1)
    M["cl"] = ffill(M["close"])
    first = np.argmax(~np.isnan(M["open"]), 1); M["dopen"] = M["open"][np.arange(len(days)), first]
    last = NM - 1 - np.argmax(~np.isnan(M["close"][:, ::-1]), 1); dclose = M["close"][np.arange(len(days)), last]
    with np.errstate(all="ignore"):
        h = np.nan_to_num(M["high"], nan=-np.inf); l = np.nan_to_num(M["low"], nan=np.inf)
        rh = np.maximum.accumulate(h, 1); rl = np.minimum.accumulate(l, 1)
        J = np.broadcast_to(np.arange(NM), h.shape)
        M["ihod"] = np.maximum.accumulate(np.where(h >= rh, J, 0), 1); M["ilod"] = np.maximum.accumulate(np.where(l <= rl, J, 0), 1)
        M["rh"] = rh; M["rl"] = rl; M["h"] = h; M["l"] = l
        M["orh"] = rh[:, 29]; M["orl"] = rl[:, 29]
        dh = rh[:, -1]; dl = rl[:, -1]
        pc = np.r_[np.nan, dclose[:-1]]
        tr = np.fmax(dh - dl, np.fmax(abs(dh - pc), abs(dl - pc)))
    gap = pd.to_datetime(pd.Series(days)).diff().dt.days.to_numpy()
    pc = np.where(gap > 5, np.nan, pc)
    M["pc"] = pc
    M["ppc"] = np.r_[np.nan, pc[:-1]]
    M["atr"] = pd.Series(tr).rolling(14, min_periods=10).mean().shift(1).to_numpy()
    dv = pd.Series(M["cumv"][:, -1] * dclose)
    M["adv20"] = dv.rolling(20, min_periods=10).mean().shift(1).to_numpy()
    cs = np.cumsum(np.vstack([np.zeros(NM), M["cumv"]]), 0)
    i = np.arange(len(days)); lo = np.maximum(i - 10, 0); cnt = i - lo
    with np.errstate(all="ignore"):
        M["avgcv"] = (cs[i] - cs[lo]) / cnt[:, None]
    M["avgcv"][cnt < 5] = np.nan
    M["dclose"] = dclose
    return M


def ret_vec(M, d, k):
    i = np.searchsorted(M["days"], d); ok = (i < len(M["days"])) & (k >= 1)
    i = np.minimum(i, len(M["days"]) - 1); ok &= M["days"][i] == d
    kk = np.clip(k - 1, 0, NM - 1)
    c = M["cl"][i, kk]; r = c / M["dopen"][i] - 1
    c30 = M["cl"][i, np.clip(k - 31, 0, NM - 1)]; r30 = np.where(k > 30, c / c30 - 1, np.nan)
    return np.where(ok, r, np.nan), np.where(ok, r30, np.nan)


FEATS = ["atr", "atrp", "adv20", "gap_a", "day_a", "vwap_a", "or_a", "pos_a", "m_with", "m_against", "mom30_a", "rvol",
         "rng_atr", "stop_atr", "pd_a", "f_rod_atr", "hit1R", "first1R", "spy_a", "spy30_a", "sec_a", "rel_a"]


def symfeat(M, d, k, side, entry, risk):
    n = len(d)
    out = {c: np.full(n, np.nan) for c in FEATS}
    i = np.searchsorted(M["days"], d); ok = (i < len(M["days"])) & (k >= 1)
    i = np.minimum(i, len(M["days"]) - 1); ok &= M["days"][i] == d
    kk = np.clip(k - 1, 0, NM - 1)
    with np.errstate(all="ignore"):
        c = M["cl"][i, kk]; o = M["dopen"][i]; atr = M["atr"][i]; cv = M["cumv"][i, kk]
        rh = M["rh"][i, kk]; rl = M["rl"][i, kk]
        vw = M["cumpv"][i, kk] / cv
        pos = np.where(rh > rl, (c - rl) / (rh - rl), 0.5)
        orw = M["orh"][i] - M["orl"][i]
        orp = np.where((k >= 30) & (orw > 0), (c - (M["orh"][i] + M["orl"][i]) / 2) / orw, np.nan)
        mh = kk - M["ihod"][i, kk]; ml = kk - M["ilod"][i, kk]
        c30 = M["cl"][i, np.clip(k - 31, 0, NM - 1)]
        res = dict(atr=atr, atrp=atr / M["pc"][i], adv20=M["adv20"][i],
                   gap_a=side * (o - M["pc"][i]) / atr, day_a=side * (c - o) / atr, vwap_a=side * (c - vw) / atr,
                   or_a=side * orp, pos_a=np.where(side > 0, pos, 1 - pos),
                   m_with=np.where(side > 0, mh, ml), m_against=np.where(side > 0, ml, mh),
                   mom30_a=np.where(k > 30, side * (c - c30) / atr, np.nan), rvol=cv / M["avgcv"][i, kk],
                   rng_atr=(rh - rl) / atr, stop_atr=risk / atr, pd_a=side * (M["pc"][i] - M["ppc"][i]) / atr,
                   f_rod_atr=side * (M["cl"][i, LAST] - entry) / atr)
    for kname, v in res.items():
        out[kname] = np.where(ok, v, np.nan)
    # hit1R path from the entry minute k on (bars starting at >= k), ties / neither = miss
    hit = np.full(n, np.nan)
    H, L = M["h"], M["l"]
    for j in np.where(ok)[0]:
        a, kk0 = i[j], int(k[j])
        if kk0 > LAST:
            continue
        hh = H[a, kk0:LAST + 1]; ll = L[a, kk0:LAST + 1]
        if side[j] > 0:
            up = hh >= entry[j] + risk[j]; dn = ll <= entry[j] - risk[j]
        else:
            up = ll <= entry[j] - risk[j]; dn = hh >= entry[j] + risk[j]
        iu = np.argmax(up) if up.any() else 10**6; idn = np.argmax(dn) if dn.any() else 10**6
        hit[j] = 1.0 if iu < idn else (-1.0 if idn < iu else (2.0 if iu < 10**6 else 0.0))
    out["first1R"] = hit  # +1 = +1R first, -1 = -1R first, 0 = neither by 15:55, 2 = both in the same minute
    out["hit1R"] = np.where(np.isnan(hit), np.nan, (hit == 1).astype(float))
    return out


def main(src):
    t0 = time.time()
    T = live() if src == "LIVE" else bench(src)
    W = "X" if src == "LIVE" else src
    T = T[~locked(T.date)].reset_index(drop=True)
    print(src, "signals", len(T), T.setup.nunique(), flush=True)
    F = {c: np.full(len(T), np.nan) for c in FEATS}
    d_all = T.date.to_numpy(str); k_all = T.k.to_numpy(int); s_all = T.side.to_numpy(float)
    e_all = T.entry.to_numpy(float); r_all = T.risk.to_numpy(float)
    ref = {}
    for e in ["SPY"] + ETFS:
        x = S.load_1min(e, W)
        ref[e] = mats(x) if len(x) else None
    a, b = ret_vec(ref["SPY"], d_all, k_all)
    F["spy_a"] = s_all * a * 100; F["spy30_a"] = s_all * b * 100
    spy_day = a
    sec = T.symbol.map(SECT).to_numpy()
    for e in ETFS:
        m = sec == e
        if m.any() and ref[e] is not None:
            F["sec_a"][m] = s_all[m] * ret_vec(ref[e], d_all[m], k_all[m])[0] * 100
    gi = T.groupby("symbol").indices
    for n, (sym, idx) in enumerate(gi.items()):
        x = S.load_1min(sym, W)
        if not len(x):
            continue
        M = mats(x)
        o = symfeat(M, d_all[idx], k_all[idx], s_all[idx], e_all[idx], r_all[idx])
        for c in FEATS:
            if c in o and c not in ("spy_a", "spy30_a", "sec_a"):
                F[c][idx] = o[c]
        if n % 100 == 0:
            print(n, len(gi), round(time.time() - t0), flush=True)
    for c in FEATS:
        T[c] = F[c]
    with np.errstate(all="ignore"):
        T["rel_a"] = T.day_a - T.side * spy_day * 100 / (T.atrp * 100)  # stock minus SPY from open, in stock ATR
    T["src"] = src
    T.to_parquet(SCR / f"sig_{src}.parquet")
    print(src, "done", len(T), "hit1R cov", round(T.hit1R.notna().mean(), 3), "secs", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
