"""I4: adds 13 opening-range readings (o_*.npy) to the I1 data pack (../../ind-vwap/code/build.py). 2-year backtest bars. Educational only - not financial advice.
usage: build_or.py BARS1_DIR PACK_DIR                 writes PACK_DIR/<reading>.npy float16 (sessions, 121, 200), b = 6..126, and meta.json key "or"
       build_or.py BARS1_DIR --check SYM [SYM ...]    unit check without a pack (3-min closes through mcf.hunch.data.bars3); prints readings only, never an outcome
Point in time: a reading at bar b uses 1-min bars that closed at or before bar b's close and PRIOR sessions (daily ATR). A range is used only on bars that close after
its last minute has closed, with Hunch's own convention (orh / orl: b > 4):
  OR15 = 09:30-09:45 (minutes 0..14, Hunch v1 / v2 orh, orl; steady_research h15 / l15)   used from b >= 5  (stored from b = 6, the bar closing 09:51)
  OR20 = 09:30-09:50 (minutes 0..19, arena or_*_dist_atr / orb_fail_*; ORB20)            used from b >= 6
  OR30 = 09:30-10:00 (minutes 0..29)                                                     used from b >= 10 (the bar closing 10:03); NaN on the 4 bars closing 09:51..10:00
Closes are Hunch's 3-min closes (pack raw_c; carried flat on a bar without a trade). Range highs / lows are 1-min highs / lows. Daily ATR = mean true range of the previous
14 sessions (>= 10), RTH bars, as I1's v_datr. Breaks are judged on 3-min CLOSES strictly beyond the edge (arena: C > orh / C < orl; steady_research: px > h15 / px < l15)."""
import json, os, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.data.bars import close_min

OS = ["o_pos15", "o_pos20", "o_pos30", "o_hi_datr", "o_lo_datr", "o_state15", "o_state30", "o_fresh", "o_fail", "o_since", "o_width", "o_spy", "o_breadth"]
OWN = ["orh", "orl"]            # Hunch v2's own opening-range inputs (context half), already in the pack; the 15 readings = OWN + OS
NB, G0, G1 = 130, 6, 126
FIRST = {15: 5, 20: 6, 30: 10}  # first 3-min bar that closes after the range's last minute has closed


def minute_grids(path):
    """1-min RTH highs / lows / closes of one symbol as (sessions, 390) grids, NaN where no trade; minutes at / after a half-day close dropped"""
    m = pd.read_parquet(path, columns=["high", "low", "close"]); ix = m.index.tz_convert("America/New_York"); ds = np.asarray(ix.strftime("%Y-%m-%d"))
    assert ds.min() > "2025-02-28", "locked block"
    mi = np.asarray(ix.hour * 60 + ix.minute - 570); days = np.unique(ds); lim = {d: close_min(d) - 570 for d in days}; u = (mi >= 0) & (mi < np.array([lim[d] for d in ds]))
    r = np.searchsorted(days, ds[u]); G = []
    for k in ("high", "low", "close"):
        g = np.full((len(days), 390), np.nan); g[r, mi[u]] = m[k].to_numpy(float)[u]; G.append(g)
    return days, G[0], G[1], G[2]


def daily_atr(H, L, C1):
    """prior-14-session ATR per session (>= 10 sessions), from that symbol's own RTH bars; the session's own range is NOT in it (shift 1)"""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); h, l = np.nanmax(H, 1), np.nanmin(L, 1)
    c = pd.DataFrame(C1).ffill(axis=1).iloc[:, -1].to_numpy(); s = pd.DataFrame({"h": h, "l": l, "c": c}); pc = s.c.shift()
    tr = pd.concat([s.h - s.l, (s.h - pc).abs(), (s.l - pc).abs()], axis=1).max(axis=1)
    return tr.rolling(14, min_periods=10).mean().shift(1).to_numpy()


def or_range(H, L, n):
    """(high, low) of the first n minutes of each session, as columns"""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); return np.nanmax(H[:, :n], 1)[:, None], np.nanmin(L[:, :n], 1)[:, None]


def readings(c, H, L, datr):
    """c: 3-min closes (sessions, 130); H, L: 1-min highs / lows (sessions, 390); datr: prior-14-day ATR (sessions,). Returns the 11 own-stock readings + _s20, each (sessions, 130)."""
    b = np.arange(NB)[None]; ok = np.isfinite(c); da = np.where(datr > 0, datr, np.nan)[:, None]; o = {}; R = {n: or_range(H, L, n) for n in (15, 20, 30)}

    def pos(n):      # 0 = middle of the range, +0.5 = its high, -0.5 = its low
        hi, lo = R[n]; w = hi - lo
        with np.errstate(all="ignore"): return np.where((b >= FIRST[n]) & (w > 0) & ok, np.clip((c - (hi + lo) / 2) / w, -5, 5), np.nan)

    def state(n):    # +1 close above the high, -1 below the low, 0 inside or on an edge
        hi, lo = R[n]; return np.where((b >= FIRST[n]) & ok & np.isfinite(hi) & np.isfinite(lo), (c > hi).astype(float) - (c < lo), np.nan)

    o["o_pos15"], o["o_pos20"], o["o_pos30"] = pos(15), pos(20), pos(30); o["o_state15"], o["o_state30"] = state(15), state(30)
    hi, lo = R[20]; s20 = state(20); have = np.isfinite(s20); s = np.nan_to_num(s20)
    with np.errstate(all="ignore"):
        o["o_hi_datr"] = np.where(have, np.clip((c - hi) / da, -5, 5), np.nan); o["o_lo_datr"] = np.where(have, np.clip((c - lo) / da, -5, 5), np.nan)
        o["o_width"] = np.where(have, np.clip((hi - lo) / da, 0, 5), np.nan)
    # fresh break of OR20: the 3-min close moves to above the high (+1) / below the low (-1) from anywhere else; the latest such event of bars b, b-1, b-2. Before b = 6 the state is "inside".
    prev = np.pad(s, ((0, 0), (1, 0)))[:, :NB]; ev = np.where((s == 1) & (prev != 1), 1.0, np.where((s == -1) & (prev != -1), -1.0, 0.0)); x = ev.copy()
    for k in (1, 2): x = np.where(x != 0, x, np.pad(ev, ((0, 0), (k, 0)))[:, :NB])
    o["o_fresh"] = np.where(have, x, np.nan)
    # failed break, the arena's two flags as one category: +1 = orb_fail_up only (closed above the OR20 high earlier today, now below it), -1 = orb_fail_dn only, 2 = both, 0 = neither
    fu = np.maximum.accumulate(s == 1, 1) & (c < hi); fd = np.maximum.accumulate(s == -1, 1) & (c > lo)
    o["o_fail"] = np.where(have, np.where(fu & fd, 2.0, fu.astype(float) - fd), np.nan)
    # bars since the FIRST break of OR20 today, signed by that break's side: +1 / -1 on the break bar itself, 0 while there has been none
    brk = s != 0; first = brk.argmax(1); d0 = s[np.arange(len(s)), first][:, None]
    o["o_since"] = np.where(have, np.where(np.maximum.accumulate(brk, 1), d0 * (b - first[:, None] + 1), 0.0), np.nan)
    o["_s20"] = s20; return o


def one(a):
    j, sym, b1, pack, dates = a; days, H, L, C1 = minute_grids(Path(b1) / f"{sym}.parquet"); datr = daily_atr(H, L, C1)
    di = {d: i for i, d in enumerate(days)}; w = np.array([di.get(d, -1) for d in dates]); k = np.maximum(w, 0); miss = (w < 0)[:, None]
    c = np.asarray(np.load(Path(pack) / "raw_c.npy", mmap_mode="r")[:, :, j], float); Hd, Ld = np.where(miss, np.nan, H[k]), np.where(miss, np.nan, L[k])
    o = readings(c, Hd, Ld, np.where(w < 0, np.nan, datr[k])); o["_h15"], o["_l15"] = [np.broadcast_to(x, c.shape) for x in or_range(Hd, Ld, 15)]
    return {q: v.astype(np.float32) for q, v in o.items()}


def check(b1, syms):
    """no pack: Hunch's own 3-min closes from bars1, the readings, their identities, and a no-look-ahead test (inputs after bar b removed -> values up to b unchanged)"""
    from mcf.hunch import data as D
    for sym in syms:
        p = Path(b1) / f"{sym}.parquet"; days, H, L, C1 = minute_grids(p); datr = daily_atr(H, L, C1); b3 = D.bars3(pd.read_parquet(p).astype(float), close_min)
        c = np.full((len(days), NB), np.nan); c[np.searchsorted(days, b3.date.astype(str)), b3.b.to_numpy(int)] = b3.c.to_numpy(float); o = readings(c, H, L, datr); n = 0
        with np.errstate(invalid="ignore"):
            p15, s15, w = o["o_pos15"], o["o_state15"], o["o_width"]; f = np.isfinite(p15) & np.isfinite(s15)
            assert ((p15 > 0.5) == (s15 == 1))[f].all() and ((p15 < -0.5) == (s15 == -1))[f].all(), "pos15 / state15"
            d = o["o_hi_datr"] - o["o_lo_datr"] + w; f = (np.abs(o["o_hi_datr"]) < 5) & (np.abs(o["o_lo_datr"]) < 5) & (w < 5); assert np.nanmax(np.abs(d[f])) < 1e-9, "edge distances / width"
            assert not np.isfinite(o["o_pos30"][:, :10]).any() and not np.isfinite(o["o_state30"][:, :10]).any() and not np.isfinite(o["_s20"][:, :6]).any(), "range used before it is complete"
            assert (np.abs(o["o_fresh"][np.isfinite(o["o_fresh"])]) <= 1).all() and np.isin(o["o_fail"][np.isfinite(o["o_fail"])], [-1, 0, 1, 2]).all()
        for bb in (6, 9, 10, 11, 40, 100):      # look-ahead test
            c2, H2, L2 = c.copy(), H.copy(), L.copy(); c2[:, bb + 1:] = np.nan; H2[:, 3 * (bb + 1):] = np.nan; L2[:, 3 * (bb + 1):] = np.nan; o2 = readings(c2, H2, L2, datr)
            for q in o: assert np.array_equal(o[q][:, :bb + 1], o2[q][:, :bb + 1], equal_nan=True), (sym, q, bb); n += 1
        tr = datr.copy(); H3, L3 = H.copy(), L.copy(); H3[-1], L3[-1] = H3[-1] * 2, L3[-1] / 2; assert np.array_equal(daily_atr(H3, L3, C1), tr, equal_nan=True), "daily ATR reads its own session"
        print(f"\n{sym}: {len(days)} sessions {days[0]}..{days[-1]}, daily ATR on {np.isfinite(datr).sum()}; identities ok, look-ahead test ok ({n} comparisons)")
        g = slice(G0, G1 + 1); print("  share of stored cells with a value / quantiles 1, 10, 50, 90, 99% (sessions from the 25th):")
        for q in OS[:-2]: v = o[q][24:, g]; print(f"  {q:10s} {np.isfinite(v).mean():.3f}", np.round(np.nanquantile(v, [.01, .1, .5, .9, .99]), 3), "values", np.unique(v[np.isfinite(v)]) if q in ("o_state15", "o_state30", "o_fresh", "o_fail") else "")
        i = len(days) - 2; R = {n_: or_range(H[i:i + 1], L[i:i + 1], n_) for n_ in (15, 20, 30)}
        print(f"  {days[i]}: OR15 {R[15][0][0, 0]:.2f}/{R[15][1][0, 0]:.2f}  OR20 {R[20][0][0, 0]:.2f}/{R[20][1][0, 0]:.2f}  OR30 {R[30][0][0, 0]:.2f}/{R[30][1][0, 0]:.2f}  daily ATR {datr[i]:.3f}")
        print(pd.DataFrame({"b": np.arange(5, 16), "close": c[i, 5:16], **{q[2:]: o[q][i, 5:16] for q in OS[:-2]}}).round(3).to_string(index=False))


if __name__ == "__main__":
    B1 = Path(sys.argv[1])
    if sys.argv[2] == "--check": check(B1, sys.argv[3:]); sys.exit()
    P = Path(sys.argv[2]); M = json.load(open(P / "meta.json")); DT, SY = M["dates"], M["symbols"]; assert M["g0"] == G0 and min(DT) > "2025-02-28"
    with Pool(2) as p: R = p.map(one, [(j, s, str(B1), str(P), DT) for j, s in enumerate(SY)], chunksize=4)
    G = {q: np.stack([r[q] for r in R], -1) for q in OS[:-2] + ["_s20", "_h15", "_l15"]}; fl = np.asarray(np.load(P / "raw_filled.npy", mmap_mode="r")); c = np.asarray(np.load(P / "raw_c.npy", mmap_mode="r"), float)
    s20, ok = G.pop("_s20"), np.isfinite(c); G["o_spy"] = np.where(ok, G["o_pos20"][:, :, [SY.index("SPY")]], np.nan)      # SPY's own position in its OR20, the same value for every name
    with warnings.catch_warnings():     # share of the names with a traded bar that closed above their OR20 high minus the share below their OR20 low, the same value for every name
        warnings.simplefilter("ignore"); live = (fl == 0) & np.isfinite(s20); G["o_breadth"] = np.where(ok & (np.arange(NB)[None, :, None] >= FIRST[20]), np.nanmean(np.where(live, s20, np.nan), -1, keepdims=True), np.nan)
    # parity with Hunch's own inputs: orh / orl rebuilt from this file's OR15 and the pack's 3-min ATR (Hunch clips at +-20)
    atr = np.asarray(np.load(P / "raw_atr.npy", mmap_mode="r"), float); atr = np.where(atr > 0, atr, np.nan); g = slice(G0, G1 + 1)
    for q, e in (("orh", G.pop("_h15")), ("orl", G.pop("_l15"))):
        d = np.abs(np.clip((c - e) / atr, -20, 20)[:, g] - np.load(P / f"{q}.npy").astype(float)); print(f"{q} vs Hunch's own input: median diff {np.nanmedian(d):.4f}, 99.9% {np.nanquantile(d[:, ::7], .999):.4f}, max {np.nanmax(d):.3f}, cells {np.isfinite(d).sum()}")
    for q in OS: np.save(P / f"{q}.npy", G[q][:, g].astype(np.float16)); print(q, np.isfinite(G[q][:, g]).mean().round(3), np.nanquantile(G[q][:, 6:127:7].astype(float), [.01, .1, .5, .9, .99]).round(3))
    M["or"] = OS; M["or_own"] = OWN; json.dump(M, open(P / "meta.json", "w")); print("DONE", len(OS), "readings,", len(DT), "sessions")
