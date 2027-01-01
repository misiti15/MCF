"""I12 / T3 2-year screen: the bar micro-structure readings at a screen signal, from the SAME code as the pack (mslib.ms_feats, PREREG "T3. In setups").
The screen is built on Hunch's 200 names, and the pack already holds those names' Hunch 3-min bars (raw_o / h / l / c / filled / atr, every bar 0..129 of every session, float32,
made by build.py through mcf.hunch.data / v2). grid(PACK, dates) runs mslib.ms_feats on those bars, one symbol at a time, and adds clv0 by v2's formula (the same clv as mslib's).
  -> ({reading: (n_dates, 130, 200)}, dates, symbols, first_traded_bar (n_dates, 200))
bar_at(tod) = the last Hunch 3-min bar that CLOSED at or before the frame row's clock time hh:mm:  b = (minutes since 09:30) // 3 - 1  (bar b closes at 09:33 + 3b; 09:50 -> b = 5, closed 09:48).
POINT IN TIME: ms_feats at bar b uses bars <= b of the same session only. Live-code quirk (build.py docstring): bars before a name's first trade of the session are back-filled with its first
close, so a reading is set to missing when the name has not traded by bar b (counted by the caller).
check(PACK, G, dates) compares the recomputed readings with the pack's stored float16 columns on the stored bars (input against input). Nothing here reads an outcome.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from mslib import ms_feats  # noqa: E402
READ = ["clv0", "ms_streak", "ms_pos3", "ms_body3", "ms_wick3", "ms_hhll"]; PRIM = READ[:2]      # x = side x reading; x1 = side x clv0, x2 = side x ms_streak primary (PREREG T3)


def grid(pack, dates):
    pack = Path(pack); m = json.load(open(pack / "meta.json")); pd_ = list(m["dates"]); sym = list(m["symbols"]); assert min(dates) > "2025-02-28", "locked block"; ii = np.array([pd_.index(d) for d in dates])
    R = {k: np.asarray(np.load(pack / f"raw_{k}.npy", mmap_mode="r")[ii], np.float64) for k in ("o", "h", "l", "c", "atr", "filled")}; nd, nb, ns = R["c"].shape; assert nb == 130 and ns == len(sym)
    G = {r: np.full((nd, nb, ns), np.nan) for r in READ}; first = np.full((nd, ns), 999)
    for s in range(ns):
        o, h, l, c, a, f = (R[k][:, :, s] for k in ("o", "h", "l", "c", "atr", "filled")); k = np.isfinite(c)           # bars this name has in the pack (a half day ends early; a missing session has none)
        if not k.any(): continue
        assert (k[:, 1:] <= k[:, :-1]).all(), "bars of a session must be one block from bar 0"; tr = k & (f == 0); first[:, s] = np.where(tr.any(1), tr.argmax(1), 999)
        F = ms_feats(np.broadcast_to(np.asarray(dates)[:, None], k.shape)[k], o[k], h[k], l[k], c[k], a[k]); rng = h[k] - l[k]       # row-major = time order; only real bars are passed
        with np.errstate(divide="ignore", invalid="ignore"): clv = np.where(rng > 0, ((c[k] - l[k]) - (h[k] - c[k])) / rng, 0.0)
        ok = (np.arange(nb)[None, :] >= first[:, s][:, None])[k]                                                           # the name has traded by this bar
        for r in READ: v = np.full(k.shape, np.nan); v[k] = np.where(ok, clv if r == "clv0" else F[r].to_numpy(), np.nan); G[r][:, :, s] = v
    return G, list(dates), sym, first
def bar_at(tod): tod = np.asarray(tod, int); return (tod // 100 * 60 + tod % 100 - 570) // 3 - 1
def check(pack, G, dates):
    """recomputed readings vs the pack's stored columns (b = 6..126, float16): share of stored cells within 2e-3 (float16 rounding; counts are exact integers)"""
    pack = Path(pack); m = json.load(open(pack / "meta.json")); ii = np.array([list(m["dates"]).index(d) for d in dates]); g0 = m["g0"]; out = {}
    for r in READ:
        P = np.asarray(np.load(pack / f"{r}.npy", mmap_mode="r")[ii], np.float64); A = G[r][:, g0:g0 + 121]; k = np.isfinite(P); out[r] = dict(stored=int(k.sum()), recomputed_missing=int((k & ~np.isfinite(A)).sum()), differ=int((np.abs(P - A)[k & np.isfinite(A)] > 2e-3).sum()))
    return out


if __name__ == "__main__":      # input against input: usage t3_screen_ms.py PACK [n_last_dates=5]
    p = sys.argv[1]; d = json.load(open(Path(p) / "meta.json"))["dates"][-int(sys.argv[2] if len(sys.argv) > 2 else 5):]; G, _, sym, first = grid(p, d); print("dates", d, "| names", len(sym), "| name-sessions with no trade", int((first == 999).sum()), "| first traded bar > 5:", int(((first > 5) & (first < 999)).sum()))
    for r, v in check(p, G, d).items(): print(r, v, "| share missing at b=5:", round(float(np.isnan(G[r][:, 5]).mean()), 4))
    print("bar_at:", {t: int(bar_at(t)) for t in (950, 955, 1000, 1030, 1500)})
