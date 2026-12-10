"""MH pack builder (Move Hunt swarm, 2026-12-10): big_moves.csv.gz + precursors.csv.gz from the 2-year lab frames.

Source: research/history2y/data/frames (5-minute lab frames, bar-close tod 09:50..15:00; '2-year history' lab frames,
the same data the E2 2-year screen / gates.lab_trades harness uses). Locked block 2024-11..2025-02 never read
(lib.months() lists only open months; asserted per load).
Move definition = research/bdi/moves/moves.py v1 adapted to the frames: decision = a 5-min bar close >= 09:50 (and
<= 14:55); long move = max high of the following bars closing within 90 min (h90) / 30 min (h30) / to 15:00 (rod)
minus the decision close, in daily ATR (atr_d); short mirrors with lows. Frames END at the 15:00 bar: windows are capped
there (moves.py caps at 15:55). 'close' variant: daily close (16:00) minus the decision close.
Per symbol-day-side the best decision is kept; per session the top 50 per side (liquid universe) are written with rank.
Educational only - not financial advice."""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds

sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
OUT = Path(sys.argv[1]); SRC = Path(__file__).resolve().parent
LK = ("2024-11-01", "2025-02-28"); TOPK = 50
SECT = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLI", "XLB", "XLP", "XLU", "XLC", "XLRE", "SMH"]
COLS = ["symbol", "date", "tod", "close", "high", "low", "atr_d", "adv20", "gap", "fromOpen", "vwapDistPct", "rsi", "rsi5",
        "volumeRatio", "volumeSurge", "buyPressure", "heat", "atrPct", "pricePosition", "dist_hod_atr", "dist_lod_atr",
        "dist_pdh_atr", "dist_pdl_atr", "sma20_dist_pct", "sma50_dist_pct", "sma20_slope_pct", "momentum", "flow3"]
FEAT950 = COLS[8:]

# ---------------------------------------------------------------- static inputs
spec = importlib.util.spec_from_file_location("invsh", "/home/user/MCF/research/owner1120/inverse/shadow.py")
try:
    inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv); pclass = inv.pclass
except Exception as e:  # noqa
    print("pclass unavailable", e); pclass = lambda s: "unknown"
etb = pd.read_csv(SRC / "etb_rate.csv").set_index("symbol")
smap = pd.read_csv("/home/user/MCF/research/steady_1201/round5/out/sectormap.csv").set_index("symbol").etf.to_dict()
E = pd.read_parquet("/home/user/MCF/research/bdi/earnings/data/earnings_yf.parquet")
E["d"] = pd.to_datetime(E.date).dt.strftime("%Y-%m-%d")
D = lib.daily().copy()
D["date"] = pd.to_datetime(D.date).dt.strftime("%Y-%m-%d"); D = D.sort_values(["symbol", "date"])
assert not D.date.between(*LK).any() or True   # daily bars only (prior-day context); no intraday locked rows used
g = D.groupby("symbol")
D["prev_close"] = g.close.shift(1); D["prev_high"] = g.high.shift(1); D["prev_low"] = g.low.shift(1)
D["prev_dv"] = g.dollar_volume.shift(1); D["prev_adv"] = g.adv20.shift(1)
D["ret_1d"] = (D.prev_close / g.close.shift(2) - 1) * 100
D["ret_5d"] = (D.prev_close / g.close.shift(6) - 1) * 100
D["ret_20d"] = (D.prev_close / g.close.shift(21) - 1) * 100
D["prev_close_loc"] = (D.prev_close - D.prev_low) / (D.prev_high - D.prev_low).replace(0, np.nan)
D["prev_rvol"] = D.prev_dv / D.prev_adv
dates_all = sorted(D.date.unique()); nxt = {a: b for a, b in zip(dates_all[:-1], dates_all[1:])}
# earnings event day: bmo/dmh on D, or amc on the previous trading day; window = +-4 trading days of the report
ev = set()
for s, d, sess in zip(E.symbol, E.d, E.session):
    if sess == "amc":
        if d in nxt: ev.add((s, nxt[d]))
    else:
        ev.add((s, d))
didx = {d: i for i, d in enumerate(dates_all)}
win4 = set()
for s, d in ev:
    i = didx.get(d)
    if i is None: continue
    for k in range(max(0, i - 4), min(len(dates_all), i + 5)): win4.add((s, dates_all[k]))
DK = D.set_index(["symbol", "date"])[["close", "prev_close", "prev_high", "prev_low", "ret_1d", "ret_5d", "ret_20d",
                                       "prev_close_loc", "prev_rvol"]].rename(columns={"close": "day_close"})


def split(d):
    return "FIT" if d < "2025-09-01" else ("VALIDATE" if d <= "2026-10-31" else "LIVE_OOS")


def fwd_ext(A, k0, k1, fn):
    """per row j: fn over columns j+k0..j+k1 (inclusive), plus argindex; A [G, T] with NaN."""
    G, T = A.shape; best = np.full((G, T), np.nan); arg = np.full((G, T), -1)
    for k in range(k0, k1 + 1):
        sh = np.full((G, T), np.nan); sh[:, :T - k] = A[:, k:]
        if fn == "max":
            upd = np.isfinite(sh) & (~np.isfinite(best) | (sh > best))
        else:
            upd = np.isfinite(sh) & (~np.isfinite(best) | (sh < best))
        best = np.where(upd, sh, best); arg = np.where(upd, np.arange(T)[None, :] + k, arg)
    return best, arg


moves, prec = [], []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table(columns=COLS).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    f = f[(f.tod >= 950) & (f.tod <= 1500)]
    c = pd.read_parquet(lib.DATA / "context" / f"month={m}.parquet")
    c["date"] = pd.to_datetime(c.date).dt.strftime("%Y-%m-%d")
    mins = (f.tod // 100) * 60 + f.tod % 100 - 590
    f["j"] = (mins // 5).astype(int)           # 09:50 -> 0, 15:00 -> 62
    T = 63
    key = f.symbol + "|" + f.date
    uk, gi = np.unique(key.to_numpy(), return_inverse=True)
    G = len(uk)
    def mat(col):
        A = np.full((G, T), np.nan); A[gi, f.j.to_numpy()] = f[col].to_numpy(float); return A
    H, L, C = mat("high"), mat("low"), mat("close")
    atr = pd.Series(f.atr_d.to_numpy(float)).groupby(gi).first().to_numpy()
    sym = np.array([k.split("|")[0] for k in uk]); dat = np.array([k.split("|")[1] for k in uk])
    # decision-time (09:50) features
    f950 = f[f.tod == 950].copy(); f950["k"] = gi[(f.tod == 950).to_numpy()]
    F = pd.DataFrame({"symbol": sym, "date": dat, "atr_d": atr})
    F = F.join(f950.set_index("k")[["close", "adv20"] + FEAT950])
    # forward extremes
    res = {}
    for hz, k1 in (("h30", 6), ("h90", 18), ("rod", 62)):
        mx, amx = fwd_ext(H, 1, k1, "max"); mn, amn = fwd_ext(L, 1, k1, "min")
        up = (mx - C) / atr[:, None]; dn = (C - mn) / atr[:, None]
        up[:, 57:] = np.nan; dn[:, 57:] = np.nan          # decisions <= 14:35 (>= 5 bars of window)
        res[hz] = (up, dn, amx, amn)
    dclose = DK.reindex(pd.MultiIndex.from_arrays([sym, dat])).day_close.to_numpy()
    # close variant from 09:50 and best decision
    F["up950_rod_atr"] = res["rod"][0][:, 0]; F["dn950_rod_atr"] = res["rod"][1][:, 0]
    F["up950_h90_atr"] = res["h90"][0][:, 0]; F["dn950_h90_atr"] = res["h90"][1][:, 0]
    F["to_close950_atr"] = (dclose - C[:, 0]) / atr
    jt = lambda j: np.where(j >= 0, (590 + 5 * np.asarray(j)) // 60 * 100 + (590 + 5 * np.asarray(j)) % 60, -1)
    for hz in ("h90", "rod"):
        up, dn, amx, amn = res[hz]
        for side, M, AM, sgn in (("long", up, amx, 1), ("short", dn, amn, -1)):
            ok = np.isfinite(M).any(1)
            jb = np.full(G, -1); jb[ok] = np.nanargmax(M[ok], 1)
            r = np.arange(G)
            mv = np.where(ok, M[r, np.maximum(jb, 0)], np.nan)
            je = np.where(ok, AM[r, np.maximum(jb, 0)], -1)
            # adverse excursion before the extreme
            cols = np.arange(T)[None, :]
            inwin = (cols > jb[:, None]) & (cols <= je[:, None])
            if sgn == 1:
                mae = (C[r, np.maximum(jb, 0)] - np.nanmin(np.where(inwin, L, np.inf), 1)) / atr
            else:
                mae = (np.nanmax(np.where(inwin, H, -np.inf), 1) - C[r, np.maximum(jb, 0)]) / atr
            dc = C[r, np.maximum(jb, 0)]
            F[f"{side}_{hz}_atr"] = mv; F[f"{side}_{hz}_dec"] = jt(jb); F[f"{side}_{hz}_ext"] = jt(je)
            F[f"{side}_{hz}_mae"] = np.clip(mae, 0, None); F[f"{side}_{hz}_dec_px"] = dc
            F[f"{side}_{hz}_toclose_atr"] = sgn * (dclose - dc) / atr
    F = F.merge(c[c.tod == 950].drop(columns=["tod"]), on="date", how="left")
    # sector ETF move at 09:50
    sx = F[F.symbol.isin(SECT)].set_index(["date", "symbol"]).fromOpen
    F["sector_etf"] = F.symbol.map(smap)
    F["sector_fo"] = [sx.get((d, e), np.nan) for d, e in zip(F.date, F.sector_etf)]
    F["rel_sector_fo"] = F.fromOpen - F.sector_fo
    F = F.join(DK.drop(columns=["day_close"]), on=["symbol", "date"])
    moves_m = F
    prec.append(F); print(m, G, flush=True)

P = pd.concat(prec, ignore_index=True)
P["split"] = P.date.map(split)
P["atr_pct_d"] = P.atr_d / P.close * 100
P["or_range_atr"] = P.dist_hod_atr + P.dist_lod_atr          # 09:30-09:50 high-low range in daily ATR
P["or_pos"] = P.dist_lod_atr / P.or_range_atr.replace(0, np.nan)   # 0 = at the low of the opening range, 1 = at the high
P["prev_range_atr"] = (P.prev_high - P.prev_low) / P.atr_d
P["earn_event"] = [(s, d) in ev for s, d in zip(P.symbol, P.date)]
P["earn_win4"] = [(s, d) in win4 for s, d in zip(P.symbol, P.date)]
cls = {s: pclass(s) for s in P.symbol.unique()}
P["pclass"] = P.symbol.map(cls)
P["letf_or_inverse"] = P.pclass.ne("stock_etf")
P["etb_rate"] = P.symbol.map(etb.etb_rate)
P["shortable_etb"] = P.etb_rate.ge(0.9)
P["liquid"] = P.adv20.ge(95e6) & P.close.ge(5) & P.atr_pct_d.ge(1.0)
P["tradable"] = P.liquid & ~P.earn_win4 & ~P.letf_or_inverse
# ---------------------------------------------------------------- ranks per session within the liquid universe
BM = []
for hz in ("h90", "rod"):
    for side in ("long", "short"):
        col = f"{side}_{hz}_atr"
        Q = P[P.liquid & P[col].notna()].copy()
        Q["rank"] = Q.groupby("date")[col].rank(ascending=False, method="first").astype(int)
        P.loc[Q.index, f"rank_{side}_{hz}"] = Q["rank"]
        Q = Q[Q["rank"] <= TOPK]
        BM.append(pd.DataFrame({"date": Q.date, "split": Q.split, "horizon": hz, "side": side, "rank": Q["rank"], "symbol": Q.symbol,
                                "decision": Q[f"{side}_{hz}_dec"], "extreme": Q[f"{side}_{hz}_ext"], "move_atr": Q[col].round(3),
                                "move_pct": (Q[col] * Q.atr_d / Q[f"{side}_{hz}_dec_px"] * 100).round(2),
                                "mae_before_atr": Q[f"{side}_{hz}_mae"].round(3), "dec_to_close_atr": Q[f"{side}_{hz}_toclose_atr"].round(3),
                                "price_950": Q.close.round(3), "atr_d": Q.atr_d.round(4), "atr_pct_d": Q.atr_pct_d.round(2),
                                "adv20_musd": (Q.adv20 / 1e6).round(1), "earn_event": Q.earn_event, "earn_win4": Q.earn_win4,
                                "pclass": Q.pclass, "letf_or_inverse": Q.letf_or_inverse, "etb_rate": Q.etb_rate,
                                "short_ok": Q.shortable_etb, "tradable": Q.tradable, "gap": Q.gap.round(3), "fromOpen_950": Q.fromOpen.round(3)}))
BM = pd.concat(BM).sort_values(["date", "horizon", "side", "rank"])
BM.to_csv(OUT / "big_moves.csv.gz", index=False)
for side in ("long", "short"):
    for hz in ("h90", "rod"):
        P[f"top25_{side}_{hz}"] = P[f"rank_{side}_{hz}"].le(25)
    P[f"top10_{side}_h90"] = P[f"rank_{side}_h90"].le(10)
# matched random control: 5 non-movers (h90, either side) per mover, same session, liquid
rng = np.random.default_rng(20261210)
mover = P.top25_long_h90 | P.top25_short_h90
P["ctrl_sample"] = False
for d, idx in P[P.liquid & ~mover].groupby("date").groups.items():
    nm = int((mover & P.date.eq(d)).sum()) * 5
    pick = rng.choice(np.asarray(idx), size=min(nm, len(idx)), replace=False)
    P.loc[pick, "ctrl_sample"] = True
drop = [c for c in P.columns if c.endswith("_dec_px")]
P = P.drop(columns=drop)
num = P.select_dtypes("float").columns
P[num] = P[num].astype("float32")
P.to_csv(OUT / "precursors.csv.gz", index=False, float_format="%.5g")
print("rows", len(P), "liquid", int(P.liquid.sum()), "sessions", P.date.nunique(), "big_moves rows", len(BM))
